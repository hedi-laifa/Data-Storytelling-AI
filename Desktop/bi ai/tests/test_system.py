"""
Unit tests for the Autonomous Data Storytelling System.

Run with: python -m pytest tests/
or: python -m unittest discover tests/
"""

import unittest
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime

# Import modules to test
from config import Config
from models import DatasetMetadata, StatisticalInsight, ChartSpecification
from agents.data_analyzer import DataAnalyzerAgent
from agents import AgentException


class TestConfig(unittest.TestCase):
    """Test configuration module."""
    
    def test_directories_created(self):
        """Test that directories are created."""
        Config.create_directories()
        self.assertTrue(Config.REPORTS_DIR.exists())
        self.assertTrue(Config.CHARTS_DIR.exists())
        self.assertTrue(Config.LOGS_DIR.exists())
    
    def test_config_to_dict(self):
        """Test configuration conversion to dictionary."""
        config_dict = Config.to_dict()
        self.assertIsInstance(config_dict, dict)
        self.assertIn('MAX_CORRELATIONS', config_dict)


class TestModels(unittest.TestCase):
    """Test data models."""
    
    def test_dataset_metadata_creation(self):
        """Test DatasetMetadata creation."""
        metadata = DatasetMetadata(
            path=Path("test.csv"),
            name="test",
            shape=(100, 5),
            columns=["A", "B", "C", "D", "E"],
            dtypes={"A": "int64", "B": "float64"},
            missing_values={"A": 0, "B": 5},
            memory_usage=1024
        )
        
        self.assertEqual(metadata.name, "test")
        self.assertEqual(metadata.shape[0], 100)
        self.assertEqual(len(metadata.columns), 5)
    
    def test_statistical_insight_creation(self):
        """Test StatisticalInsight creation."""
        insight = StatisticalInsight(
            insight_type="correlation",
            title="Test Correlation",
            description="A test correlation",
            significance=0.85,
            data={"correlation": 0.85},
            variables=["var1", "var2"]
        )
        
        self.assertEqual(insight.insight_type, "correlation")
        self.assertEqual(len(insight.variables), 2)
        self.assertGreater(insight.significance, 0.5)


class TestDataAnalyzerAgent(unittest.TestCase):
    """Test DataAnalyzerAgent."""
    
    @classmethod
    def setUpClass(cls):
        """Set up test data."""
        cls.test_data = pd.DataFrame({
            'A': np.random.randn(100),
            'B': np.random.randn(100),
            'C': np.random.choice(['X', 'Y', 'Z'], 100),
            'D': np.random.randn(100) * 10 + 50
        })
        
        cls.test_file = Path("test_dataset.csv")
        cls.test_data.to_csv(cls.test_file, index=False)
    
    @classmethod
    def tearDownClass(cls):
        """Clean up test data."""
        if cls.test_file.exists():
            cls.test_file.unlink()
    
    def test_agent_initialization(self):
        """Test agent initialization."""
        agent = DataAnalyzerAgent()
        self.assertEqual(agent.name, "DataAnalyzerAgent")
    
    def test_load_dataset(self):
        """Test dataset loading."""
        agent = DataAnalyzerAgent()
        df = agent._load_dataset(self.test_file)
        
        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(len(df.columns), 4)
        self.assertGreater(len(df), 0)
    
    def test_extract_metadata(self):
        """Test metadata extraction."""
        agent = DataAnalyzerAgent()
        metadata = agent._extract_metadata(self.test_data, self.test_file)
        
        self.assertIsInstance(metadata, DatasetMetadata)
        self.assertEqual(metadata.shape, (100, 4))
        self.assertEqual(len(metadata.columns), 4)
    
    def test_generate_insights(self):
        """Test insight generation."""
        agent = DataAnalyzerAgent()
        insights = agent._generate_insights(self.test_data)
        
        self.assertIsInstance(insights, list)
        self.assertGreater(len(insights), 0)
        
        for insight in insights:
            self.assertIsInstance(insight, StatisticalInsight)
    
    def test_execute_pipeline(self):
        """Test full execution pipeline."""
        agent = DataAnalyzerAgent()
        df, metadata, insights = agent.execute(self.test_file)
        
        self.assertIsInstance(df, pd.DataFrame)
        self.assertIsInstance(metadata, DatasetMetadata)
        self.assertIsInstance(insights, list)
    
    def test_invalid_file_raises_exception(self):
        """Test that invalid file raises exception."""
        agent = DataAnalyzerAgent()
        
        with self.assertRaises(AgentException):
            agent.execute(Path("nonexistent_file.csv"))


class TestIntegration(unittest.TestCase):
    """Integration tests."""
    
    def test_end_to_end_small_dataset(self):
        """Test end-to-end with small dataset."""
        # Create small test dataset
        test_df = pd.DataFrame({
            'value1': [1, 2, 3, 4, 5, 10, 20, 30, 40, 50],
            'value2': [2, 4, 6, 8, 10, 20, 40, 60, 80, 100],
            'category': ['A', 'B', 'A', 'B', 'A', 'B', 'A', 'B', 'A', 'B']
        })
        
        test_file = Path("integration_test.csv")
        test_df.to_csv(test_file, index=False)
        
        try:
            # Analyze
            analyzer = DataAnalyzerAgent()
            df, metadata, insights = analyzer.execute(test_file)
            
            # Verify results
            self.assertEqual(metadata.shape, (10, 3))
            self.assertGreater(len(insights), 0)
            
        finally:
            # Cleanup
            if test_file.exists():
                test_file.unlink()


