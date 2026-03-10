"""
Storytelling Prompt Template

This module contains the prompt template for generating the final narrative report.
"""

from langchain_core.prompts import PromptTemplate


STORYTELLING_PROMPT_TEMPLATE = """You are an expert data storyteller. Create a compelling narrative report that weaves together the data analysis, insights, and visualizations.

Dataset Information:
{dataset_info}

Data Analysis Summary:
{analysis_summary}

Key Insights:
{insights}

Visualizations Created:
{visualizations}

Chart Explanations:
{chart_explanations}

Please create a comprehensive narrative report with the following sections:

# Executive Summary
Provide a high-level overview of the key findings (2-3 paragraphs)

# Dataset Overview
Describe the dataset and its context

# Key Findings
Present the main insights in a compelling narrative format
- Connect the insights logically
- Tell a story with the data
- Highlight the most important patterns

# Detailed Analysis
Dive deeper into each major finding
- Reference the visualizations
- Provide evidence and context
- Explain implications

# Visualizations
Briefly introduce each chart and its purpose

# Conclusions and Recommendations
Summarize the main takeaways and suggest actionable next steps

Write in a professional yet accessible tone. Make the data come alive through storytelling.
Use markdown formatting for headers, lists, and emphasis.
"""


def create_storytelling_prompt() -> PromptTemplate:
    """Create and return the storytelling prompt template."""
    return PromptTemplate(
        input_variables=[
            "dataset_info",
            "analysis_summary",
            "insights",
            "visualizations",
            "chart_explanations"
        ],
        template=STORYTELLING_PROMPT_TEMPLATE
    )
