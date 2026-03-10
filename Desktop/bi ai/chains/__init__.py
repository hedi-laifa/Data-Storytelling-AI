"""
Chains Module

All LangChain LCEL chains used in the AI Data Storytelling pipeline.
Every chain accepts an ``llm`` parameter — use ``config.create_grok_llm()``
to obtain a ChatOpenAI instance configured for xAI Grok.
"""

from .analysis_chain import DataAnalysisChain
from .insight_chain import InsightGenerationChain
from .chart_selection_chain import ChartSelectionChain
from .explanation_chain import ChartExplanationChain
from .storytelling_chain import StorytellingChain

__all__ = [
    'DataAnalysisChain',
    'InsightGenerationChain',
    'ChartSelectionChain',
    'ChartExplanationChain',
    'StorytellingChain',
]
