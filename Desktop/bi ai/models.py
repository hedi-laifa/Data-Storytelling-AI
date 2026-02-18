"""
Data models for the Autonomous Data Storytelling System.

Contains dataclasses and types used across the system.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
from pathlib import Path
from datetime import datetime
import pandas as pd


@dataclass
class DatasetMetadata:
    """Metadata about a dataset."""
    path: Path
    name: str
    shape: tuple
    columns: List[str]
    dtypes: Dict[str, str]
    missing_values: Dict[str, int]
    memory_usage: int
    loaded_at: datetime = field(default_factory=datetime.now)


@dataclass
class StatisticalInsight:
    """Statistical insight from data analysis."""
    insight_type: str  # e.g., "correlation", "distribution", "outlier", "trend"
    title: str
    description: str
    significance: float  # 0.0 to 1.0
    data: Dict[str, Any]
    variables: List[str]


@dataclass
class ChartSpecification:
    """Specification for a chart to be generated."""
    chart_id: str
    chart_type: str  # e.g., "scatter", "histogram", "heatmap", "box"
    title: str
    variables: List[str]
    data: pd.DataFrame
    parameters: Dict[str, Any] = field(default_factory=dict)
    file_path: Optional[Path] = None


@dataclass
class GeneratedChart:
    """Information about a generated chart."""
    specification: ChartSpecification
    file_path: Path
    description: str
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class DataStory:
    """Complete data story with insights and visualizations."""
    dataset_metadata: DatasetMetadata
    statistical_insights: List[StatisticalInsight]
    generated_charts: List[GeneratedChart]
    narrative_report: str
    report_path: Optional[Path] = None
    created_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "dataset_name": self.dataset_metadata.name,
            "dataset_shape": self.dataset_metadata.shape,
            "num_insights": len(self.statistical_insights),
            "num_charts": len(self.generated_charts),
            "report_path": str(self.report_path) if self.report_path else None,
            "created_at": self.created_at.isoformat()
        }