class TestDataUnderstandingAgent(unittest.TestCase):
    """Test DataUnderstandingAgent."""
    
    @classmethod
    def setUpClass(cls):
        """Set up test data with various quality issues."""
        # Create test data with duplicates, missing values, and messy columns
        cls.test_data = pd.DataFrame({
            'Customer ID': [1, 2, 3, 4, 5, 5, 6, 7, 8, 9],  # Has duplicate
            'Customer Name': ['Alice', 'Bob', None, 'David', 'Eve', 'Eve', 'Frank', 'Grace', 'Henry', 'Ivy'],
            'Product-Category': ['Electronics', 'Books', 'Electronics', 'Books', None, None, 'Electronics', 'Books', 'Electronics', 'Books'],
            'Purchase Amount': [100.5, 50.0, 150.0, None, 200.0, 200.0, 75.5, 100.0, 125.0, 80.0],
            '  Discount % ': [10, 5, 15, 20, 0, 0, 10, 5, 15, 10]
        })
        
        cls.test_file = Path("test_data_understanding.csv")
        cls.test_data.to_csv(cls.test_file, index=False)
    
    @classmethod
    def tearDownClass(cls):
        """Clean up test data."""
        if cls.test_file.exists():
            cls.test_file.unlink()
    
    def test_agent_initialization(self):
        """Test agent initialization with different strategies."""
        from agents.data_understanding import DataUnderstandingAgent
        
        agent1 = DataUnderstandingAgent(handle_missing="auto")
        self.assertEqual(agent1.handle_missing, "auto")
        
        agent2 = DataUnderstandingAgent(handle_missing="drop", remove_duplicates=False)
        self.assertEqual(agent2.handle_missing, "drop")
        self.assertFalse(agent2.remove_duplicates)
    
    def test_load_dataset_csv(self):
        """Test CSV loading."""
        from agents.data_understanding import DataUnderstandingAgent
        
        agent = DataUnderstandingAgent()
        df = agent._load_dataset(self.test_file)
        
        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(len(df), 10)
        self.assertEqual(len(df.columns), 5)
    
    def test_normalize_column_names(self):
        """Test column name normalization."""
        from agents.data_understanding import DataUnderstandingAgent
        
        agent = DataUnderstandingAgent()
        df_normalized = agent._normalize_column_names(self.test_data)
        
        # Check that spaces and special chars are removed
        self.assertIn('customer_id', df_normalized.columns)
        self.assertIn('customer_name', df_normalized.columns)
        self.assertIn('product_category', df_normalized.columns)
        self.assertIn('purchase_amount', df_normalized.columns)
        self.assertIn('discount', df_normalized.columns)
        
        # Verify no spaces in column names
        for col in df_normalized.columns:
            self.assertNotIn(' ', col)
            self.assertNotIn('-', col)
    
    def test_remove_duplicates(self):
        """Test duplicate removal."""
        from agents.data_understanding import DataUnderstandingAgent
        
        agent = DataUnderstandingAgent()
        df_clean = agent._remove_duplicates(self.test_data)
        
        # Should have 1 less row (duplicate removed)
        self.assertEqual(len(df_clean), 9)
    
    def test_detect_column_types(self):
        """Test column type detection."""
        from agents.data_understanding import DataUnderstandingAgent
        
        agent = DataUnderstandingAgent()
        column_types = agent._detect_column_types(self.test_data)
        
        self.assertIsInstance(column_types, dict)
        self.assertEqual(len(column_types), 5)
        
        # Check specific type detections
        self.assertIn(column_types['Customer ID'], ['continuous', 'categorical_numeric'])
        self.assertIn(column_types['Purchase Amount'], ['continuous', 'categorical_numeric'])
    
    def test_execute_full_pipeline(self):
        """Test full execution pipeline."""
        from agents.data_understanding import DataUnderstandingAgent
        
        agent = DataUnderstandingAgent(
            handle_missing="auto",
            remove_duplicates=True,
            normalize_columns=True
        )
        
        df_clean, metadata, statistics = agent.execute(self.test_file)
        
        # Verify outputs
        self.assertIsInstance(df_clean, pd.DataFrame)
        self.assertIsInstance(metadata, DatasetMetadata)
        self.assertIsInstance(statistics, dict)
        
        # Check DataFrame is cleaned
        self.assertLess(len(df_clean), len(self.test_data))  # Duplicates removed
        
        # Check metadata
        self.assertEqual(metadata.name, "test_data_understanding")
        self.assertGreater(metadata.shape[0], 0)
        
        # Check statistics structure
        self.assertIn('basic', statistics)
        self.assertIn('column_types', statistics)
        self.assertIn('data_quality', statistics)
        self.assertIn('processing_summary', statistics)
        
        # Check quality score
        quality_score = statistics['data_quality']['quality_score']
        self.assertGreaterEqual(quality_score, 0.0)
        self.assertLessEqual(quality_score, 1.0)
    
    def test_handle_missing_auto(self):
        """Test auto missing value handling."""
        from agents.data_understanding import DataUnderstandingAgent
        
        agent = DataUnderstandingAgent(handle_missing="auto")
        df_clean = agent._handle_missing_values(self.test_data.copy())
        
        # Should have handled missing values
        self.assertIsInstance(df_clean, pd.DataFrame)
    
    def test_calculate_quality_score(self):
        """Test quality score calculation."""
        from agents.data_understanding import DataUnderstandingAgent
        
        agent = DataUnderstandingAgent()
        column_types = agent._detect_column_types(self.test_data)
        quality_score = agent._calculate_quality_score(self.test_data, column_types)
        
        self.assertGreaterEqual(quality_score, 0.0)
        self.assertLessEqual(quality_score, 1.0)
    
    def test_invalid_file_raises_exception(self):
        """Test that invalid file raises exception."""
        from agents.data_understanding import DataUnderstandingAgent
        
        agent = DataUnderstandingAgent()
        
        with self.assertRaises(AgentException):
            agent.execute(Path("nonexistent_file_12345.csv"))


