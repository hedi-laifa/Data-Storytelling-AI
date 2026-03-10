"""
Insight Generation Prompt Template

This module contains the prompt template for generating key insights from the dataset.
"""

from langchain_core.prompts import PromptTemplate


INSIGHT_PROMPT_TEMPLATE = """You are an expert data scientist. Based on the following data analysis, generate key insights and patterns.

Dataset Analysis:
{analysis_result}

Statistical Correlations:
{correlations}

Distribution Information:
{distributions}

Please generate 5-8 KEY INSIGHTS that are:
1. Data-driven and specific
2. Actionable and meaningful
3. Relevant to business or research context
4. Based on statistical evidence
5. Clear and easy to understand

For each insight, provide:
- A clear title
- A detailed explanation
- The evidence supporting it
- The significance/impact

Format your response as a numbered list of insights.
"""


def create_insight_prompt() -> PromptTemplate:
    """Create and return the insight generation prompt template."""
    return PromptTemplate(
        input_variables=[
            "analysis_result",
            "correlations",
            "distributions"
        ],
        template=INSIGHT_PROMPT_TEMPLATE
    )
