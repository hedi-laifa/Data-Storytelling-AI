"""
Insight Generation Chain

This module contains the LangChain chain for generating key insights from the dataset.
"""

from typing import Dict, Any
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI
from prompts.insight_prompt import create_insight_prompt


class InsightGenerationChain:
    """
    Chain for generating key insights and patterns from data analysis.
    """
    
    def __init__(self, llm: ChatOpenAI):
        """
        Initialize the InsightGenerationChain.
        
        Args:
            llm: The language model to use
        """
        self.llm = llm
        self.prompt = create_insight_prompt()
        self.chain = self.prompt | self.llm | StrOutputParser()
    
    def generate_insights(self, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate key insights from the data analysis.
        
        Args:
            analysis_result: Result from the data analysis chain
            
        Returns:
            Dictionary containing the generated insights
        """
        if not analysis_result.get("success"):
            return {"error": analysis_result.get("error", "Unknown error")}
        
        analysis_text = analysis_result["analysis"]
        statistics = analysis_result.get("statistics", {})
        
        # Format correlations
        correlations_text = self._format_correlations(statistics.get("correlations", []))
        
        # Format distributions
        distributions_text = self._format_distributions(statistics)
        
        # Run the chain
        try:
            result = self.chain.invoke({
                "analysis_result": analysis_text,
                "correlations": correlations_text,
                "distributions": distributions_text
            })
            
            return {
                "success": True,
                "insights": result,
                "correlations": statistics.get("correlations", [])
            }
            
        except Exception as e:
            return {"error": f"Insight generation failed: {str(e)}"}
    
    def _format_correlations(self, correlations: list) -> str:
        """Format correlation information."""
        if not correlations:
            return "No significant correlations found."
        
        lines = ["Significant Correlations:"]
        for corr in correlations[:10]:  # Top 10
            lines.append(
                f"- {corr['variable1']} & {corr['variable2']}: "
                f"{corr['correlation']:.3f}"
            )
        
        return "\n".join(lines)
    
    def _format_distributions(self, statistics: Dict[str, Any]) -> str:
        """Format distribution information."""
        lines = []
        
        if statistics.get("numeric_summary"):
            lines.append("Distribution Information:")
            for col, stats in statistics["numeric_summary"].items():
                if isinstance(stats, dict) and "mean" in stats:
                    lines.append(f"\n{col}:")
                    lines.append(f"  Range: {stats.get('min', 'N/A')} to {stats.get('max', 'N/A')}")
                    lines.append(f"  Mean: {stats.get('mean', 'N/A')}")
                    lines.append(f"  Std Dev: {stats.get('std', 'N/A')}")
        
        return "\n".join(lines) if lines else "No distribution information available."


def create_insight_chain(llm: ChatOpenAI) -> InsightGenerationChain:
    """
    Create and return an InsightGenerationChain instance.
    
    Args:
        llm: The language model to use
        
    Returns:
        InsightGenerationChain instance
    """
    return InsightGenerationChain(llm)