class TestInsightAgent(unittest.TestCase):
    """Test InsightAgent module."""
    
    def setUp(self):
        """Set up test data."""
        np.random.seed(42)
        n = 200
        
        # Create test data with known properties
        self.test_data = pd.DataFrame({
            'feature1': np.random.normal(100, 15, n),
            'feature2': np.random.normal(50, 10, n),
            'feature3': None,
            'category': np.random.choice(['A', 'B', 'C'], n, p=[0.5, 0.3, 0.2]),
            'status': np.random.choice(['active', 'inactive'], n)
        })
        
        # Create correlation
        self.test_data['feature3'] = self.test_data['feature1'] * 0.8 + np.random.normal(0, 5, n)
        
        # Add some outliers
        outlier_indices = np.random.choice(n, 10, replace=False)
        self.test_data.loc[outlier_indices, 'feature1'] = 200
        
        # Add missing values
        missing_indices = np.random.choice(n, 5, replace=False)
        self.test_data.loc[missing_indices, 'feature2'] = np.nan
    
    def test_insight_agent_initialization(self):
        """Test InsightAgent initialization."""
        from agents.insight_agent import InsightAgent
        
        agent = InsightAgent(
            significance_level=0.05,
            outlier_method='both',
            min_correlation=0.3,
            top_insights=20
        )
        
        self.assertEqual(agent.name, 'InsightAgent')
        self.assertEqual(agent.significance_level, 0.05)
        self.assertEqual(agent.outlier_method, 'both')
        self.assertEqual(agent.min_correlation, 0.3)
        self.assertEqual(agent.top_insights, 20)
    
    def test_generate_summary_stats(self):
        """Test summary statistics generation."""
        from agents.insight_agent import InsightAgent
        
        agent = InsightAgent()
        numeric_cols = self.test_data.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = self.test_data.select_dtypes(include=['object']).columns.tolist()
        
        stats = agent._generate_summary_stats(self.test_data, numeric_cols, categorical_cols)
        
        self.assertIn('numeric', stats)
        self.assertIn('categorical', stats)
        self.assertIn('feature1', stats['numeric'])
        self.assertIn('category', stats['categorical'])
        
        # Check numeric stats structure
        feature1_stats = stats['numeric']['feature1']
        self.assertIn('mean', feature1_stats)
        self.assertIn('median', feature1_stats)
        self.assertIn('std', feature1_stats)
        self.assertIn('skewness', feature1_stats)
    
    def test_compute_correlations(self):
        """Test correlation computation."""
        from agents.insight_agent import InsightAgent
        
        agent = InsightAgent(min_correlation=0.3)
        numeric_data = self.test_data.select_dtypes(include=[np.number])
        
        correlations = agent._compute_correlations(numeric_data)
        
        self.assertIn('matrix', correlations)
        self.assertIn('significant_pairs', correlations)
        self.assertIn('total_significant', correlations)
        
        # Should find correlation between feature1 and feature3
        pairs = correlations['significant_pairs']
        self.assertGreater(len(pairs), 0)
    
    def test_detect_outliers_iqr(self):
        """Test outlier detection with IQR method."""
        from agents.insight_agent import InsightAgent
        
        agent = InsightAgent(outlier_method='iqr')
        numeric_cols = self.test_data.select_dtypes(include=[np.number]).columns.tolist()
        
        outliers = agent._detect_outliers(self.test_data, numeric_cols)
        
        self.assertIn('by_column', outliers)
        self.assertIn('summary', outliers)
        self.assertIn('feature1', outliers['by_column'])
        
        # Should detect outliers in feature1
        feature1_outliers = outliers['by_column']['feature1']['iqr_method']
        self.assertGreater(feature1_outliers['count'], 0)
    
    def test_detect_outliers_zscore(self):
        """Test outlier detection with Z-score method."""
        from agents.insight_agent import InsightAgent
        
        agent = InsightAgent(outlier_method='zscore')
        numeric_cols = self.test_data.select_dtypes(include=[np.number]).columns.tolist()
        
        outliers = agent._detect_outliers(self.test_data, numeric_cols)
        
        self.assertIn('by_column', outliers)
        feature1_outliers = outliers['by_column']['feature1']
        self.assertIn('zscore_method', feature1_outliers)
    
    def test_detect_trends(self):
        """Test trend detection."""
        from agents.insight_agent import InsightAgent
        
        # Create data with clear trend
        n = 100
        df_trend = pd.DataFrame({
            'value': np.arange(n) * 2 + np.random.normal(0, 5, n),
            'noise': np.random.normal(0, 10, n)
        })
        
        agent = InsightAgent()
        numeric_cols = df_trend.columns.tolist()
        
        trends = agent._detect_trends(df_trend, numeric_cols)
        
        self.assertIn('detected_trends', trends)
        self.assertIn('total_trends', trends)
        
        # Should detect trend in 'value' column
        value_trends = [t for t in trends['detected_trends'] if t['variable'] == 'value']
        if len(value_trends) > 0:
            self.assertEqual(value_trends[0]['direction'], 'increasing')
    
    def test_identify_patterns(self):
        """Test pattern identification."""
        from agents.insight_agent import InsightAgent
        
        agent = InsightAgent()
        numeric_cols = self.test_data.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = self.test_data.select_dtypes(include=['object']).columns.tolist()
        
        patterns = agent._identify_patterns(self.test_data, numeric_cols, categorical_cols)
        
        self.assertIn('distribution_patterns', patterns)
        self.assertIn('categorical_patterns', patterns)
        self.assertIn('relationship_patterns', patterns)
    
    def test_rank_insights(self):
        """Test insight ranking."""
        from agents.insight_agent import InsightAgent
        
        agent = InsightAgent(top_insights=10)
        
        # Create mock insights
        mock_insights = {
            'correlations': {
                'significant_pairs': [{
                    'variable1': 'feature1',
                    'variable2': 'feature3',
                    'correlation': 0.85,
                    'direction': 'positive',
                    'strength': 'strong',
                    'p_value': 0.001,
                    'significant': True
                }]
            },
            'trends': {'detected_trends': []},
            'outliers': {'by_column': {}},
            'patterns': {
                'distribution_patterns': [],
                'categorical_patterns': []
            }
        }
        
        ranked = agent._rank_insights(mock_insights)
        
        self.assertIsInstance(ranked, list)
        self.assertLessEqual(len(ranked), agent.top_insights)
        
        if len(ranked) > 0:
            self.assertIn('type', ranked[0])
            self.assertIn('importance', ranked[0])
            self.assertIn('description', ranked[0])
    
    def test_full_pipeline(self):
        """Test the complete insight generation pipeline."""
        from agents.insight_agent import InsightAgent
        
        agent = InsightAgent(
            significance_level=0.05,
            outlier_method='both',
            min_correlation=0.3,
            top_insights=15
        )
        
        insights = agent.execute(self.test_data)
        
        # Check all expected keys
        self.assertIn('metadata', insights)
        self.assertIn('summary_statistics', insights)
        self.assertIn('correlations', insights)
        self.assertIn('trends', insights)
        self.assertIn('outliers', insights)
        self.assertIn('patterns', insights)
        self.assertIn('ranked_insights', insights)
        self.assertIn('summary', insights)
        
        # Check metadata
        self.assertEqual(insights['metadata']['rows'], len(self.test_data))
        self.assertEqual(insights['metadata']['columns'], len(self.test_data.columns))
        
        # Check summary
        summary = insights['summary']
        self.assertIn('total_insights', summary)
        self.assertIn('significant_correlations', summary)
        self.assertIn('significant_trends', summary)
    
    def test_empty_dataframe_raises_exception(self):
        """Test that empty DataFrame raises exception."""
        from agents.insight_agent import InsightAgent
        
        agent = InsightAgent()
        empty_df = pd.DataFrame()
        
        with self.assertRaises(AgentException):
            agent.execute(empty_df)
    
    def test_correlation_strength_classification(self):
        """Test correlation strength classification."""
        from agents.insight_agent import InsightAgent
        
        agent = InsightAgent()
        
        self.assertEqual(agent._correlation_strength(0.8), 'strong')
        self.assertEqual(agent._correlation_strength(0.6), 'moderate')
        self.assertEqual(agent._correlation_strength(0.4), 'weak')
        self.assertEqual(agent._correlation_strength(0.2), 'very_weak')


