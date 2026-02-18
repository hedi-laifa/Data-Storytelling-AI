"""
Configuration module for the Autonomous Data Storytelling System.

This module contains all configuration settings, paths, and constants
used throughout the application.
"""

from pathlib import Path
from typing import Dict, Any
import os


class Config:
    """Main configuration class for the storytelling system."""
    
    # Project paths
    BASE_DIR: Path = Path(__file__).parent
    REPORTS_DIR: Path = BASE_DIR / "reports"
    CHARTS_DIR: Path = REPORTS_DIR / "charts"
    DATA_DIR: Path = BASE_DIR / "data"
    LOGS_DIR: Path = BASE_DIR / "logs"
    
    # Logging configuration
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_FILE: str = "storytelling_system.log"
    
    # Analysis settings
    MAX_CORRELATIONS: int = 10
    SIGNIFICANCE_LEVEL: float = 0.05
    MIN_SAMPLE_SIZE: int = 30
    
    # Visualization settings
    FIGURE_SIZE: tuple = (10, 6)
    DPI: int = 300
    CHART_STYLE: str = "seaborn-v0_8-darkgrid"
    COLOR_PALETTE: str = "husl"
    
    # Report settings
    REPORT_TEMPLATE: str = "comprehensive"
    MAX_INSIGHTS: int = 15
    INCLUDE_TECHNICAL_DETAILS: bool = True
    
    @classmethod
    def create_directories(cls) -> None:
        """Create necessary directories if they don't exist."""
        directories = [
            cls.REPORTS_DIR,
            cls.CHARTS_DIR,
            cls.DATA_DIR,
            cls.LOGS_DIR
        ]
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def to_dict(cls) -> Dict[str, Any]:
        """Convert configuration to dictionary."""
        return {
            key: value for key, value in cls.__dict__.items()
            if not key.startswith('_') and not callable(value)
        }


# Initialize directories on import
Config.create_directories()
