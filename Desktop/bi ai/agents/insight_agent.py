"""
Insight Agent - Generates advanced statistical insights and patterns.

This agent is responsible for:
- Generating summary statistics
- Computing correlation matrices
- Detecting trends using linear regression
- Detecting outliers using IQR and Z-score methods
- Identifying significant patterns
- Ranking most important insights
- Returning structured dictionary output
"""

from typing import Dict, List, Tuple, Any, Optional
import pandas as pd
import numpy as np
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
import warnings

from agents import BaseAgent, AgentException
from config import Config


class InsightAgent(BaseAgent[pd.DataFrame, Dict[str, Any]]):
    """
    Agent responsible for generating advanced statistical insights.
    
    This agent performs comprehensive analysis including:
    - Descriptive statistics
    - Correlation analysis
    - Trend detection
    - Outlier detection
    - Pattern identification
    - Insight ranking
    """
    
    def __init__(
        self,
        significance_level: float = 0.05,
        outlier_method: str = "both",
        min_correlation: float = 0.3,
        top_insights: int = 20
    ):
        """
        Initialize the InsightAgent.
        
        Args:
            significance_level: Statistical significance threshold (default: 0.05)
            outlier_method: Method for outlier detection
                - "iqr": Interquartile range method
                - "zscore": Z-score method (>3 std devs)
                - "both": Use both methods
            min_correlation: Minimum correlation to consider significant
            top_insights: Number of top insights to return
        """
        super().__init__(name="InsightAgent")
        
        self.significance_level = significance_level
        self.outlier_method = outlier_method
        self.min_correlation = min_correlation
        self.top_insights = top_insights
        
        self.logger.info(f"Configuration: significance={significance_level}, "
                        f"outlier_method={outlier_method}, "
                        f"min_correlation={min_correlation}")
    
    def execute(self, input_data: pd.DataFrame) -> Dict[str, Any]:
        """
        Execute the insight generation pipeline.
        
        Args:
            input_data: Cleaned DataFrame to analyze
        
        Returns:
            Dictionary with comprehensive insights
        
        Raises:
            AgentException: If insight generation fails
        """
        try:
            self.validate_input(input_data)
            
            if input_data.empty:
                raise ValueError("Input DataFrame is empty")
            
            self.logger.info(f"Generating insights for dataset: {input_data.shape}")
            
            insights = {
                'metadata': self._generate_metadata(input_data),
                'summary_statistics': {},
                'correlations': {},
                'trends': {},
                'outliers': {},
                'patterns': {},
                'ranked_insights': []
            }
            
            # Get numeric and categorical columns
            numeric_cols = input_data.select_dtypes(include=[np.number]).columns.tolist()
            categorical_cols = input_data.select_dtypes(include=['object', 'category']).columns.tolist()
            
            self.logger.info(f"Analyzing {len(numeric_cols)} numeric and {len(categorical_cols)} categorical columns")
            
            # Stage 1: Summary Statistics
            self.logger.info("[1/6] Generating summary statistics...")
            insights['summary_statistics'] = self._generate_summary_stats(input_data, numeric_cols, categorical_cols)
            
            # Stage 2: Correlation Analysis
            if len(numeric_cols) >= 2:
                self.logger.info("[2/6] Computing correlation matrix...")
                insights['correlations'] = self._compute_correlations(input_data[numeric_cols])
            else:
                self.logger.info("[2/6] Skipping correlation (insufficient numeric columns)")
                insights['correlations'] = {'message': 'Need at least 2 numeric columns'}
            
            # Stage 3: Trend Detection
            if len(numeric_cols) >= 2:
                self.logger.info("[3/6] Detecting trends...")
                insights['trends'] = self._detect_trends(input_data, numeric_cols)
            else:
                self.logger.info("[3/6] Skipping trend detection")
                insights['trends'] = {'message': 'Need at least 2 numeric columns'}
            
            # Stage 4: Outlier Detection
            if numeric_cols:
                self.logger.info("[4/6] Detecting outliers...")
                insights['outliers'] = self._detect_outliers(input_data, numeric_cols)
            else:
                self.logger.info("[4/6] Skipping outlier detection (no numeric columns)")
                insights['outliers'] = {'message': 'No numeric columns'}
            
            # Stage 5: Pattern Identification
            self.logger.info("[5/6] Identifying patterns...")
            insights['patterns'] = self._identify_patterns(input_data, numeric_cols, categorical_cols)
            
            # Stage 6: Rank Insights
            self.logger.info("[6/6] Ranking insights by importance...")
            insights['ranked_insights'] = self._rank_insights(insights)
            
            insights['summary'] = self._generate_summary(insights)
            
            self.logger.info(f"Generated {len(insights['ranked_insights'])} ranked insights")
            
            return insights
            
        except Exception as e:
            raise AgentException(self.name, f"Insight generation failed: {str(e)}", e)
    
    def _generate_metadata(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Generate metadata about the dataset."""
        return {
            'rows': len(df),
            'columns': len(df.columns),
            'numeric_columns': len(df.select_dtypes(include=[np.number]).columns),
            'categorical_columns': len(df.select_dtypes(include=['object', 'category']).columns),
            'total_cells': len(df) * len(df.columns),
            'memory_usage_mb': df.memory_usage(deep=True).sum() / (1024**2)
        }
    
    def _generate_summary_stats(
        self,
        df: pd.DataFrame,
        numeric_cols: List[str],
        categorical_cols: List[str]
    ) -> Dict[str, Any]:
        """
        Generate comprehensive summary statistics.
        
        Args:
            df: DataFrame to analyze
            numeric_cols: List of numeric column names
            categorical_cols: List of categorical column names
        
        Returns:
            Dictionary with summary statistics
        """
        summary = {
            'numeric': {},
            'categorical': {}
        }
        
        # Numeric statistics
        if numeric_cols:
            for col in numeric_cols:
                data = df[col].dropna()
                if len(data) > 0:
                    summary['numeric'][col] = {
                        'count': int(len(data)),
                        'mean': float(data.mean()),
                        'median': float(data.median()),
                        'std': float(data.std()),
                        'min': float(data.min()),
                        'max': float(data.max()),
                        'q25': float(data.quantile(0.25)),
                        'q75': float(data.quantile(0.75)),
                        'skewness': float(data.skew()),
                        'kurtosis': float(data.kurtosis()),
                        'range': float(data.max() - data.min()),
                        'cv': float(data.std() / data.mean()) if data.mean() != 0 else 0  # Coefficient of variation
                    }
        
        # Categorical statistics
        if categorical_cols:
            for col in categorical_cols[:10]:  # Limit to 10 for performance
                data = df[col].dropna()
                if len(data) > 0:
                    value_counts = data.value_counts()
                    summary['categorical'][col] = {
                        'count': int(len(data)),
                        'unique': int(data.nunique()),
                        'top_value': str(value_counts.index[0]) if len(value_counts) > 0 else None,
                        'top_frequency': int(value_counts.iloc[0]) if len(value_counts) > 0 else 0,
                        'top_percentage': float(value_counts.iloc[0] / len(data) * 100) if len(value_counts) > 0 else 0,
                        'entropy': float(stats.entropy(value_counts.values)) if len(value_counts) > 0 else 0
                    }
        
        return summary
    
    def _compute_correlations(self, df_numeric: pd.DataFrame) -> Dict[str, Any]:
        """
        Compute correlation matrix and identify significant correlations.
        
        Args:
            df_numeric: DataFrame with only numeric columns
        
        Returns:
            Dictionary with correlation analysis
        """
        # Compute Pearson correlation matrix
        corr_matrix = df_numeric.corr()
        
        # Find significant correlations
        significant_correlations = []
        
        for i in range(len(corr_matrix.columns)):
            for j in range(i + 1, len(corr_matrix.columns)):
                col1 = corr_matrix.columns[i]
                col2 = corr_matrix.columns[j]
                corr_value = corr_matrix.iloc[i, j]
                
                if abs(corr_value) >= self.min_correlation and not np.isnan(corr_value):
                    # Calculate p-value
                    n = len(df_numeric[[col1, col2]].dropna())
                    if n > 2:
                        t_stat = corr_value * np.sqrt(n - 2) / np.sqrt(1 - corr_value**2)
                        p_value = 2 * (1 - stats.t.cdf(abs(t_stat), n - 2))
                    else:
                        p_value = 1.0
                    
                    significant_correlations.append({
                        'variable1': col1,
                        'variable2': col2,
                        'correlation': float(corr_value),
                        'abs_correlation': float(abs(corr_value)),
                        'direction': 'positive' if corr_value > 0 else 'negative',
                        'strength': self._correlation_strength(abs(corr_value)),
                        'p_value': float(p_value),
                        'significant': p_value < self.significance_level
                    })
        
        # Sort by absolute correlation
        significant_correlations.sort(key=lambda x: x['abs_correlation'], reverse=True)
        
        return {
            'matrix': corr_matrix.to_dict(),
            'significant_pairs': significant_correlations[:20],  # Top 20
            'total_significant': len([c for c in significant_correlations if c['significant']]),
            'strongest': significant_correlations[0] if significant_correlations else None
        }
    
    def _correlation_strength(self, abs_corr: float) -> str:
        """Classify correlation strength."""
        if abs_corr >= 0.7:
            return 'strong'
        elif abs_corr >= 0.5:
            return 'moderate'
        elif abs_corr >= 0.3:
            return 'weak'
        else:
            return 'very_weak'
    
    def _detect_trends(self, df: pd.DataFrame, numeric_cols: List[str]) -> Dict[str, Any]:
        """
        Detect trends using linear regression.
        
        Args:
            df: DataFrame to analyze
            numeric_cols: List of numeric columns
        
        Returns:
            Dictionary with trend analysis
        """
        trends = []
        
        # Try to find time-based columns or use index
        time_col = None
        for col in df.columns:
            if 'date' in col.lower() or 'time' in col.lower():
                try:
                    df[col] = pd.to_datetime(df[col])
                    time_col = col
                    break
                except:
                    pass
        
        # Use row index if no time column
        if time_col is None:
            X = np.arange(len(df)).reshape(-1, 1)
        else:
            X = pd.to_datetime(df[time_col]).astype(np.int64).values.reshape(-1, 1)
        
        # Analyze trends for each numeric column
        for col in numeric_cols:
            y = df[col].values
            
            # Remove NaN values
            mask = ~np.isnan(y)
            if mask.sum() < 3:  # Need at least 3 points
                continue
            
            X_clean = X[mask]
            y_clean = y[mask]
            
            # Fit linear regression
            model = LinearRegression()
            model.fit(X_clean, y_clean)
            
            # Calculate metrics
            y_pred = model.predict(X_clean)
            r_squared = model.score(X_clean, y_clean)
            slope = float(model.coef_[0])
            
            # Determine trend direction and strength
            if abs(slope) > 1e-10:  # Not flat
                direction = 'increasing' if slope > 0 else 'decreasing'
                
                # Statistical significance of slope
                n = len(y_clean)
                residuals = y_clean - y_pred
                mse = np.mean(residuals**2)
                se = np.sqrt(mse / (n - 2))
                t_stat = slope / (se / np.sqrt(np.sum((X_clean - X_clean.mean())**2)))
                p_value = 2 * (1 - stats.t.cdf(abs(t_stat), n - 2))
                
                trends.append({
                    'variable': col,
                    'slope': slope,
                    'direction': direction,
                    'r_squared': float(r_squared),
                    'p_value': float(p_value),
                    'significant': p_value < self.significance_level,
                    'trend_strength': 'strong' if r_squared > 0.7 else 'moderate' if r_squared > 0.3 else 'weak'
                })
        
        # Sort by R-squared
        trends.sort(key=lambda x: x['r_squared'], reverse=True)
        
        return {
            'detected_trends': trends,
            'total_trends': len(trends),
            'significant_trends': len([t for t in trends if t['significant']]),
            'strongest_trend': trends[0] if trends else None
        }
    
    def _detect_outliers(self, df: pd.DataFrame, numeric_cols: List[str]) -> Dict[str, Any]:
        """
        Detect outliers using IQR and Z-score methods.
        
        Args:
            df: DataFrame to analyze
            numeric_cols: List of numeric columns
        
        Returns:
            Dictionary with outlier analysis
        """
        outliers = {
            'by_column': {},
            'summary': {}
        }
        
        total_outliers_iqr = 0
        total_outliers_zscore = 0
        
        for col in numeric_cols:
            data = df[col].dropna()
            if len(data) < 4:  # Need enough data points
                continue
            
            col_outliers = {
                'iqr_method': {},
                'zscore_method': {},
                'combined': {}
            }
            
            # IQR Method
            if self.outlier_method in ['iqr', 'both']:
                Q1 = data.quantile(0.25)
                Q3 = data.quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                iqr_outliers = data[(data < lower_bound) | (data > upper_bound)]
                
                col_outliers['iqr_method'] = {
                    'count': int(len(iqr_outliers)),
                    'percentage': float(len(iqr_outliers) / len(data) * 100),
                    'lower_bound': float(lower_bound),
                    'upper_bound': float(upper_bound),
                    'min_outlier': float(iqr_outliers.min()) if len(iqr_outliers) > 0 else None,
                    'max_outlier': float(iqr_outliers.max()) if len(iqr_outliers) > 0 else None
                }
                total_outliers_iqr += len(iqr_outliers)
            
            # Z-Score Method
            if self.outlier_method in ['zscore', 'both']:
                z_scores = np.abs(stats.zscore(data, nan_policy='omit'))
                zscore_outliers = data[z_scores > 3]
                
                col_outliers['zscore_method'] = {
                    'count': int(len(zscore_outliers)),
                    'percentage': float(len(zscore_outliers) / len(data) * 100),
                    'threshold': 3.0,
                    'min_outlier': float(zscore_outliers.min()) if len(zscore_outliers) > 0 else None,
                    'max_outlier': float(zscore_outliers.max()) if len(zscore_outliers) > 0 else None
                }
                total_outliers_zscore += len(zscore_outliers)
            
            # Combined (outliers detected by both methods)
            if self.outlier_method == 'both':
                Q1 = data.quantile(0.25)
                Q3 = data.quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                z_scores = np.abs(stats.zscore(data, nan_policy='omit'))
                
                combined_mask = ((data < lower_bound) | (data > upper_bound)) & (z_scores > 3)
                combined_outliers = data[combined_mask]
                
                col_outliers['combined'] = {
                    'count': int(len(combined_outliers)),
                    'percentage': float(len(combined_outliers) / len(data) * 100)
                }
            
            outliers['by_column'][col] = col_outliers
        
        # Summary
        outliers['summary'] = {
            'total_outliers_iqr': total_outliers_iqr,
            'total_outliers_zscore': total_outliers_zscore,
            'columns_with_outliers': len([c for c in outliers['by_column'].values() 
                                         if c.get('iqr_method', {}).get('count', 0) > 0])
        }
        
        return outliers
    
    def _identify_patterns(
        self,
        df: pd.DataFrame,
        numeric_cols: List[str],
        categorical_cols: List[str]
    ) -> Dict[str, Any]:
        """
        Identify significant patterns in the data.
        
        Args:
            df: DataFrame to analyze
            numeric_cols: List of numeric columns
            categorical_cols: List of categorical columns
        
        Returns:
            Dictionary with identified patterns
        """
        patterns = {
            'distribution_patterns': [],
            'categorical_patterns': [],
            'relationship_patterns': []
        }
        
        # Distribution patterns (skewness, kurtosis)
        for col in numeric_cols:
            data = df[col].dropna()
            if len(data) < 3:
                continue
            
            skewness = data.skew()
            kurtosis = data.kurtosis()
            
            # Identify notable distribution patterns
            if abs(skewness) > 1:
                patterns['distribution_patterns'].append({
                    'variable': col,
                    'pattern': 'highly_skewed',
                    'direction': 'right' if skewness > 0 else 'left',
                    'skewness': float(skewness),
                    'description': f'{col} is highly {"right" if skewness > 0 else "left"}-skewed'
                })
            
            if kurtosis > 3:
                patterns['distribution_patterns'].append({
                    'variable': col,
                    'pattern': 'heavy_tails',
                    'kurtosis': float(kurtosis),
                    'description': f'{col} has heavy tails (more outliers than normal distribution)'
                })
            elif kurtosis < -1:
                patterns['distribution_patterns'].append({
                    'variable': col,
                    'pattern': 'light_tails',
                    'kurtosis': float(kurtosis),
                    'description': f'{col} has light tails (fewer outliers than normal distribution)'
                })
        
        # Categorical patterns (dominance, balance)
        for col in categorical_cols[:5]:  # Limit for performance
            data = df[col].dropna()
            if len(data) < 2:
                continue
            
            value_counts = data.value_counts()
            if len(value_counts) == 0:
                continue
            
            # Check for dominance (one category > 70%)
            max_pct = value_counts.iloc[0] / len(data)
            if max_pct > 0.7:
                patterns['categorical_patterns'].append({
                    'variable': col,
                    'pattern': 'dominant_category',
                    'dominant_value': str(value_counts.index[0]),
                    'percentage': float(max_pct * 100),
                    'description': f'{value_counts.index[0]} dominates {col} ({max_pct*100:.1f}%)'
                })
            
            # Check for balance (relatively even distribution)
            entropy = stats.entropy(value_counts.values)
            max_entropy = np.log(len(value_counts))
            if max_entropy > 0 and entropy / max_entropy > 0.9:
                patterns['categorical_patterns'].append({
                    'variable': col,
                    'pattern': 'balanced_distribution',
                    'entropy': float(entropy),
                    'description': f'{col} has a balanced distribution across categories'
                })
        
        # Relationship patterns (groups of correlated variables)
        if len(numeric_cols) >= 3:
            corr_matrix = df[numeric_cols].corr()
            
            # Find clusters of highly correlated variables
            for i, col1 in enumerate(corr_matrix.columns):
                high_corr_vars = []
                for j, col2 in enumerate(corr_matrix.columns):
                    if i != j and abs(corr_matrix.iloc[i, j]) > 0.7:
                        high_corr_vars.append(col2)
                
                if len(high_corr_vars) >= 2:
                    patterns['relationship_patterns'].append({
                        'pattern': 'correlation_cluster',
                        'primary_variable': col1,
                        'related_variables': high_corr_vars,
                        'description': f'{col1} is highly correlated with {len(high_corr_vars)} other variables'
                    })
        
        return patterns
    
    def _rank_insights(self, insights: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Rank insights by importance and significance.
        
        Args:
            insights: Dictionary with all generated insights
        
        Returns:
            List of ranked insights with scores
        """
        ranked = []
        
        # Correlations
        if 'significant_pairs' in insights.get('correlations', {}):
            for corr in insights['correlations']['significant_pairs'][:10]:
                if corr['significant']:
                    importance = abs(corr['correlation']) * (1 - corr['p_value'])
                    ranked.append({
                        'type': 'correlation',
                        'importance': float(importance),
                        'description': f"Strong {corr['strength']} {corr['direction']} correlation "
                                      f"between {corr['variable1']} and {corr['variable2']} "
                                      f"(r={corr['correlation']:.3f}, p={corr['p_value']:.4f})",
                        'details': corr
                    })
        
        # Trends
        if 'detected_trends' in insights.get('trends', {}):
            for trend in insights['trends']['detected_trends'][:10]:
                if trend['significant']:
                    importance = trend['r_squared'] * (1 - trend['p_value'])
                    ranked.append({
                        'type': 'trend',
                        'importance': float(importance),
                        'description': f"{trend['direction'].capitalize()} trend in {trend['variable']} "
                                      f"(R²={trend['r_squared']:.3f}, p={trend['p_value']:.4f})",
                        'details': trend
                    })
        
        # Outliers
        if 'by_column' in insights.get('outliers', {}):
            for col, outlier_info in insights['outliers']['by_column'].items():
                iqr_count = outlier_info.get('iqr_method', {}).get('count', 0)
                iqr_pct = outlier_info.get('iqr_method', {}).get('percentage', 0)
                
                if iqr_count > 0 and iqr_pct > 1:  # At least 1% outliers
                    importance = min(iqr_pct / 10, 1.0)  # Scale to 0-1
                    ranked.append({
                        'type': 'outlier',
                        'importance': float(importance),
                        'description': f"{col} has {iqr_count} outliers ({iqr_pct:.1f}% of data)",
                        'details': outlier_info
                    })
        
        # Patterns
        for pattern in insights.get('patterns', {}).get('distribution_patterns', []):
            ranked.append({
                'type': 'distribution_pattern',
                'importance': 0.6,  # Medium importance
                'description': pattern['description'],
                'details': pattern
            })
        
        for pattern in insights.get('patterns', {}).get('categorical_patterns', []):
            ranked.append({
                'type': 'categorical_pattern',
                'importance': 0.5,
                'description': pattern['description'],
                'details': pattern
            })
        
        # Sort by importance
        ranked.sort(key=lambda x: x['importance'], reverse=True)
        
        # Return top N
        return ranked[:self.top_insights]
    
    def _generate_summary(self, insights: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a high-level summary of all insights."""
        return {
            'total_insights': len(insights['ranked_insights']),
            'significant_correlations': insights.get('correlations', {}).get('total_significant', 0),
            'significant_trends': insights.get('trends', {}).get('significant_trends', 0),
            'total_outliers': insights.get('outliers', {}).get('summary', {}).get('total_outliers_iqr', 0),
            'distribution_patterns': len(insights.get('patterns', {}).get('distribution_patterns', [])),
            'categorical_patterns': len(insights.get('patterns', {}).get('categorical_patterns', [])),
            'top_insight': insights['ranked_insights'][0]['description'] if insights['ranked_insights'] else None
        }