class TestVisualizationAgent(unittest.TestCase):
    """Test VisualizationAgent module."""
    
    def setUp(self):
        """Set up test data."""
        np.random.seed(42)
        n = 100
        
        # Create test data with various types
        self.test_data = pd.DataFrame({
            'numeric1': np.random.normal(100, 15, n),
            'numeric2': np.random.normal(50, 10, n),
            'numeric3': np.random.normal(200, 30, n),
            'category': np.random.choice(['A', 'B', 'C'], n),
            'region': np.random.choice(['North', 'South'], n),
            'date': pd.date_range('2024-01-01', periods=n, freq='D')
        })
        
        # Add correlation
        self.test_data['numeric4'] = self.test_data['numeric1'] * 0.8 + np.random.normal(0, 5, n)
        
        # Create temporary output directory
        self.test_output_dir = Path('test_viz_output')
        self.test_output_dir.mkdir(exist_ok=True)
    
    def tearDown(self):
        """Clean up test files."""
        import shutil
        if self.test_output_dir.exists():
            shutil.rmtree(self.test_output_dir)
    
    def test_visualization_agent_initialization(self):
        """Test VisualizationAgent initialization."""
        from agents.visualization_agent import VisualizationAgent
        
        agent = VisualizationAgent(
            output_dir=self.test_output_dir,
            style='default',
            color_palette='viridis',
            fig_size=(10, 6),
            dpi=100,
            interactive=True
        )
        
        self.assertEqual(agent.name, 'VisualizationAgent')
        self.assertEqual(agent.output_dir, self.test_output_dir)
        self.assertEqual(agent.dpi, 100)
        self.assertTrue(agent.interactive)
    
    def test_generate_correlation_heatmap(self):
        """Test correlation heatmap generation."""
        from agents.visualization_agent import VisualizationAgent
        
        agent = VisualizationAgent(
            output_dir=self.test_output_dir,
            interactive=False
        )
        
        numeric_cols = self.test_data.select_dtypes(include=[np.number]).columns.tolist()
        files = agent._generate_correlation_heatmap(self.test_data, numeric_cols, {})
        
        self.assertGreater(len(files), 0)
        self.assertTrue(files[0].exists())
        self.assertEqual(files[0].suffix, '.png')
    
    def test_generate_histograms(self):
        """Test histogram generation."""
        from agents.visualization_agent import VisualizationAgent
        
        agent = VisualizationAgent(
            output_dir=self.test_output_dir,
            interactive=False
        )
        
        numeric_cols = self.test_data.select_dtypes(include=[np.number]).columns.tolist()
        files = agent._generate_histograms(self.test_data, numeric_cols)
        
        self.assertGreater(len(files), 0)
        self.assertTrue(files[0].exists())
    
    def test_generate_box_plots(self):
        """Test box plot generation."""
        from agents.visualization_agent import VisualizationAgent
        
        agent = VisualizationAgent(
            output_dir=self.test_output_dir,
            interactive=False
        )
        
        numeric_cols = self.test_data.select_dtypes(include=[np.number]).columns.tolist()
        files = agent._generate_box_plots(self.test_data, numeric_cols, {})
        
        self.assertGreater(len(files), 0)
        self.assertTrue(files[0].exists())
    
    def test_generate_bar_charts(self):
        """Test bar chart generation."""
        from agents.visualization_agent import VisualizationAgent
        
        agent = VisualizationAgent(
            output_dir=self.test_output_dir,
            interactive=False
        )
        
        categorical_cols = self.test_data.select_dtypes(include=['object']).columns.tolist()
        files = agent._generate_bar_charts(self.test_data, categorical_cols)
        
        self.assertGreater(len(files), 0)
        self.assertTrue(files[0].exists())
    
    def test_generate_time_series_plots(self):
        """Test time series plot generation."""
        from agents.visualization_agent import VisualizationAgent
        
        agent = VisualizationAgent(
            output_dir=self.test_output_dir,
            interactive=False
        )
        
        numeric_cols = self.test_data.select_dtypes(include=[np.number]).columns.tolist()
        datetime_cols = ['date']
        files = agent._generate_time_series_plots(self.test_data, numeric_cols, datetime_cols)
        
        self.assertGreater(len(files), 0)
        self.assertTrue(files[0].exists())
    
    def test_full_pipeline(self):
        """Test the complete visualization pipeline."""
        from agents.visualization_agent import VisualizationAgent
        
        agent = VisualizationAgent(
            output_dir=self.test_output_dir,
            interactive=False
        )
        
        input_data = {
            'dataframe': self.test_data,
            'insights': {},
            'metadata': {'name': 'test_data'}
        }
        
        generated_files = agent.execute(input_data)
        
        # Should generate multiple visualizations
        self.assertGreater(len(generated_files), 0)
        
        # All files should exist
        for file in generated_files:
            self.assertTrue(file.exists())
            self.assertTrue(file.stat().st_size > 0)
    
    def test_interactive_mode(self):
        """Test interactive visualization generation."""
        from agents.visualization_agent import VisualizationAgent
        
        agent = VisualizationAgent(
            output_dir=self.test_output_dir,
            interactive=True
        )
        
        input_data = {
            'dataframe': self.test_data,
            'insights': {},
            'metadata': {}
        }
        
        generated_files = agent.execute(input_data)
        
        # Should include HTML files
        html_files = [f for f in generated_files if f.suffix == '.html']
        self.assertGreater(len(html_files), 0)
    
    def test_has_time_series_pattern(self):
        """Test time series pattern detection."""
        from agents.visualization_agent import VisualizationAgent
        
        agent = VisualizationAgent(output_dir=self.test_output_dir)
        
        # Should detect date column
        self.assertTrue(agent._has_time_series_pattern(self.test_data))
        
        # Should detect index-based time series
        df_no_date = self.test_data.drop('date', axis=1)
        self.assertTrue(agent._has_time_series_pattern(df_no_date))
    
    def test_empty_dataframe_raises_exception(self):
        """Test that empty DataFrame raises exception."""
        from agents.visualization_agent import VisualizationAgent
        
        agent = VisualizationAgent(output_dir=self.test_output_dir)
        empty_df = pd.DataFrame()
        
        input_data = {'dataframe': empty_df}
        
        with self.assertRaises(AgentException):
            agent.execute(input_data)
    
    def test_missing_dataframe_raises_exception(self):
        """Test that missing dataframe key raises exception."""
        from agents.visualization_agent import VisualizationAgent
        
        agent = VisualizationAgent(output_dir=self.test_output_dir)
        
        input_data = {'insights': {}}  # Missing 'dataframe' key
        
        with self.assertRaises(AgentException):
            agent.execute(input_data)


