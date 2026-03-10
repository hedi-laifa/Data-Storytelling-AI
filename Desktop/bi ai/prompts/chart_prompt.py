"""
Chart Selection Prompt Template

This module contains the prompt template for selecting the optimal charts to generate.
IMPORTANT: Only 3-5 charts should be selected.
"""

from langchain_core.prompts import PromptTemplate


CHART_SELECTION_PROMPT_TEMPLATE = """You are an expert data visualization specialist. Based on the insights and data analysis, select the BEST 3-5 charts to visualize the key findings.

Data Analysis:
{analysis_result}

Key Insights:
{insights}

Available Columns:
{columns}

IMPORTANT RULES:
- Select ONLY 3-5 charts (maximum 5)
- Choose simple chart types: bar chart, line chart, histogram, scatter plot
- Each chart should illustrate a different insight
- Avoid redundant or similar charts
- Prioritize clarity and simplicity
- Consider the story you want to tell

For each chart, specify:
1. Chart Type (bar/line/histogram/scatter)
2. Chart Title
3. X-axis variable
4. Y-axis variable (if applicable)
5. The insight it visualizes
6. Why this chart is important

Provide your response as a JSON array of chart specifications:
[
  {{
    "chart_type": "bar",
    "title": "Sales by Region",
    "x_variable": "region",
    "y_variable": "sales",
    "insight": "Regional sales distribution shows...",
    "importance": "Identifies top-performing regions"
  }},
  ...
]

Remember: MAXIMUM 5 CHARTS ONLY. Be selective and choose the most impactful visualizations.
"""


def create_chart_selection_prompt() -> PromptTemplate:
    """Create and return the chart selection prompt template."""
    return PromptTemplate(
        input_variables=[
            "analysis_result",
            "insights",
            "columns"
        ],
        template=CHART_SELECTION_PROMPT_TEMPLATE
    )
