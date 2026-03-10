"""
Chart Explanation Chain

This module contains the LangChain chain for generating explanations for each chart.
"""

from typing import Dict, Any
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI
from prompts.explanation_prompt import create_explanation_prompt


class ChartExplanationChain:
    """
    Chain for generating beginner-friendly explanations for charts.
    """
    
    def __init__(self, llm: ChatOpenAI):
        """
        Initialize the ChartExplanationChain.
        
        Args:
            llm: The language model to use
        """
        self.llm = llm
        self.prompt = create_explanation_prompt()
        self.chain = self.prompt | self.llm | StrOutputParser()
    
    def explain_chart(
        self,
        chart_info: Dict[str, Any],
        analysis_context: str
    ) -> Dict[str, Any]:
        """
        Generate an explanation for a specific chart.
        
        Args:
            chart_info: Information about the chart (from chart generator)
            analysis_context: Context from the data analysis
            
        Returns:
            Dictionary containing the chart explanation
        """
        if not chart_info.get("success"):
            return {"error": chart_info.get("error", "Unknown error")}
        
        chart_type = chart_info["chart_type"]
        chart_title = chart_info["title"]
        x_variable = chart_info["x_variable"]
        y_variable = chart_info.get("y_variable", "N/A")
        
        variables = f"X: {x_variable}"
        if y_variable != "N/A":
            variables += f", Y: {y_variable}"
        
        # Format data summary
        data_summary = self._format_data_summary(chart_info.get("statistics", {}))
        
        # Run the chain
        try:
            result = self.chain.invoke({
                "chart_type": chart_type,
                "chart_title": chart_title,
                "variables": variables,
                "data_summary": data_summary,
                "analysis_context": analysis_context
            })
            
            return {
                "success": True,
                "explanation": result,
                "chart_title": chart_title,
                "chart_file": chart_info.get("file_path", "")
            }
            
        except Exception as e:
            return {"error": f"Explanation generation failed: {str(e)}"}
    
    def _format_data_summary(self, statistics: Dict[str, Any]) -> str:
        """Format data summary for the chart."""
        if not statistics:
            return "No statistical summary available."
        
        lines = []
        for key, value in statistics.items():
            formatted_key = key.replace("_", " ").title()
            lines.append(f"- {formatted_key}: {value}")
        
        return "\n".join(lines)


def create_explanation_chain(llm: ChatOpenAI) -> ChartExplanationChain:
    """
    Create and return a ChartExplanationChain instance.
    
    Args:
        llm: The language model to use
        
    Returns:
        ChartExplanationChain instance
    """
    return ChartExplanationChain(llm)
