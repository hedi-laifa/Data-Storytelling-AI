"""
Data Analyzer Agent - Analyzes datasets and extracts statistical insights.

This agent is responsible for:
- Loading and validating datasets
- Computing descriptive statistics
- Identifying correlations and patterns
- Detecting outliers and anomalies
- Generating statistical insights
"""

from pathlib import Path
from typing import List, Tuple
import pandas as pd
import numpy as np
from scipy import stats
from agents import BaseAgent, AgentException
from models import DatasetMetadata, StatisticalInsight
from config import Config


class DataAnalyzerAgent(BaseAgent[Path, Tuple[pd.DataFrame, DatasetMetadata, List[StatisticalInsight]]]):
    """
    Agent responsible for analyzing datasets and extracting insights.
    """
    
    def __init__(self):
        super().__init__(name="DataAnalyzerAgent")
    
    def execute(
        self, 
        input_data: Path
    ) -> Tuple[pd.DataFrame, DatasetMetadata, List[StatisticalInsight]]:
        """
        Analyze a dataset and extract insights.
        
        Args:
            input_data: Path to the dataset file
        
        Returns:
            Tuple of (DataFrame, metadata, insights list)
        
        Raises:
            AgentException: If analysis fails
        """
        try:
            self.validate_input(input_data)
            self.logger.info(f"Loading dataset from: {input_data}")
            
            # Load dataset
            df = self._load_dataset(input_data)
            self.logger.info(f"Dataset loaded: {df.shape[0]} rows, {df.shape[1]} columns")
            
            # Extract metadata
            metadata = self._extract_metadata(df, input_data)
            
            # Generate insights
            insights = self._generate_insights(df)
            self.logger.info(f"Generated {len(insights)} insights")
            
            return df, metadata, insights
            
        except Exception as e:
            raise AgentException(self.name, f"Failed to analyze dataset: {str(e)}", e)
    
    def _load_dataset(self, file_path: Path) -> pd.DataFrame:
        """
        Load dataset from file.
        
        Supports CSV, Excel, JSON, and Parquet formats.
        """
        if not file_path.exists():
            raise FileNotFoundError(f"Dataset not found: {file_path}")
        
        suffix = file_path.suffix.lower()
        
        if suffix == '.csv':
            return pd.read_csv(file_path)
        elif suffix in ['.xlsx', '.xls']:
            return pd.read_excel(file_path)
        elif suffix == '.json':
            return pd.read_json(file_path)
        elif suffix == '.parquet':
            return pd.read_parquet(file_path)
        else:
            raise ValueError(f"Unsupported file format: {suffix}")
    
    def _extract_metadata(self, df: pd.DataFrame, file_path: Path) -> DatasetMetadata:
        """Extract metadata from the dataset."""
        return DatasetMetadata(
            path=file_path,
            name=file_path.stem,
            shape=df.shape,
            columns=df.columns.tolist(),
            dtypes={col: str(dtype) for col, dtype in df.dtypes.items()},
            missing_values={col: int(df[col].isna().sum()) for col in df.columns},
            memory_usage=int(df.memory_usage(deep=True).sum())
        )
    
    def _generate_insights(self, df: pd.DataFrame) -> List[StatisticalInsight]:
        """Generate statistical insights from the dataset."""
        insights = []
        
        # Identify numeric and categorical columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
        
        # Distribution insights
        insights.extend(self._analyze_distributions(df, numeric_cols))
        
        # Correlation insights
        if len(numeric_cols) >= 2:
            insights.extend(self._analyze_correlations(df, numeric_cols))
        
        # Outlier detection
        insights.extend(self._detect_outliers(df, numeric_cols))
        
        # Categorical insights
        if categorical_cols:
            insights.extend(self._analyze_categorical(df, categorical_cols))
        
        # Sort by significance
        insights.sort(key=lambda x: x.significance, reverse=True)
        
        return insights[:Config.MAX_INSIGHTS]
    
    def _analyze_distributions(
        self, 
        df: pd.DataFrame, 
        numeric_cols: List[str]
    ) -> List[StatisticalInsight]:
        """Analyze distributions of numeric variables."""
        insights = []
        
        for col in numeric_cols:
            data = df[col].dropna()
            if len(data) < Config.MIN_SAMPLE_SIZE:
                continue
            
            # Basic statistics
            mean_val = float(data.mean())
            median_val = float(data.median())
            std_val = float(data.std())
            skewness = float(data.skew())
            
            # Test for normality
            _, p_value = stats.normaltest(data) if len(data) >= 8 else (0, 1)
            
            significance = min(abs(skewness) / 3, 1.0)  # Normalize skewness
            
            description = (
                f"{col}: Mean={mean_val:.2f}, Median={median_val:.2f}, "
                f"Std={std_val:.2f}, Skewness={skewness:.2f}. "
            )
            
            if abs(skewness) > 1:
                description += f"Highly {'right' if skewness > 0 else 'left'}-skewed distribution."
            else:
                description += "Approximately symmetric distribution."
            
            insights.append(StatisticalInsight(
                insight_type="distribution",
                title=f"Distribution Analysis: {col}",
                description=description,
                significance=significance,
                data={
                    "mean": mean_val,
                    "median": median_val,
                    "std": std_val,
                    "skewness": skewness,
                    "normality_p_value": float(p_value)
                },
                variables=[col]
            ))
        
        return insights
    
    def _analyze_correlations(
        self, 
        df: pd.DataFrame, 
        numeric_cols: List[str]
    ) -> List[StatisticalInsight]:
        """Analyze correlations between numeric variables."""
        insights = []
        
        corr_matrix = df[numeric_cols].corr()
        
        # Find strong correlations
        for i in range(len(numeric_cols)):
            for j in range(i + 1, len(numeric_cols)):
                col1, col2 = numeric_cols[i], numeric_cols[j]
                corr_val = corr_matrix.loc[col1, col2]
                
                if abs(corr_val) > 0.5:  # Moderate to strong correlation
                    significance = abs(corr_val)
                    
                    direction = "positive" if corr_val > 0 else "negative"
                    strength = (
                        "strong" if abs(corr_val) > 0.7 
                        else "moderate"
                    )
                    
                    description = (
                        f"Found {strength} {direction} correlation ({corr_val:.3f}) "
                        f"between {col1} and {col2}."
                    )
                    
                    insights.append(StatisticalInsight(
                        insight_type="correlation",
                        title=f"Correlation: {col1} vs {col2}",
                        description=description,
                        significance=significance,
                        data={"correlation": float(corr_val)},
                        variables=[col1, col2]
                    ))
        
        return sorted(insights, key=lambda x: x.significance, reverse=True)[:Config.MAX_CORRELATIONS]
    
    def _detect_outliers(
        self, 
        df: pd.DataFrame, 
        numeric_cols: List[str]
    ) -> List[StatisticalInsight]:
        """Detect outliers using IQR method."""
        insights = []
        
        for col in numeric_cols:
            data = df[col].dropna()
            if len(data) < Config.MIN_SAMPLE_SIZE:
                continue
            
            Q1 = data.quantile(0.25)
            Q3 = data.quantile(0.75)
            IQR = Q3 - Q1
            
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outliers = data[(data < lower_bound) | (data > upper_bound)]
            outlier_count = len(outliers)
            outlier_pct = (outlier_count / len(data)) * 100
            
            if outlier_count > 0:
                significance = min(outlier_pct / 10, 1.0)
                
                description = (
                    f"{col} contains {outlier_count} outliers ({outlier_pct:.1f}% of data). "
                    f"Range: [{lower_bound:.2f}, {upper_bound:.2f}]"
                )
                
                insights.append(StatisticalInsight(
                    insight_type="outlier",
                    title=f"Outlier Detection: {col}",
                    description=description,
                    significance=significance,
                    data={
                        "outlier_count": int(outlier_count),
                        "outlier_percentage": float(outlier_pct),
                        "lower_bound": float(lower_bound),
                        "upper_bound": float(upper_bound)
                    },
                    variables=[col]
                ))
        
        return insights
    
    def _analyze_categorical(
        self, 
        df: pd.DataFrame, 
        categorical_cols: List[str]
    ) -> List[StatisticalInsight]:
        """Analyze categorical variables."""
        insights = []
        
        for col in categorical_cols[:5]:  # Limit to 5 categorical variables
            value_counts = df[col].value_counts()
            
            if len(value_counts) > 100:  # Skip high-cardinality columns
                continue
            
            top_category = value_counts.index[0]
            top_count = value_counts.iloc[0]
            top_pct = (top_count / len(df)) * 100
            
            significance = min(top_pct / 50, 1.0)
            
            description = (
                f"{col} has {len(value_counts)} unique values. "
                f"Most frequent: '{top_category}' ({top_count} occurrences, {top_pct:.1f}%)"
            )
            
            insights.append(StatisticalInsight(
                insight_type="categorical",
                title=f"Categorical Analysis: {col}",
                description=description,
                significance=significance,
                data={
                    "unique_count": int(len(value_counts)),
                    "top_category": str(top_category),
                    "top_count": int(top_count),
                    "top_percentage": float(top_pct)
                },
                variables=[col]
            ))
        
        return insights
