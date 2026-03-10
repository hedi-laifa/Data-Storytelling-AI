"""
Dataset Manager

This module manages the current dataset state and ensures memory is cleared between datasets.
"""

from typing import Optional, Dict, Any
import pandas as pd
from pathlib import Path


class DatasetManager:
    """
    Singleton class to manage the current dataset.
    
    This ensures that:
    - Only one dataset is active at a time
    - Memory is cleared when a new dataset is loaded
    - Previous datasets are not mixed with current analysis
    """
    
    _instance = None
    _current_dataset: Optional[pd.DataFrame] = None
    _current_metadata: Optional[Dict[str, Any]] = None
    _current_file_path: Optional[Path] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatasetManager, cls).__new__(cls)
        return cls._instance
    
    def set_dataset(
        self,
        dataframe: pd.DataFrame,
        metadata: Dict[str, Any],
        file_path: str
    ) -> None:
        """
        Set the current dataset, clearing any previous dataset.
        
        Args:
            dataframe: The pandas DataFrame
            metadata: Metadata about the dataset
            file_path: Path to the original file
        """
        # Clear previous dataset from memory
        self.clear()
        
        # Set new dataset
        self._current_dataset = dataframe.copy()
        self._current_metadata = metadata.copy()
        self._current_file_path = Path(file_path)
    
    def get_dataset(self) -> Optional[pd.DataFrame]:
        """Get the current dataset."""
        return self._current_dataset
    
    def get_metadata(self) -> Optional[Dict[str, Any]]:
        """Get the current dataset metadata."""
        return self._current_metadata
    
    def get_file_path(self) -> Optional[Path]:
        """Get the current file path."""
        return self._current_file_path
    
    def is_loaded(self) -> bool:
        """Check if a dataset is currently loaded."""
        return self._current_dataset is not None
    
    def clear(self) -> None:
        """Clear the current dataset from memory."""
        if self._current_dataset is not None:
            del self._current_dataset
            self._current_dataset = None
        
        if self._current_metadata is not None:
            del self._current_metadata
            self._current_metadata = None
        
        self._current_file_path = None
    
    def get_column_names(self) -> list:
        """Get the column names of the current dataset."""
        if self._current_dataset is not None:
            return self._current_dataset.columns.tolist()
        return []
    
    def get_numeric_columns(self) -> list:
        """Get numeric column names."""
        if self._current_dataset is not None:
            return self._current_dataset.select_dtypes(include=['int64', 'float64']).columns.tolist()
        return []
    
    def get_categorical_columns(self) -> list:
        """Get categorical column names."""
        if self._current_dataset is not None:
            return self._current_dataset.select_dtypes(include=['object']).columns.tolist()
        return []
    
    def get_shape(self) -> Optional[tuple]:
        """Get the shape of the current dataset."""
        if self._current_dataset is not None:
            return self._current_dataset.shape
        return None