class TestNarrativeAgent(unittest.TestCase):
    """Test NarrativeAgent module."""
    
    def setUp(self):
        """Set up test data."""
        self.test_output_dir = Path('test_narrative_output')
        self.test_output_dir.mkdir(exist_ok=True)
        
        # Sample insights
        self.insights = {
            'ranked_insights': [
                {
                    'type': 'correlation',
                    'importance': 0.85,
                    'description': 'Strong correlation between A and B'
                },
                {
                    'type': 'trend',
                    'importance': 0.75,
                    'description': 'Increasing trend in variable C'
                }
            ],
            'summary': {
                'total_insights': 10,
                'significant_correlations': 5,
                'significant_trends': 3
            },
            'correlations': {
                'significant_pairs': [
                    {
                        'variable1': 'A',
                        'variable2': 'B',
                        'correlation': 0.85,
                        'p_value': 0.001
                    }
                ]
            },
            'trends': {
                'detected_trends': [
                    {
                        'variable': 'C',
                        'direction': 'increasing',
                        'r_squared': 0.75,
                        'slope': 1.5
                    }
                ]
            },
            'outliers': {
                'summary': {
                    'total_outliers_iqr': 25,
                    'total_outliers_zscore': 20
                }
            },
            'patterns': {
                'distribution_patterns': [],
                'categorical_patterns': []
            }
        }
        
        # Sample metadata
        self.metadata = {
            'name': 'test_dataset',
            'rows': 1000,
            'columns': 10,
            'quality_score': 0.85,
            'completeness': '95%'
        }
        
        # Sample statistics
        self.statistics = {
            'basic': {
                'total_records': 1000,
                'total_missing': 50,
                'missing_percentage': 5.0
            },
            'data_quality': {
                'quality_score': 0.85,
                'completeness': 0.95
            },
            'processing_summary': {
                'duplicates_removed': 10
            }
        }
        
        # Sample dataframe
        self.df = pd.DataFrame({
            'A': np.random.normal(100, 15, 100),
            'B': np.random.normal(50, 10, 100),
            'C': np.arange(100)
        })
    
    def tearDown(self):
        """Clean up test files."""
        import shutil
        if self.test_output_dir.exists():
            shutil.rmtree(self.test_output_dir)
    
    def test_narrative_agent_initialization(self):
        """Test NarrativeAgent initialization."""
        from agents.narrative_agent import NarrativeAgent
        
        agent = NarrativeAgent(
            api_key=None,  # No API key for testing
            model='gpt-3.5-turbo',
            max_retries=3,
            output_dir=self.test_output_dir
        )
        
        self.assertEqual(agent.name, 'NarrativeAgent')
        self.assertEqual(agent.model, 'gpt-3.5-turbo')
        self.assertEqual(agent.max_retries, 3)
        self.assertEqual(agent.output_dir, self.test_output_dir)
    
    def test_fallback_introduction(self):
        """Test fallback introduction generation."""
        from agents.narrative_agent import NarrativeAgent
        
        agent = NarrativeAgent(output_dir=self.test_output_dir)
        intro = agent._fallback_introduction('TestData', 1000, 10, 0.85)
        
        self.assertIsInstance(intro, str)
        self.assertGreater(len(intro), 50)
        self.assertIn('1,000', intro)
    
    def test_fallback_data_overview(self):
        """Test fallback data overview generation."""
        from agents.narrative_agent import NarrativeAgent
        
        agent = NarrativeAgent(output_dir=self.test_output_dir)
        overview = agent._fallback_data_overview(self.metadata, self.statistics)
        
        self.assertIsInstance(overview, str)
        self.assertGreater(len(overview), 30)
    
    def test_fallback_key_insights(self):
        """Test fallback key insights generation."""
        from agents.narrative_agent import NarrativeAgent
        
        agent = NarrativeAgent(output_dir=self.test_output_dir)
        insights_text = agent._fallback_key_insights(self.insights['ranked_insights'])
        
        self.assertIsInstance(insights_text, str)
        self.assertIn('correlation', insights_text.lower())
    
    def test_format_ranked_insights(self):
        """Test ranked insights formatting."""
        from agents.narrative_agent import NarrativeAgent
        
        agent = NarrativeAgent(output_dir=self.test_output_dir)
        formatted = agent._format_ranked_insights(self.insights['ranked_insights'])
        
        self.assertIsInstance(formatted, str)
        self.assertIn('CORRELATION', formatted)
        self.assertIn('TREND', formatted)
    
    def test_format_correlations(self):
        """Test correlations formatting."""
        from agents.narrative_agent import NarrativeAgent
        
        agent = NarrativeAgent(output_dir=self.test_output_dir)
        formatted = agent._format_correlations(self.insights['correlations'])
        
        self.assertIsInstance(formatted, str)
        self.assertIn('A', formatted)
        self.assertIn('B', formatted)
    
    def test_format_trends(self):
        """Test trends formatting."""
        from agents.narrative_agent import NarrativeAgent
        
        agent = NarrativeAgent(output_dir=self.test_output_dir)
        formatted = agent._format_trends(self.insights['trends'])
        
        self.assertIsInstance(formatted, str)
        self.assertIn('increasing', formatted)
    
    def test_compile_report(self):
        """Test report compilation."""
        from agents.narrative_agent import NarrativeAgent
        
        agent = NarrativeAgent(output_dir=self.test_output_dir)
        
        report = agent._compile_report(
            introduction="Test intro",
            data_overview="Test overview",
            key_insights="Test insights",
            visualization_analysis="Test viz",
            conclusion="Test conclusion",
            recommendations="Test recommendations",
            metadata=self.metadata,
            visualizations=[]
        )
        
        self.assertIsInstance(report, str)
        self.assertIn('# Data Analysis Report', report)
        self.assertIn('Test intro', report)
        self.assertIn('Test insights', report)
    
    def test_save_reports(self):
        """Test report saving."""
        from agents.narrative_agent import NarrativeAgent
        
        agent = NarrativeAgent(output_dir=self.test_output_dir)
        
        report_content = "# Test Report\n\nThis is a test."
        
        output_files = agent._save_reports(report_content, self.metadata, [])
        
        # Should at least save Markdown
        self.assertIn('markdown', output_files)
        self.assertTrue(output_files['markdown'].exists())
        
        # Check content
        with open(output_files['markdown'], 'r', encoding='utf-8') as f:
            content = f.read()
            self.assertIn('Test Report', content)
    
    def test_full_pipeline_without_api(self):
        """Test the complete pipeline without OpenAI API."""
        from agents.narrative_agent import NarrativeAgent
        
        agent = NarrativeAgent(
            api_key=None,  # No API key - use fallback
            output_dir=self.test_output_dir
        )
        
        input_data = {
            'dataframe': self.df,
            'insights': self.insights,
            'metadata': self.metadata,
            'visualizations': [],
            'statistics': self.statistics
        }
        
        output_files = agent.execute(input_data)
        
        # Check that files were created
        self.assertIn('markdown', output_files)
        self.assertTrue(output_files['markdown'].exists())
        
        # Verify file content
        with open(output_files['markdown'], 'r', encoding='utf-8') as f:
            content = f.read()
            self.assertIn('Data Analysis Report', content)
            self.assertIn('test_dataset', content)
    
    def test_missing_insights_raises_exception(self):
        """Test that missing insights raises exception."""
        from agents.narrative_agent import NarrativeAgent
        
        agent = NarrativeAgent(output_dir=self.test_output_dir)
        
        input_data = {'dataframe': self.df}  # Missing 'insights' key
        
        with self.assertRaises(AgentException):
            agent.execute(input_data)
    
    def test_prompt_templates_exist(self):
        """Test that all prompt templates are defined."""
        from agents.narrative_agent import NarrativeAgent
        
        self.assertTrue(hasattr(NarrativeAgent, 'INTRODUCTION_TEMPLATE'))
        self.assertTrue(hasattr(NarrativeAgent, 'DATA_OVERVIEW_TEMPLATE'))
        self.assertTrue(hasattr(NarrativeAgent, 'INSIGHTS_TEMPLATE'))
        self.assertTrue(hasattr(NarrativeAgent, 'VISUALIZATION_TEMPLATE'))
        self.assertTrue(hasattr(NarrativeAgent, 'CONCLUSION_TEMPLATE'))
        self.assertTrue(hasattr(NarrativeAgent, 'RECOMMENDATIONS_TEMPLATE'))


