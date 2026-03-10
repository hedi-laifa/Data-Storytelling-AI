"""
Data Loader Tool

This module provides a LangChain tool for loading and preprocessing datasets.
"""

from typing import Dict, Any, Optional
from pathlib import Path
import pandas as pd
import numpy as np
from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field


class DataLoaderInput(BaseModel):
    """Input schema for DataLoaderTool."""
    file_path: str = Field(description="Path to the CSV or Excel file to load")
    handle_missing: str = Field(
        default="auto",
        description="Strategy for handling missing values: auto, drop, fill, or keep"
    )


class DataLoaderTool(BaseTool):
    """Tool for loading and preprocessing datasets."""
    
    name: str = "data_loader"
    description: str = (
        "Loads a dataset from a CSV or Excel file, performs basic preprocessing, "
        "and returns metadata and statistics about the dataset."
    )
    args_schema: type[BaseModel] = DataLoaderInput
    
    def _run(self, file_path: str, handle_missing: str = "auto") -> Dict[str, Any]:
        """
        Load and preprocess a dataset.
        
        Args:
            file_path: Path to the dataset file
            handle_missing: Strategy for handling missing values
            
        Returns:
            Dictionary containing the processed data and metadata
        """
        try:
            # Load the dataset
            file_path_obj = Path(file_path)
            
            if not file_path_obj.exists():
                return {"error": f"File not found: {file_path}"}
            
            # Read the file based on extension
            if file_path_obj.suffix.lower() == '.csv':
                df = pd.read_csv(file_path)
            elif file_path_obj.suffix.lower() in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path)
            else:
                return {"error": f"Unsupported file type: {file_path_obj.suffix}"}
            
            # Store original shape
            original_shape = df.shape
            
            # Handle missing values
            if handle_missing == "drop":
                df = df.dropna()
            elif handle_missing == "fill":
                # Fill numeric columns with median, categorical with mode
                for col in df.columns:
                    if df[col].dtype in ['int64', 'float64']:
                        df[col].fillna(df[col].median(), inplace=True)
                    else:
                        df[col].fillna(df[col].mode()[0] if len(df[col].mode()) > 0 else "Unknown", inplace=True)
            elif handle_missing == "auto":
                # Auto strategy: drop if >30% missing, else fill
                for col in df.columns:
                    missing_pct = df[col].isna().sum() / len(df)
                    if missing_pct > 0.3:
                        df = df.drop(columns=[col])
                    elif missing_pct > 0:
                        if df[col].dtype in ['int64', 'float64']:
                            df[col].fillna(df[col].median(), inplace=True)
                        else:
                            df[col].fillna(df[col].mode()[0] if len(df[col].mode()) > 0 else "Unknown", inplace=True)
            
            # Remove duplicates
            df = df.drop_duplicates()
            
            # Gather metadata
            metadata = {
                "file_name": file_path_obj.name,
                "original_shape": original_shape,
                "processed_shape": df.shape,
                "num_rows": len(df),
                "num_columns": len(df.columns),
                "columns": df.columns.tolist(),
                "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
                "missing_values": df.isnull().sum().to_dict(),
                "numeric_columns": df.select_dtypes(include=[np.number]).columns.tolist(),
                "categorical_columns": df.select_dtypes(include=['object']).columns.tolist(),
            }
            
            # Generate statistics
            statistics = {
                "numeric_summary": df.describe().to_dict() if len(metadata["numeric_columns"]) > 0 else {},
                "sample_data": df.head(5).to_dict(),
            }
            
            # Calculate correlations for numeric columns
            if len(metadata["numeric_columns"]) > 1:
                corr_matrix = df[metadata["numeric_columns"]].corr()
                # Get top correlations
                correlations = []
                for i, col1 in enumerate(corr_matrix.columns):
                    for j, col2 in enumerate(corr_matrix.columns):
                        if i < j:  # Avoid duplicates
                            corr_value = corr_matrix.iloc[i, j]
                            if abs(corr_value) > 0.3:  # Only significant correlations
                                correlations.append({
                                    "variable1": col1,
                                    "variable2": col2,
                                    "correlation": float(corr_value)
                                })
                statistics["correlations"] = sorted(correlations, key=lambda x: abs(x["correlation"]), reverse=True)[:10]
            else:
                statistics["correlations"] = []
            
            return {
                "success": True,
                "metadata": metadata,
                "statistics": statistics,
                "dataframe": df,  # This will be stored in the dataset manager
            }
            
        except Exception as e:
            return {"error": f"Failed to load dataset: {str(e)}"}
    
    async def _arun(self, file_path: str, handle_missing: str = "auto") -> Dict[str, Any]:
        """Async version (not implemented, calls sync version)."""
        return self._run(file_path, handle_missing)


def load_dataset(file_path: str, handle_missing: str = "auto") -> Dict[str, Any]:
    """
    Convenience function to load a dataset.
    
    Args:
        file_path: Path to the dataset file
        handle_missing: Strategy for handling missing values
        
    Returns:
        Dictionary containing the processed data and metadata
    """
    tool = DataLoaderTool()
    return tool._run(file_path, handle_missing)
