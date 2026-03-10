"""
Chart Explanation Prompt Template

This module contains the prompt template for generating explanations for each chart.
"""

from langchain_core.prompts import PromptTemplate


EXPLANATION_PROMPT_TEMPLATE = """You are an expert at explaining data visualizations to non-technical audiences.

Write a clear, beginner-friendly explanation for the following chart.

Chart Information:
- Type: {chart_type}
- Title: {chart_title}
- Variables: {variables}

Data Summary for this Chart:
{data_summary}

Context from Analysis:
{analysis_context}

Please write a 2-3 paragraph explanation that:
1. Describes what the chart shows in simple terms
2. Explains the key patterns or trends visible
3. Highlights the most important takeaways
4. Uses clear, non-technical language
5. Relates the chart to the broader insights

Write in a friendly, educational tone suitable for someone without data science background.
"""


def create_explanation_prompt() -> PromptTemplate:
    """Create and return the chart explanation prompt template."""
    return PromptTemplate(
        input_variables=[
            "chart_type",
            "chart_title",
            "variables",
            "data_summary",
            "analysis_context"
        ],
        template=EXPLANATION_PROMPT_TEMPLATE
    )