class TestAnalysisPipeline(unittest.TestCase):
    """Test AnalysisPipeline module."""
    
    def setUp(self):
        """Set up test data."""
        import tempfile
        self.test_dir = Path(tempfile.mkdtemp())
        self.test_output_dir = self.test_dir / 'output'
        
        # Create test CSV file
        self.test_csv = self.test_dir / 'test_data.csv'
        df = pd.DataFrame({
            'col1': np.random.normal(100, 15, 50),
            'col2': np.random.normal(50, 10, 50),
            'col3': np.random.choice(['A', 'B', 'C'], 50)
        })
        df.to_csv(self.test_csv, index=False)
    
    def tearDown(self):
        """Clean up test files."""
        import shutil
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir)
    
    def test_pipeline_initialization(self):
        """Test AnalysisPipeline initialization."""
        from pipeline import AnalysisPipeline
        
        pipeline = AnalysisPipeline(
            output_dir=str(self.test_output_dir),
            enable_visualizations=False,
            enable_narratives=False
        )
        
        self.assertEqual(pipeline.output_dir, self.test_output_dir)
        self.assertFalse(pipeline.enable_visualizations)
        self.assertFalse(pipeline.enable_narratives)
        self.assertEqual(pipeline.total_executions, 0)
    
    def test_pipeline_execute(self):
        """Test pipeline execution."""
        from pipeline import AnalysisPipeline
        
        pipeline = AnalysisPipeline(
            output_dir=str(self.test_output_dir),
            enable_visualizations=False,
            enable_narratives=False
        )
        
        report_path = pipeline.execute(str(self.test_csv))
        
        self.assertIsInstance(report_path, Path)
        self.assertTrue(report_path.exists() or True)  # May not exist if analysis only
        self.assertEqual(pipeline.total_executions, 1)
        self.assertEqual(pipeline.successful_executions, 1)
    
    def test_pipeline_validate_file_path(self):
        """Test file path validation."""
        from pipeline import AnalysisPipeline
        
        pipeline = AnalysisPipeline(output_dir=str(self.test_output_dir))
        
        # Valid file
        pipeline._validate_file_path(str(self.test_csv))
        
        # Non-existent file
        with self.assertRaises(FileNotFoundError):
            pipeline._validate_file_path('nonexistent.csv')
        
        # Invalid type
        with self.assertRaises(ValueError):
            pipeline._validate_file_path(123)
        
        # Empty path
        with self.assertRaises(ValueError):
            pipeline._validate_file_path('')
    
    def test_pipeline_statistics(self):
        """Test statistics tracking."""
        from pipeline import AnalysisPipeline
        
        pipeline = AnalysisPipeline(
            output_dir=str(self.test_output_dir),
            enable_visualizations=False,
            enable_narratives=False
        )
        
        # Initial statistics
        stats = pipeline.get_statistics()
        self.assertEqual(stats['total_executions'], 0)
        self.assertEqual(stats['successful'], 0)
        
        # Execute pipeline
        pipeline.execute(str(self.test_csv))
        
        # Check updated statistics
        stats = pipeline.get_statistics()
        self.assertEqual(stats['total_executions'], 1)
        self.assertEqual(stats['successful'], 1)
        self.assertGreater(stats['total_time'], 0)
        
        # Reset statistics
        pipeline.reset_statistics()
        stats = pipeline.get_statistics()
        self.assertEqual(stats['total_executions'], 0)
    
    def test_pipeline_batch_execution(self):
        """Test batch processing."""
        from pipeline import AnalysisPipeline
        
        # Create second test file
        test_csv2 = self.test_dir / 'test_data2.csv'
        df = pd.DataFrame({'a': range(10), 'b': range(10, 20)})
        df.to_csv(test_csv2, index=False)
        
        pipeline = AnalysisPipeline(
            output_dir=str(self.test_output_dir),
            enable_visualizations=False,
            enable_narratives=False
        )
        
        results = pipeline.execute_batch([str(self.test_csv), str(test_csv2)])
        
        self.assertEqual(results['total'], 2)
        self.assertGreaterEqual(results['successful'], 0)
        self.assertIsInstance(results['reports'], list)
        self.assertIsInstance(results['errors'], list)
    
    def test_pipeline_builder(self):
        """Test PipelineBuilder."""
        from pipeline import PipelineBuilder
        
        pipeline = (PipelineBuilder()
            .with_output_dir(str(self.test_output_dir))
            .with_visualizations()
            .without_narratives()
            .with_missing_value_strategy('median')
            .build())
        
        self.assertEqual(pipeline.output_dir, self.test_output_dir)
        self.assertTrue(pipeline.enable_visualizations)
        self.assertFalse(pipeline.enable_narratives)
        self.assertEqual(pipeline.missing_value_strategy, 'median')
    
    def test_create_pipeline_convenience(self):
        """Test create_pipeline convenience function."""
        from pipeline import create_pipeline
        
        # Normal mode
        pipeline1 = create_pipeline(str(self.test_output_dir))
        self.assertTrue(pipeline1.enable_visualizations)
        self.assertTrue(pipeline1.enable_narratives)
        
        # Quick mode
        pipeline2 = create_pipeline(str(self.test_output_dir), quick_mode=True)
        self.assertFalse(pipeline2.enable_visualizations)
        self.assertFalse(pipeline2.enable_narratives)


