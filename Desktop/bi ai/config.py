"""
Configuration module for the AI Data Storytelling System.

Provides application-wide settings and the Grok LLM factory for xAI.

Usage:
    from config import Config, create_grok_llm

    llm = create_grok_llm()          # ChatOpenAI → xAI Grok-2
    llm = create_grok_llm(temperature=0.7)  # More creative output
"""

from pathlib import Path
from typing import Dict, Any
import os

from dotenv import load_dotenv

# Load .env file if present
load_dotenv()


def create_grok_llm(temperature: float = 0):
    """
    Create a LangChain ChatOpenAI instance configured for Groq.

    Groq's OpenAI-compatible endpoint allows us to reuse langchain-openai
    simply by pointing base_url at https://api.groq.com/openai/v1.

    Requires GROQ_API_KEY environment variable (or .env file).

    Args:
        temperature: Sampling temperature.  0 = fully deterministic output.

    Returns:
        langchain_openai.ChatOpenAI configured for llama-3.3-70b-versatile.

    Raises:
        ValueError: If GROQ_API_KEY is not set.
    """
    from langchain_openai import ChatOpenAI

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError(
            "GROQ_API_KEY environment variable is not set. "
            "Add it to your .env file:  GROQ_API_KEY=gsk-..."
        )

    return ChatOpenAI(
        model="llama-3.3-70b-versatile",
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1",
        temperature=temperature,
    )


class Config:
    """Application-wide configuration constants."""

    # ── Paths ─────────────────────────────────────────────────────────────
    BASE_DIR: Path = Path(__file__).parent
    REPORTS_DIR: Path = BASE_DIR / "reports"
    CHARTS_DIR: Path = REPORTS_DIR / "charts"
    DATA_DIR: Path = BASE_DIR / "data"
    LOGS_DIR: Path = BASE_DIR / "logs"
    TEMP_DIR: Path = BASE_DIR / "temp_uploads"

    # ── LLM settings (xAI Grok) ───────────────────────────────────────────
    LLM_MODEL: str = "grok-2"
    LLM_BASE_URL: str = "https://api.x.ai/v1"
    LLM_TEMPERATURE: float = 0

    # ── Logging ───────────────────────────────────────────────────────────
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_FILE: str = "storytelling_system.log"

    # ── Analysis settings ─────────────────────────────────────────────────
    MAX_CORRELATIONS: int = 10
    SIGNIFICANCE_LEVEL: float = 0.05
    MIN_SAMPLE_SIZE: int = 30

    # ── Visualization settings ────────────────────────────────────────────
    FIGURE_SIZE: tuple = (10, 6)
    DPI: int = 150
    CHART_STYLE: str = "seaborn-v0_8-darkgrid"
    COLOR_PALETTE: str = "husl"

    # ── Strict chart limits ───────────────────────────────────────────────
    # Maximum charts generated for an entire dataset analysis run
    MAX_CHARTS_PER_DATASET: int = 8
    # Maximum charts a single AI chat question may produce
    MAX_CHARTS_PER_QUESTION: int = 1

    # ── Report settings ───────────────────────────────────────────────────
    MAX_INSIGHTS: int = 8
    INCLUDE_TECHNICAL_DETAILS: bool = True

    @classmethod
    def create_directories(cls) -> None:
        """Create all required directories if they do not already exist."""
        for directory in [
            cls.REPORTS_DIR,
            cls.CHARTS_DIR,
            cls.DATA_DIR,
            cls.LOGS_DIR,
            cls.TEMP_DIR,
        ]:
            directory.mkdir(parents=True, exist_ok=True)

    @classmethod
    def to_dict(cls) -> Dict[str, Any]:
        """Return configuration as a plain dictionary."""
        return {
            key: value
            for key, value in cls.__dict__.items()
            if not key.startswith("_") and not callable(value)
        }


# Ensure directories exist as soon as the module is imported
Config.create_directories()

