"""
Chart Selection Chain

This module contains the LangChain chain for selecting the optimal charts to generate.
IMPORTANT: Only 3-5 charts should be selected.
"""

from typing import Dict, Any, List
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI
from prompts.chart_prompt import create_chart_selection_prompt
import json
import re


class ChartSelectionChain:
    """
    Chain for selecting the best 3-5 charts to visualize the insights.
    """
    
    def __init__(self, llm: ChatOpenAI):
        """
        Initialize the ChartSelectionChain.
        
        Args:
            llm: The language model to use
        """
        self.llm = llm
        self.prompt = create_chart_selection_prompt()
        self.chain = self.prompt | self.llm | StrOutputParser()
    
    def select_charts(
        self,
        analysis_result: Dict[str, Any],
        insights_result: Dict[str, Any],
        metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Select the optimal charts to generate based on analysis and insights.
        
        Args:
            analysis_result: Result from the data analysis chain
            insights_result: Result from the insight generation chain
            metadata: Dataset metadata
            
        Returns:
            Dictionary containing the selected chart specifications
        """
        if not analysis_result.get("success"):
            return {"error": analysis_result.get("error", "Unknown error")}
        
        if not insights_result.get("success"):
            return {"error": insights_result.get("error", "Unknown error")}
        
        analysis_text = analysis_result["analysis"]
        insights_text = insights_result["insights"]
        
        # Format columns
        columns_text = self._format_columns(metadata)
        
        # Run the chain
        try:
            result = self.chain.invoke({
                "analysis_result": analysis_text,
                "insights": insights_text,
                "columns": columns_text
            })
            
            # Parse the JSON response
            charts = self._parse_chart_specifications(result)
            
            # Enforce maximum 8 charts
            if len(charts) > 8:
                charts = charts[:8]
            
            return {
                "success": True,
                "charts": charts,
                "num_charts": len(charts)
            }
            
        except Exception as e:
            return {"error": f"Chart selection failed: {str(e)}"}
    
    def _format_columns(self, metadata: Dict[str, Any]) -> str:
        """Format column information."""
        lines = []
        
        lines.append("Numeric Columns:")
        for col in metadata.get("numeric_columns", []):
            lines.append(f"  - {col}")
        
        lines.append("\nCategorical Columns:")
        for col in metadata.get("categorical_columns", []):
            lines.append(f"  - {col}")
        
        return "\n".join(lines)
    
    def _parse_chart_specifications(self, llm_output: str) -> List[Dict[str, Any]]:
        """
        Parse chart specifications from LLM output.
        
        Tries to extract JSON array from the response.
        """
        try:
            # Try to find JSON array in the output
            json_match = re.search(r'\[.*\]', llm_output, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                charts = json.loads(json_str)
                return charts
            
            # If no JSON found, return empty list
            return []
            
        except json.JSONDecodeError:
            # If JSON parsing fails, return empty list
            return []


def create_chart_selection_chain(llm: ChatOpenAI) -> ChartSelectionChain:
    """
    Create and return a ChartSelectionChain instance.
    
    Args:
        llm: The language model to use
        
    Returns:
        ChartSelectionChain instance
    """
    return ChartSelectionChain(llm)
