"""
Storytelling Chain

This module contains the LangChain chain for generating the final narrative report.
"""

from typing import Dict, Any, List
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI
from prompts.storytelling_prompt import create_storytelling_prompt


class StorytellingChain:
    """
    Chain for creating a compelling narrative report that weaves together
    the data analysis, insights, and visualizations.
    """
    
    def __init__(self, llm: ChatOpenAI):
        """
        Initialize the StorytellingChain.
        
        Args:
            llm: The language model to use
        """
        self.llm = llm
        self.prompt = create_storytelling_prompt()
        self.chain = self.prompt | self.llm | StrOutputParser()
    
    def create_narrative(
        self,
        dataset_metadata: Dict[str, Any],
        analysis_result: Dict[str, Any],
        insights_result: Dict[str, Any],
        chart_results: List[Dict[str, Any]],
        explanations: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Create a comprehensive narrative report.
        
        Args:
            dataset_metadata: Metadata about the dataset
            analysis_result: Result from the data analysis chain
            insights_result: Result from the insight generation chain
            chart_results: List of chart generation results
            explanations: List of chart explanations
            
        Returns:
            Dictionary containing the narrative report
        """
        # Format dataset info
        dataset_info = self._format_dataset_info(dataset_metadata)
        
        # Get analysis summary
        analysis_summary = analysis_result.get("analysis", "No analysis available")
        
        # Get insights
        insights = insights_result.get("insights", "No insights available")
        
        # Format visualizations
        visualizations = self._format_visualizations(chart_results)
        
        # Format chart explanations
        chart_explanations = self._format_explanations(explanations)
        
        # Run the chain
        try:
            result = self.chain.invoke({
                "dataset_info": dataset_info,
                "analysis_summary": analysis_summary,
                "insights": insights,
                "visualizations": visualizations,
                "chart_explanations": chart_explanations
            })
            
            return {
                "success": True,
                "report": result,
                "num_charts": len(chart_results)
            }
            
        except Exception as e:
            return {"error": f"Narrative generation failed: {str(e)}"}
    
    def _format_dataset_info(self, metadata: Dict[str, Any]) -> str:
        """Format dataset information."""
        lines = [
            f"Dataset Name: {metadata.get('file_name', 'Unknown')}",
            f"Number of Rows: {metadata.get('num_rows', 0)}",
            f"Number of Columns: {metadata.get('num_columns', 0)}",
            f"Numeric Columns: {len(metadata.get('numeric_columns', []))}",
            f"Categorical Columns: {len(metadata.get('categorical_columns', []))}",
        ]
        return "\n".join(lines)
    
    def _format_visualizations(self, chart_results: List[Dict[str, Any]]) -> str:
        """Format visualization information."""
        if not chart_results:
            return "No visualizations generated."
        
        lines = []
        for i, chart in enumerate(chart_results, 1):
            if chart.get("success"):
                lines.append(
                    f"{i}. {chart['title']} ({chart['chart_type']} chart) - "
                    f"File: {chart.get('filename', 'N/A')}"
                )
        
        return "\n".join(lines)
    
    def _format_explanations(self, explanations: List[Dict[str, Any]]) -> str:
        """Format chart explanations."""
        if not explanations:
            return "No chart explanations available."
        
        lines = []
        for i, exp in enumerate(explanations, 1):
            if exp.get("success"):
                lines.append(f"\n## Chart {i}: {exp.get('chart_title', 'Untitled')}")
                lines.append(exp.get('explanation', 'No explanation available'))
        
        return "\n".join(lines)


def create_storytelling_chain(llm: ChatOpenAI) -> StorytellingChain:
    """
    Create and return a StorytellingChain instance.
    
    Args:
        llm: The language model to use
        
    Returns:
        StorytellingChain instance
    """
    return StorytellingChain(llm)
