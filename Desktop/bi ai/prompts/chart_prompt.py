"""
Chart Selection Prompt Template

This module contains the prompt template for selecting the optimal charts to generate.
IMPORTANT: Only 3-5 charts should be selected.
"""

from langchain_core.prompts import PromptTemplate


CHART_SELECTION_PROMPT_TEMPLATE = """You are a senior data analyst and visualization expert. Select the most valuable charts to help users understand the key insights in this dataset.

Data Analysis:
{analysis_result}

Key Insights:
{insights}

Available Columns:
{columns}

CHART SELECTION RULES:
- Generate a MAXIMUM of 8 charts. Generate FEWER if fewer meaningful charts exist — do NOT force irrelevant visualizations.
- Each chart must reveal a genuinely important insight: trends over time, category comparisons, value distributions, or variable correlations.
- Choose chart type based on data:
    * time/date variable → line
    * categorical vs numeric → bar
    * category proportions (≤8 categories) → pie
    * single numeric column distribution → histogram
    * two numeric variables → scatter
    * multiple numeric columns → heatmap (chart_type: "heatmap", no x/y variable needed)
- AVOID redundant charts. Do NOT show the same relationship twice.
- SKIP ID columns, constant columns, metadata fields, and irrelevant technical columns.
- Include a clear explanation (2–3 sentences) for each chart describing what it shows and the key insight.

Return ONLY a JSON array:
[
  {{
    "chart_type": "bar",
    "title": "Sales by Region",
    "x_variable": "region",
    "y_variable": "sales",
    "insight": "The North region leads total sales, indicating strongest market demand there."
  }},
  {{
    "chart_type": "heatmap",
    "title": "Correlation Heatmap",
    "x_variable": null,
    "y_variable": null,
    "insight": "Shows which numeric variables are strongly correlated with each other."
  }},
  ...
]

MAXIMUM 8 CHARTS. Quality over quantity.
"""


def create_chart_selection_prompt() -> PromptTemplate:
    """Create and return the chart selection prompt template."""
    return PromptTemplate(
        input_variables=["analysis_result", "insights", "columns"],
        template=CHART_SELECTION_PROMPT_TEMPLATE
    )
