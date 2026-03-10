"""
Data Analysis Prompt Template

This module contains the prompt template for analyzing dataset structure and statistics.
"""

from langchain_core.prompts import PromptTemplate


ANALYSIS_PROMPT_TEMPLATE = """You are an expert data analyst. Analyze the following dataset and provide a comprehensive understanding of its structure and content.

Dataset Information:
- Name: {dataset_name}
- Number of Rows: {num_rows}
- Number of Columns: {num_columns}

Columns and Data Types:
{columns_info}

Statistical Summary:
{statistics}

Missing Values:
{missing_values}

Sample Data (first 5 rows):
{sample_data}

Please provide:
1. An overview of the dataset structure
2. Identification of numeric and categorical columns
3. Assessment of data quality (missing values, potential issues)
4. Key characteristics of the data
5. Potential columns for analysis and visualization

Provide your analysis in a clear, structured format.
"""


def create_analysis_prompt() -> PromptTemplate:
    """Create and return the data analysis prompt template."""
    return PromptTemplate(
        input_variables=[
            "dataset_name",
            "num_rows",
            "num_columns",
            "columns_info",
            "statistics",
            "missing_values",
            "sample_data"
        ],
        template=ANALYSIS_PROMPT_TEMPLATE
    )
