"""
Prompt Templates Module

This module contains all LangChain prompt templates used in the data storytelling pipeline.
"""

from .analysis_prompt import ANALYSIS_PROMPT_TEMPLATE, create_analysis_prompt
from .insight_prompt import INSIGHT_PROMPT_TEMPLATE, create_insight_prompt
from .chart_prompt import CHART_SELECTION_PROMPT_TEMPLATE, create_chart_selection_prompt
from .explanation_prompt import EXPLANATION_PROMPT_TEMPLATE, create_explanation_prompt
from .storytelling_prompt import STORYTELLING_PROMPT_TEMPLATE, create_storytelling_prompt

__all__ = [
    'ANALYSIS_PROMPT_TEMPLATE',
    'INSIGHT_PROMPT_TEMPLATE',
    'CHART_SELECTION_PROMPT_TEMPLATE',
    'EXPLANATION_PROMPT_TEMPLATE',
    'STORYTELLING_PROMPT_TEMPLATE',
    'create_analysis_prompt',
    'create_insight_prompt',
    'create_chart_selection_prompt',
    'create_explanation_prompt',
    'create_storytelling_prompt',
]