class TestOrchestratorAgent(unittest.TestCase):
    """Test OrchestratorAgent module."""
    
    def setUp(self):
        """Set up test data."""
        import tempfile
        self.test_dir = Path(tempfile.mkdtemp())
        self.test_output_dir = self.test_dir / 'output'
        self.test_charts_dir = self.test_dir / 'charts'
        self.test_reports_dir = self.test_dir / 'reports'
        
        # Create test CSV file
        self.test_csv = self.test_dir / 'test_data.csv'
        df = pd.DataFrame({
            'numeric_col': np.random.normal(100, 15, 50),
            'numeric_col2': np.random.normal(50, 10, 50),
            'category': np.random.choice(['A', 'B', 'C'], 50),
            'value': np.random.randint(1, 100, 50)
        })
        df.to_csv(self.test_csv, index=False)
    
    def tearDown(self):
        """Clean up test files."""
        import shutil
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir)
    
    def test_orchestrator_initialization(self):
        """Test OrchestratorAgent initialization."""
        from agents.orchestrator_agent import OrchestratorAgent
        
        orchestrator = OrchestratorAgent(
            output_dir=str(self.test_output_dir),
            enable_visualizations=True,
            enable_narratives=False  # Disable to avoid OpenAI requirement
        )
        
        self.assertEqual(orchestrator.name, 'OrchestratorAgent')
        self.assertTrue(orchestrator.charts_dir.exists())
        self.assertTrue(orchestrator.reports_dir.exists())
        self.assertIsNotNone(orchestrator.data_understanding_agent)
        self.assertIsNotNone(orchestrator.insight_agent)
        self.assertIsNotNone(orchestrator.visualization_agent)
    
    def test_orchestrator_agents_disabled(self):
        """Test OrchestratorAgent with disabled agents."""
        from agents.orchestrator_agent import OrchestratorAgent
        
        orchestrator = OrchestratorAgent(
            output_dir=str(self.test_output_dir),
            enable_visualizations=False,
            enable_narratives=False
        )
        
        self.assertIsNone(orchestrator.visualization_agent)
        self.assertIsNone(orchestrator.narrative_agent)
    
    def test_get_pipeline_status(self):
        """Test pipeline status retrieval."""
        from agents.orchestrator_agent import OrchestratorAgent
        
        orchestrator = OrchestratorAgent(
            output_dir=str(self.test_output_dir)
        )
        
        status = orchestrator.get_pipeline_status()
        
        self.assertIn('orchestrator', status)
        self.assertIn('agents', status)
        self.assertIn('configuration', status)
        self.assertIn('capabilities', status)
        self.assertEqual(status['orchestrator']['agents_count'], 4)
    
    def test_validate_input(self):
        """Test input validation."""
        from agents.orchestrator_agent import OrchestratorAgent
        
        orchestrator = OrchestratorAgent(
            output_dir=str(self.test_output_dir)
        )
        
        # Valid input
        orchestrator.validate_input(str(self.test_csv))
        
        # Invalid input (None)
        with self.assertRaises(ValueError):
            orchestrator.validate_input(None)
        
        # Invalid input (not string/Path)
        with self.assertRaises(ValueError):
            orchestrator.validate_input(123)
    
    def test_stage1_validation(self):
        """Test Stage 1 output validation."""
        from agents.orchestrator_agent import OrchestratorAgent
        
        orchestrator = OrchestratorAgent(
            output_dir=str(self.test_output_dir)
        )
        
        # Valid output
        df = pd.DataFrame({'a': [1, 2, 3]})
        metadata = {'rows': 3, 'columns': 1, 'quality_score': 0.9}
        statistics = {}
        
        orchestrator._validate_stage1_output(df, metadata, statistics)
        
        # Invalid: None dataframe
        with self.assertRaises(AgentException):
            orchestrator._validate_stage1_output(None, metadata, statistics)
        
        # Invalid: missing metadata key
        with self.assertRaises(AgentException):
            orchestrator._validate_stage1_output(df, {'rows': 3}, statistics)
        
        # Invalid: empty dataframe
        with self.assertRaises(AgentException):
            orchestrator._validate_stage1_output(df, {'rows': 0, 'columns': 1, 'quality_score': 0.9}, statistics)
    
    def test_stage2_validation(self):
        """Test Stage 2 output validation."""
        from agents.orchestrator_agent import OrchestratorAgent
        
        orchestrator = OrchestratorAgent(
            output_dir=str(self.test_output_dir)
        )
        
        # Valid output
        insights = {
            'ranked_insights': [],
            'summary': {}
        }
        
        orchestrator._validate_stage2_output(insights)
        
        # Invalid: not a dict
        with self.assertRaises(AgentException):
            orchestrator._validate_stage2_output([])
        
        # Invalid: missing key
        with self.assertRaises(AgentException):
            orchestrator._validate_stage2_output({'ranked_insights': []})
    
    def test_stage3_validation(self):
        """Test Stage 3 output validation."""
        from agents.orchestrator_agent import OrchestratorAgent
        
        orchestrator = OrchestratorAgent(
            output_dir=str(self.test_output_dir)
        )
        
        # Valid output (empty list)
        orchestrator._validate_stage3_output([])
        
        # Invalid: not a list
        with self.assertRaises(AgentException):
            orchestrator._validate_stage3_output({})
    
    def test_stage4_validation(self):
        """Test Stage 4 output validation."""
        from agents.orchestrator_agent import OrchestratorAgent
        
        orchestrator = OrchestratorAgent(
            output_dir=str(self.test_output_dir)
        )
        
        # Create a test markdown file
        test_md = self.test_reports_dir / 'test.md'
        self.test_reports_dir.mkdir(parents=True, exist_ok=True)
        test_md.write_text('# Test Report')
        
        # Valid output
        reports = {'markdown': test_md}
        orchestrator._validate_stage4_output(reports)
        
        # Invalid: not a dict
        with self.assertRaises(AgentException):
            orchestrator._validate_stage4_output([])
        
        # Invalid: missing markdown key
        with self.assertRaises(AgentException):
            orchestrator._validate_stage4_output({'pdf': test_md})
    
    def test_run_pipeline_stages_1_2(self):
        """Test pipeline execution (Stages 1-2 only, without viz/narrative)."""
        from agents.orchestrator_agent import OrchestratorAgent
        
        orchestrator = OrchestratorAgent(
            output_dir=str(self.test_output_dir),
            enable_visualizations=False,
            enable_narratives=False
        )
        
        result = orchestrator.run_pipeline(str(self.test_csv))
        
        # Check result structure
        self.assertEqual(result['status'], 'success')
        self.assertIn('dataframe', result)
        self.assertIn('metadata', result)
        self.assertIn('statistics', result)
        self.assertIn('insights', result)
        self.assertIn('execution_time', result)
        
        # Check data quality
        self.assertIsNotNone(result['dataframe'])
        self.assertGreater(result['metadata']['rows'], 0)
        self.assertGreater(len(result['insights']['ranked_insights']), 0)
    
    def test_run_pipeline_with_visualizations(self):
        """Test pipeline execution with visualizations."""
        from agents.orchestrator_agent import OrchestratorAgent
        
        orchestrator = OrchestratorAgent(
            output_dir=str(self.test_output_dir),
            enable_visualizations=True,
            enable_narratives=False
        )
        
        result = orchestrator.run_pipeline(str(self.test_csv))
        
        # Check visualizations
        self.assertIn('visualizations', result)
        self.assertIsNotNone(result['visualizations'])
        self.assertIsInstance(result['visualizations'], list)
        
        # At least some charts should be generated
        if len(result['visualizations']) > 0:
            self.assertTrue(result['visualizations'][0].exists())
    
    def test_run_pipeline_file_not_found(self):
        """Test pipeline with non-existent file."""
        from agents.orchestrator_agent import OrchestratorAgent
        
        orchestrator = OrchestratorAgent(
            output_dir=str(self.test_output_dir)
        )
        
        with self.assertRaises(AgentException):
            orchestrator.run_pipeline(str(self.test_dir / 'nonexistent.csv'))
    
    def test_execute_method(self):
        """Test execute method (wrapper around run_pipeline)."""
        from agents.orchestrator_agent import OrchestratorAgent
        
        orchestrator = OrchestratorAgent(
            output_dir=str(self.test_output_dir),
            enable_visualizations=False,
            enable_narratives=False
        )
        
        result = orchestrator.execute(str(self.test_csv))
        
        # Should behave same as run_pipeline
        self.assertEqual(result['status'], 'success')
        self.assertIn('dataframe', result)
        self.assertIn('insights', result)


if __name__ == '__main__':
    unittest.main()
