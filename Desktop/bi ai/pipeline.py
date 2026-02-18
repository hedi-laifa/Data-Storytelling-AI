"""
Analysis Pipeline - Simplified interface for autonomous data storytelling.

This module provides a clean, simple API for executing the complete
data analysis pipeline from raw data to final reports.

Usage:
    pipeline = AnalysisPipeline()
    report_path = pipeline.execute('data/sales.csv')
"""

from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime
import time

from agents.orchestrator_agent import OrchestratorAgent
from agents import AgentException
from logger import LoggerMixin


class AnalysisPipeline(LoggerMixin):
    """
    Simplified pipeline for autonomous data analysis and reporting.
    
    This class provides a clean interface for running the complete
    4-agent pipeline: DataUnderstanding → Insight → Visualization → Narrative
    
    Features:
    - Simple API: Just call execute(file_path)
    - Automatic validation
    - Execution time tracking
    - Comprehensive error handling
    - Reusable and testable
    
    Example:
        >>> pipeline = AnalysisPipeline(output_dir='reports')
        >>> report_path = pipeline.execute('data/sales.csv')
        >>> print(f"Report generated: {report_path}")
    """
    
    def __init__(
        self,
        output_dir: Optional[str] = None,
        enable_visualizations: bool = True,
        enable_narratives: bool = True,
        openai_api_key: Optional[str] = None,
        missing_value_strategy: str = 'auto'
    ):
        """
        Initialize the analysis pipeline.
        
        Args:
            output_dir: Base directory for outputs (default: current directory)
            enable_visualizations: Whether to generate charts (default: True)
            enable_narratives: Whether to generate narrative reports (default: True)
            openai_api_key: OpenAI API key for narrative generation (default: from .env)
            missing_value_strategy: Strategy for handling missing values (default: 'auto')
        """
        self.output_dir = Path(output_dir) if output_dir else Path.cwd()
        self.enable_visualizations = enable_visualizations
        self.enable_narratives = enable_narratives
        self.openai_api_key = openai_api_key
        self.missing_value_strategy = missing_value_strategy
        
        # Statistics
        self.total_executions = 0
        self.successful_executions = 0
        self.failed_executions = 0
        self.total_execution_time = 0.0
        
        # Initialize orchestrator
        self.logger.info("Initializing AnalysisPipeline")
        self._orchestrator = OrchestratorAgent(
            output_dir=str(self.output_dir),
            enable_visualizations=enable_visualizations,
            enable_narratives=enable_narratives,
            openai_api_key=openai_api_key,
            missing_value_strategy=missing_value_strategy
        )
        
        self.logger.info(f"Pipeline ready - Output: {self.output_dir}")
    
    def execute(self, file_path: str) -> Path:
        """
        Execute the complete analysis pipeline on a dataset.
        
        This method runs the full pipeline:
        1. Load and validate data (DataUnderstandingAgent)
        2. Extract insights (InsightAgent)
        3. Generate visualizations (VisualizationAgent) - optional
        4. Create narrative report (NarrativeAgent) - optional
        
        Args:
            file_path: Path to the dataset file (CSV or Excel)
        
        Returns:
            Path to the generated Markdown report
        
        Raises:
            ValueError: If file_path is invalid
            FileNotFoundError: If file does not exist
            AgentException: If pipeline execution fails
        
        Example:
            >>> pipeline = AnalysisPipeline()
            >>> report = pipeline.execute('data/sales.csv')
            >>> print(f"Report: {report}")
        """
        # Validate input
        self._validate_file_path(file_path)
        
        # Track execution
        self.total_executions += 1
        start_time = time.time()
        
        try:
            self.logger.info("=" * 70)
            self.logger.info(f"Executing pipeline for: {file_path}")
            self.logger.info("=" * 70)
            
            # Run orchestrator
            result = self._orchestrator.run_pipeline(file_path)
            
            # Extract report path
            report_path = self._extract_report_path(result)
            
            # Update statistics
            execution_time = time.time() - start_time
            self.successful_executions += 1
            self.total_execution_time += execution_time
            
            self.logger.info("=" * 70)
            self.logger.info(f"✅ Pipeline completed successfully")
            self.logger.info(f"Execution time: {execution_time:.2f} seconds")
            self.logger.info(f"Report: {report_path}")
            self.logger.info("=" * 70)
            
            return report_path
            
        except Exception as e:
            # Update failure statistics
            self.failed_executions += 1
            execution_time = time.time() - start_time
            self.total_execution_time += execution_time
            
            self.logger.error("=" * 70)
            self.logger.error(f"❌ Pipeline failed after {execution_time:.2f}s")
            self.logger.error(f"Error: {str(e)}")
            self.logger.error("=" * 70)
            
            # Re-raise the exception
            raise
    
    def execute_batch(self, file_paths: list) -> Dict[str, Any]:
        """
        Execute the pipeline on multiple datasets.
        
        Args:
            file_paths: List of dataset file paths
        
        Returns:
            Dictionary with batch execution results:
            {
                'total': int,
                'successful': int,
                'failed': int,
                'reports': List[Path],
                'errors': List[Dict],
                'total_time': float
            }
        
        Example:
            >>> pipeline = AnalysisPipeline()
            >>> files = ['data/sales.csv', 'data/revenue.csv']
            >>> results = pipeline.execute_batch(files)
            >>> print(f"Processed {results['successful']}/{results['total']} files")
        """
        self.logger.info(f"Starting batch execution for {len(file_paths)} files")
        
        batch_start = time.time()
        reports = []
        errors = []
        
        for i, file_path in enumerate(file_paths, 1):
            self.logger.info(f"\nProcessing file {i}/{len(file_paths)}: {file_path}")
            
            try:
                report_path = self.execute(file_path)
                reports.append(report_path)
                self.logger.info(f"✓ Successfully processed: {file_path}")
                
            except Exception as e:
                error_info = {
                    'file': file_path,
                    'error': str(e),
                    'type': type(e).__name__
                }
                errors.append(error_info)
                self.logger.error(f"✗ Failed to process: {file_path} - {str(e)}")
        
        batch_time = time.time() - batch_start
        
        # Compile results
        results = {
            'total': len(file_paths),
            'successful': len(reports),
            'failed': len(errors),
            'reports': reports,
            'errors': errors,
            'total_time': batch_time,
            'average_time': batch_time / len(file_paths) if file_paths else 0
        }
        
        # Log summary
        self.logger.info("\n" + "=" * 70)
        self.logger.info("BATCH EXECUTION SUMMARY")
        self.logger.info("=" * 70)
        self.logger.info(f"Total files: {results['total']}")
        self.logger.info(f"Successful: {results['successful']}")
        self.logger.info(f"Failed: {results['failed']}")
        self.logger.info(f"Total time: {batch_time:.2f}s")
        self.logger.info(f"Average time: {results['average_time']:.2f}s/file")
        self.logger.info("=" * 70)
        
        return results
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get pipeline execution statistics.
        
        Returns:
            Dictionary with execution statistics:
            {
                'total_executions': int,
                'successful': int,
                'failed': int,
                'success_rate': float,
                'total_time': float,
                'average_time': float
            }
        
        Example:
            >>> stats = pipeline.get_statistics()
            >>> print(f"Success rate: {stats['success_rate']:.1%}")
        """
        success_rate = (
            self.successful_executions / self.total_executions 
            if self.total_executions > 0 
            else 0.0
        )
        
        average_time = (
            self.total_execution_time / self.total_executions
            if self.total_executions > 0
            else 0.0
        )
        
        return {
            'total_executions': self.total_executions,
            'successful': self.successful_executions,
            'failed': self.failed_executions,
            'success_rate': success_rate,
            'total_time': self.total_execution_time,
            'average_time': average_time
        }
    
    def reset_statistics(self) -> None:
        """Reset execution statistics to zero."""
        self.total_executions = 0
        self.successful_executions = 0
        self.failed_executions = 0
        self.total_execution_time = 0.0
        self.logger.info("Pipeline statistics reset")
    
    def _validate_file_path(self, file_path: str) -> None:
        """
        Validate the input file path.
        
        Args:
            file_path: Path to validate
        
        Raises:
            ValueError: If file_path is invalid
            FileNotFoundError: If file does not exist
        """
        if not file_path:
            raise ValueError("file_path cannot be empty")
        
        if not isinstance(file_path, (str, Path)):
            raise ValueError(f"file_path must be string or Path, got {type(file_path)}")
        
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        if not path.is_file():
            raise ValueError(f"Path is not a file: {file_path}")
        
        # Check file extension
        valid_extensions = {'.csv', '.xlsx', '.xls', '.json', '.parquet'}
        if path.suffix.lower() not in valid_extensions:
            raise ValueError(
                f"Unsupported file format: {path.suffix}. "
                f"Supported formats: {', '.join(valid_extensions)}"
            )
    
    def _extract_report_path(self, result: Dict[str, Any]) -> Path:
        """
        Extract report path from orchestrator result.
        
        Args:
            result: Orchestrator execution result
        
        Returns:
            Path to the Markdown report
        
        Raises:
            AgentException: If report path cannot be extracted
        """
        # Check for reports in result
        if 'reports' in result and result['reports']:
            if 'markdown' in result['reports']:
                return result['reports']['markdown']
        
        # If no narrative was generated, check for visualizations
        if 'visualizations' in result and result['visualizations']:
            viz_dir = result['visualizations'][0].parent
            return viz_dir / 'analysis_summary.txt'
        
        # If no reports or visualizations, return a default path
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        default_path = self.output_dir / f'analysis_{timestamp}.txt'
        default_path.write_text(
            f"Analysis completed at {datetime.now()}\n"
            f"Dataset: {result.get('dataset_path', 'Unknown')}\n"
            f"Insights: {len(result.get('insights', {}).get('ranked_insights', []))}\n"
        )
        return default_path
    
    def __repr__(self) -> str:
        """String representation of the pipeline."""
        return (
            f"AnalysisPipeline("
            f"output_dir='{self.output_dir}', "
            f"visualizations={self.enable_visualizations}, "
            f"narratives={self.enable_narratives})"
        )


class PipelineBuilder:
    """
    Fluent builder for configuring and creating AnalysisPipeline instances.
    
    This class provides a fluent interface for building pipelines with
    custom configuration.
    
    Example:
        >>> pipeline = (PipelineBuilder()
        ...     .with_output_dir('reports')
        ...     .with_visualizations()
        ...     .without_narratives()
        ...     .build())
    """
    
    def __init__(self):
        """Initialize the pipeline builder with default configuration."""
        self._output_dir = None
        self._enable_viz = True
        self._enable_narrative = True
        self._api_key = None
        self._missing_strategy = 'auto'
    
    def with_output_dir(self, output_dir: str) -> 'PipelineBuilder':
        """Set the output directory."""
        self._output_dir = output_dir
        return self
    
    def with_visualizations(self) -> 'PipelineBuilder':
        """Enable visualization generation."""
        self._enable_viz = True
        return self
    
    def without_visualizations(self) -> 'PipelineBuilder':
        """Disable visualization generation."""
        self._enable_viz = False
        return self
    
    def with_narratives(self) -> 'PipelineBuilder':
        """Enable narrative generation."""
        self._enable_narrative = True
        return self
    
    def without_narratives(self) -> 'PipelineBuilder':
        """Disable narrative generation."""
        self._enable_narrative = False
        return self
    
    def with_openai_key(self, api_key: str) -> 'PipelineBuilder':
        """Set OpenAI API key."""
        self._api_key = api_key
        return self
    
    def with_missing_value_strategy(self, strategy: str) -> 'PipelineBuilder':
        """Set missing value handling strategy."""
        self._missing_strategy = strategy
        return self
    
    def build(self) -> AnalysisPipeline:
        """
        Build and return the configured pipeline.
        
        Returns:
            Configured AnalysisPipeline instance
        """
        return AnalysisPipeline(
            output_dir=self._output_dir,
            enable_visualizations=self._enable_viz,
            enable_narratives=self._enable_narrative,
            openai_api_key=self._api_key,
            missing_value_strategy=self._missing_strategy
        )


# Convenience function for quick pipeline creation
def create_pipeline(
    output_dir: Optional[str] = None,
    quick_mode: bool = False
) -> AnalysisPipeline:
    """
    Create a pipeline with sensible defaults.
    
    Args:
        output_dir: Output directory (default: current directory)
        quick_mode: If True, disable visualizations and narratives for speed
    
    Returns:
        Configured AnalysisPipeline instance
    
    Example:
        >>> # Full pipeline
        >>> pipeline = create_pipeline('reports')
        
        >>> # Quick analysis (no viz/narrative)
        >>> pipeline = create_pipeline('reports', quick_mode=True)
    """
    if quick_mode:
        return AnalysisPipeline(
            output_dir=output_dir,
            enable_visualizations=False,
            enable_narratives=False
        )
    else:
        return AnalysisPipeline(output_dir=output_dir)
