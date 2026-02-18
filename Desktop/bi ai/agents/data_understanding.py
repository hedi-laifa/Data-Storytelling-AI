"""
Data Understanding Agent - Loads, validates, and cleans datasets.

This agent is responsible for:
- Loading CSV and Excel files
- Validating file formats
- Handling missing values
- Removing duplicates
- Detecting column types
- Normalizing column names
- Generating descriptive statistics
- Returning cleaned DataFrame and metadata
"""

from pathlib import Path
from typing import Dict, List, Tuple, Any, Optional
import pandas as pd
import numpy as np
from datetime import datetime
import re

from agents import BaseAgent, AgentException
from models import DatasetMetadata


class DataUnderstandingAgent(BaseAgent[Path, Tuple[pd.DataFrame, DatasetMetadata, Dict[str, Any]]]):
    """
    Agent responsible for data understanding, validation, and cleaning.
    
    This agent performs comprehensive data quality checks and preprocessing
    to prepare datasets for analysis.
    """
    
    def __init__(
        self,
        handle_missing: str = "auto",
        remove_duplicates: bool = True,
        normalize_columns: bool = True
    ):
        """
        Initialize the DataUnderstandingAgent.
        
        Args:
            handle_missing: Strategy for handling missing values
                - "auto": Automatically decide based on data type
                - "drop": Drop rows with missing values
                - "fill": Fill missing values
                - "keep": Keep missing values as-is
            remove_duplicates: Whether to remove duplicate rows
            normalize_columns: Whether to normalize column names
        """
        super().__init__(name="DataUnderstandingAgent")
        
        self.handle_missing = handle_missing
        self.remove_duplicates = remove_duplicates
        self.normalize_columns = normalize_columns
        
        self.logger.info(f"Configuration: handle_missing={handle_missing}, "
                        f"remove_duplicates={remove_duplicates}, "
                        f"normalize_columns={normalize_columns}")
    
    def execute(self, input_data: Path) -> Tuple[pd.DataFrame, DatasetMetadata, Dict[str, Any]]:
        """
        Execute the data understanding pipeline.
        
        Args:
            input_data: Path to the dataset file
        
        Returns:
            Tuple of (cleaned DataFrame, metadata, statistics dictionary)
        
        Raises:
            AgentException: If data understanding fails
        """
        try:
            self.validate_input(input_data)
            
            self.logger.info(f"Starting data understanding for: {input_data}")
            
            # Stage 1: Load data
            self.logger.info("[1/6] Loading dataset...")
            df_raw = self._load_dataset(input_data)
            original_shape = df_raw.shape
            self.logger.info(f"Loaded: {original_shape[0]} rows × {original_shape[1]} columns")
            
            # Stage 2: Validate format
            self.logger.info("[2/6] Validating file format...")
            self._validate_format(df_raw, input_data)
            
            # Stage 3: Normalize column names
            if self.normalize_columns:
                self.logger.info("[3/6] Normalizing column names...")
                df_raw = self._normalize_column_names(df_raw)
            else:
                self.logger.info("[3/6] Skipping column normalization")
            
            # Stage 4: Remove duplicates
            if self.remove_duplicates:
                self.logger.info("[4/6] Removing duplicate rows...")
                df_clean = self._remove_duplicates(df_raw)
            else:
                df_clean = df_raw.copy()
                self.logger.info("[4/6] Skipping duplicate removal")
            
            # Stage 5: Handle missing values
            self.logger.info("[5/6] Handling missing values...")
            df_clean = self._handle_missing_values(df_clean)
            
            # Stage 6: Detect column types and generate statistics
            self.logger.info("[6/6] Detecting types and generating statistics...")
            column_types = self._detect_column_types(df_clean)
            statistics = self._generate_statistics(df_clean, column_types)
            
            # Create metadata
            metadata = self._create_metadata(df_clean, input_data, statistics)
            
            # Add processing summary
            statistics['processing_summary'] = {
                'original_rows': original_shape[0],
                'original_columns': original_shape[1],
                'final_rows': df_clean.shape[0],
                'final_columns': df_clean.shape[1],
                'rows_removed': original_shape[0] - df_clean.shape[0],
                'duplicates_removed': original_shape[0] - df_raw.drop_duplicates().shape[0] if self.remove_duplicates else 0,
                'columns_renamed': self.normalize_columns
            }
            
            self.logger.info(f"Data understanding complete: {df_clean.shape[0]} rows × {df_clean.shape[1]} columns")
            self.logger.info(f"Quality: {statistics['data_quality']['quality_score']:.1%} overall quality score")
            
            return df_clean, metadata, statistics
            
        except Exception as e:
            raise AgentException(self.name, f"Data understanding failed: {str(e)}", e)
    
    def _load_dataset(self, file_path: Path) -> pd.DataFrame:
        """
        Load dataset from file with comprehensive error handling.
        
        Args:
            file_path: Path to the dataset file
        
        Returns:
            Loaded DataFrame
        
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file format is unsupported
        """
        if not file_path.exists():
            raise FileNotFoundError(f"Dataset not found: {file_path}")
        
        if not file_path.is_file():
            raise ValueError(f"Path is not a file: {file_path}")
        
        suffix = file_path.suffix.lower()
        
        try:
            if suffix == '.csv':
                # Try different encodings
                for encoding in ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']:
                    try:
                        df = pd.read_csv(file_path, encoding=encoding)
                        self.logger.info(f"Successfully loaded CSV with {encoding} encoding")
                        return df
                    except UnicodeDecodeError:
                        continue
                raise ValueError("Could not decode CSV file with any supported encoding")
                
            elif suffix in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path, engine='openpyxl' if suffix == '.xlsx' else None)
                return df
                
            elif suffix == '.json':
                df = pd.read_json(file_path)
                return df
                
            elif suffix == '.parquet':
                df = pd.read_parquet(file_path)
                return df
                
            else:
                raise ValueError(f"Unsupported file format: {suffix}. "
                               f"Supported formats: .csv, .xlsx, .xls, .json, .parquet")
        
        except Exception as e:
            raise ValueError(f"Failed to load file {file_path}: {str(e)}")
    
    def _validate_format(self, df: pd.DataFrame, file_path: Path) -> None:
        """
        Validate the loaded DataFrame format.
        
        Args:
            df: DataFrame to validate
            file_path: Original file path
        
        Raises:
            ValueError: If validation fails
        """
        # Check if DataFrame is empty
        if df.empty:
            raise ValueError(f"Dataset is empty: {file_path}")
        
        # Check if DataFrame has columns
        if len(df.columns) == 0:
            raise ValueError(f"Dataset has no columns: {file_path}")
        
        # Check for unnamed columns
        unnamed_cols = [col for col in df.columns if str(col).startswith('Unnamed:')]
        if unnamed_cols:
            self.logger.warning(f"Found {len(unnamed_cols)} unnamed columns: {unnamed_cols}")
        
        # Check for duplicate column names
        duplicate_cols = df.columns[df.columns.duplicated()].tolist()
        if duplicate_cols:
            self.logger.warning(f"Found duplicate column names: {duplicate_cols}")
            # Rename duplicates
            df.columns = self._make_unique_column_names(df.columns)
        
        self.logger.info(f"Format validation passed: {len(df)} rows, {len(df.columns)} columns")
    
    def _make_unique_column_names(self, columns: pd.Index) -> List[str]:
        """
        Make column names unique by appending numbers to duplicates.
        
        Args:
            columns: Column index
        
        Returns:
            List of unique column names
        """
        seen = {}
        new_columns = []
        
        for col in columns:
            col_str = str(col)
            if col_str in seen:
                seen[col_str] += 1
                new_columns.append(f"{col_str}_{seen[col_str]}")
            else:
                seen[col_str] = 0
                new_columns.append(col_str)
        
        return new_columns
    
    def _normalize_column_names(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Normalize column names to a consistent format.
        
        Transformations:
        - Convert to lowercase
        - Replace spaces with underscores
        - Remove special characters
        - Ensure names are valid Python identifiers
        
        Args:
            df: DataFrame with columns to normalize
        
        Returns:
            DataFrame with normalized column names
        """
        df = df.copy()
        original_columns = df.columns.tolist()
        
        normalized_columns = []
        for col in df.columns:
            # Convert to string and lowercase
            col_str = str(col).lower()
            
            # Replace spaces and hyphens with underscores
            col_str = re.sub(r'[\s\-]+', '_', col_str)
            
            # Remove special characters except underscores
            col_str = re.sub(r'[^a-z0-9_]', '', col_str)
            
            # Remove leading/trailing underscores
            col_str = col_str.strip('_')
            
            # Remove consecutive underscores
            col_str = re.sub(r'_+', '_', col_str)
            
            # Ensure it doesn't start with a number
            if col_str and col_str[0].isdigit():
                col_str = f"col_{col_str}"
            
            # Default name if empty
            if not col_str:
                col_str = f"column_{len(normalized_columns)}"
            
            normalized_columns.append(col_str)
        
        # Ensure uniqueness
        normalized_columns = self._make_unique_column_names(pd.Index(normalized_columns))
        
        # Log changes
        changes = [(orig, norm) for orig, norm in zip(original_columns, normalized_columns) if orig != norm]
        if changes:
            self.logger.info(f"Renamed {len(changes)} columns")
            for orig, norm in changes[:5]:  # Log first 5
                self.logger.debug(f"  '{orig}' → '{norm}'")
            if len(changes) > 5:
                self.logger.debug(f"  ... and {len(changes) - 5} more")
        
        df.columns = normalized_columns
        return df
    
    def _remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Remove duplicate rows from DataFrame.
        
        Args:
            df: DataFrame to process
        
        Returns:
            DataFrame with duplicates removed
        """
        original_count = len(df)
        df_clean = df.drop_duplicates()
        duplicates_removed = original_count - len(df_clean)
        
        if duplicates_removed > 0:
            self.logger.info(f"Removed {duplicates_removed} duplicate rows "
                           f"({duplicates_removed/original_count*100:.1f}%)")
        else:
            self.logger.info("No duplicate rows found")
        
        return df_clean
    
    def _handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Handle missing values based on the configured strategy.
        
        Args:
            df: DataFrame to process
        
        Returns:
            DataFrame with missing values handled
        """
        df_clean = df.copy()
        missing_summary = df.isnull().sum()
        total_missing = missing_summary.sum()
        
        if total_missing == 0:
            self.logger.info("No missing values found")
            return df_clean
        
        missing_cols = missing_summary[missing_summary > 0]
        self.logger.info(f"Found {total_missing} missing values across {len(missing_cols)} columns")
        
        if self.handle_missing == "drop":
            original_count = len(df_clean)
            df_clean = df_clean.dropna()
            self.logger.info(f"Dropped {original_count - len(df_clean)} rows with missing values")
        
        elif self.handle_missing == "fill":
            for col in missing_cols.index:
                if df_clean[col].dtype in [np.float64, np.int64]:
                    # Fill numeric columns with median
                    fill_value = df_clean[col].median()
                    df_clean[col].fillna(fill_value, inplace=True)
                    self.logger.debug(f"Filled {col} with median: {fill_value}")
                else:
                    # Fill categorical with mode or 'Unknown'
                    mode_values = df_clean[col].mode()
                    fill_value = mode_values[0] if len(mode_values) > 0 else 'Unknown'
                    df_clean[col].fillna(fill_value, inplace=True)
                    self.logger.debug(f"Filled {col} with mode/Unknown: {fill_value}")
        
        elif self.handle_missing == "auto":
            # Smart handling based on percentage
            for col in missing_cols.index:
                missing_pct = (missing_cols[col] / len(df_clean)) * 100
                
                if missing_pct > 50:
                    # Drop columns with >50% missing
                    df_clean.drop(columns=[col], inplace=True)
                    self.logger.info(f"Dropped column '{col}' ({missing_pct:.1f}% missing)")
                
                elif missing_pct > 5:
                    # Fill columns with 5-50% missing
                    if df_clean[col].dtype in [np.float64, np.int64]:
                        fill_value = df_clean[col].median()
                        df_clean[col].fillna(fill_value, inplace=True)
                    else:
                        mode_values = df_clean[col].mode()
                        fill_value = mode_values[0] if len(mode_values) > 0 else 'Unknown'
                        df_clean[col].fillna(fill_value, inplace=True)
                    self.logger.debug(f"Filled '{col}' ({missing_pct:.1f}% missing)")
                
                # else: keep as-is for <5% missing
        
        else:  # "keep"
            self.logger.info("Keeping missing values as-is")
        
        return df_clean
    
    def _detect_column_types(self, df: pd.DataFrame) -> Dict[str, str]:
        """
        Detect semantic types of columns beyond pandas dtypes.
        
        Args:
            df: DataFrame to analyze
        
        Returns:
            Dictionary mapping column names to semantic types
        """
        column_types = {}
        
        for col in df.columns:
            dtype = df[col].dtype
            
            # Check for datetime
            if pd.api.types.is_datetime64_any_dtype(dtype):
                column_types[col] = 'datetime'
            
            # Check for numeric
            elif pd.api.types.is_numeric_dtype(dtype):
                # Distinguish between continuous and discrete
                unique_ratio = df[col].nunique() / len(df)
                if unique_ratio < 0.05 or df[col].nunique() < 20:
                    column_types[col] = 'categorical_numeric'
                else:
                    column_types[col] = 'continuous'
            
            # Check for boolean
            elif pd.api.types.is_bool_dtype(dtype):
                column_types[col] = 'boolean'
            
            # Check for categorical/object
            else:
                unique_count = df[col].nunique()
                if unique_count < 10:
                    column_types[col] = 'categorical_low'
                elif unique_count < 50:
                    column_types[col] = 'categorical_medium'
                else:
                    column_types[col] = 'text'
        
        return column_types
    
    def _generate_statistics(
        self, 
        df: pd.DataFrame, 
        column_types: Dict[str, str]
    ) -> Dict[str, Any]:
        """
        Generate comprehensive descriptive statistics.
        
        Args:
            df: DataFrame to analyze
            column_types: Detected column types
        
        Returns:
            Dictionary with statistics
        """
        statistics = {
            'basic': {
                'rows': len(df),
                'columns': len(df.columns),
                'memory_mb': df.memory_usage(deep=True).sum() / (1024**2),
                'total_cells': len(df) * len(df.columns)
            },
            'column_types': column_types,
            'type_distribution': {},
            'numeric_summary': {},
            'categorical_summary': {},
            'data_quality': {}
        }
        
        # Type distribution
        type_counts = {}
        for col_type in column_types.values():
            type_counts[col_type] = type_counts.get(col_type, 0) + 1
        statistics['type_distribution'] = type_counts
        
        # Numeric columns summary
        numeric_cols = [col for col, t in column_types.items() 
                       if t in ['continuous', 'categorical_numeric']]
        if numeric_cols:
            statistics['numeric_summary'] = df[numeric_cols].describe().to_dict()
        
        # Categorical columns summary
        categorical_cols = [col for col, t in column_types.items() 
                          if 'categorical' in t or t == 'text']
        if categorical_cols:
            cat_summary = {}
            for col in categorical_cols[:10]:  # Limit to first 10
                cat_summary[col] = {
                    'unique_values': int(df[col].nunique()),
                    'most_common': str(df[col].mode()[0]) if not df[col].mode().empty else None,
                    'most_common_count': int(df[col].value_counts().iloc[0]) if len(df[col]) > 0 else 0
                }
            statistics['categorical_summary'] = cat_summary
        
        # Data quality metrics
        total_missing = df.isnull().sum().sum()
        total_cells = len(df) * len(df.columns)
        
        statistics['data_quality'] = {
            'completeness': 1 - (total_missing / total_cells) if total_cells > 0 else 0,
            'missing_values': int(total_missing),
            'missing_percentage': (total_missing / total_cells * 100) if total_cells > 0 else 0,
            'quality_score': self._calculate_quality_score(df, column_types)
        }
        
        return statistics
    
    def _calculate_quality_score(self, df: pd.DataFrame, column_types: Dict[str, str]) -> float:
        """
        Calculate overall data quality score (0-1).
        
        Args:
            df: DataFrame to evaluate
            column_types: Detected column types
        
        Returns:
            Quality score between 0 and 1
        """
        scores = []
        
        # Completeness score
        total_cells = len(df) * len(df.columns)
        total_missing = df.isnull().sum().sum()
        completeness = 1 - (total_missing / total_cells) if total_cells > 0 else 0
        scores.append(completeness)
        
        # Uniqueness score (inverse of duplicate rate)
        duplicate_rate = 1 - (len(df.drop_duplicates()) / len(df)) if len(df) > 0 else 0
        uniqueness = 1 - duplicate_rate
        scores.append(uniqueness)
        
        # Type consistency score (all columns have identifiable types)
        type_consistency = len([t for t in column_types.values() if t != 'text']) / len(column_types) if column_types else 0
        scores.append(type_consistency)
        
        # Calculate weighted average
        weights = [0.4, 0.3, 0.3]  # Weights for completeness, uniqueness, consistency
        quality_score = sum(s * w for s, w in zip(scores, weights))
        
        return quality_score
    
    def _create_metadata(
        self, 
        df: pd.DataFrame, 
        file_path: Path,
        statistics: Dict[str, Any]
    ) -> DatasetMetadata:
        """
        Create dataset metadata object.
        
        Args:
            df: Cleaned DataFrame
            file_path: Original file path
            statistics: Generated statistics
        
        Returns:
            DatasetMetadata object
        """
        return DatasetMetadata(
            path=file_path,
            name=file_path.stem,
            shape=df.shape,
            columns=df.columns.tolist(),
            dtypes={col: str(dtype) for col, dtype in df.dtypes.items()},
            missing_values={col: int(df[col].isna().sum()) for col in df.columns},
            memory_usage=int(df.memory_usage(deep=True).sum())
        )
