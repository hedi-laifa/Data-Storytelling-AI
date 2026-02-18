"""
Orchestrator Agent - Coordinates the complete 4-agent data storytelling pipeline.

This is the main controller that manages the workflow between all agents
and ensures proper execution of the autonomous data analysis and reporting system.

Pipeline Flow:
1. DataUnderstandingAgent: Load, validate, and clean data
2. InsightAgent: Extract statistical insights and patterns
3. VisualizationAgent: Generate charts and visualizations
4. NarrativeAgent: Create AI-powered narrative reports
"""

from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
import traceback

from agents import BaseAgent, AgentException


class OrchestratorAgent(BaseAgent[str, Dict[str, Any]]):
    """
    Orchestrator agent that coordinates all agents in the pipeline.
    
    This agent manages the complete workflow from raw data to final reports,
    handling data flow between agents, validating intermediate results,
    and ensuring graceful failure handling.
    
    Attributes:
        data_understanding_agent: Agent for data loading and preprocessing
        insight_agent: Agent for statistical analysis
        visualization_agent: Agent for chart generation
        narrative_agent: Agent for report writing
    """
    
    def __init__(
        self,
        output_dir: Optional[str] = None,
        charts_dir: Optional[str] = None,
        reports_dir: Optional[str] = None,
        missing_value_strategy: str = 'auto',
        enable_visualizations: bool = True,
        enable_narratives: bool = True,
        openai_api_key: Optional[str] = None
    ):
        """
        Initialize the OrchestratorAgent with all sub-agents.
        
        Args:
            output_dir: Base output directory for all outputs
            charts_dir: Directory for chart outputs (overrides output_dir/charts)
            reports_dir: Directory for report outputs (overrides output_dir/reports)
            missing_value_strategy: Strategy for handling missing values
            enable_visualizations: Whether to generate visualizations
            enable_narratives: Whether to generate narrative reports
            openai_api_key: OpenAI API key for narrative generation
        """
        super().__init__(name="OrchestratorAgent")
        
        # Import here to avoid circular imports
        from agents.data_understanding import DataUnderstandingAgent
        from agents.insight_agent import InsightAgent
        from agents.visualization_agent import VisualizationAgent
        from agents.narrative_agent import NarrativeAgent
        
        # Setup directories
        if output_dir:
            output_path = Path(output_dir)
            self.charts_dir = Path(charts_dir) if charts_dir else output_path / 'charts'
            self.reports_dir = Path(reports_dir) if reports_dir else output_path / 'reports'
        else:
            self.charts_dir = Path(charts_dir) if charts_dir else Path('charts')
            self.reports_dir = Path(reports_dir) if reports_dir else Path('reports')
        
        # Create directories
        self.charts_dir.mkdir(parents=True, exist_ok=True)
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        
        # Configuration
        self.enable_visualizations = enable_visualizations
        self.enable_narratives = enable_narratives
        
        # Initialize all agents
        self.logger.info("Initializing sub-agents...")
        
        self.data_understanding_agent = DataUnderstandingAgent(
            handle_missing=missing_value_strategy
        )
        
        self.insight_agent = InsightAgent()
        
        if enable_visualizations:
            self.visualization_agent = VisualizationAgent(
                output_dir=self.charts_dir
            )
        else:
            self.visualization_agent = None
            
        if enable_narratives:
            self.narrative_agent = NarrativeAgent(
                api_key=openai_api_key,
                output_dir=self.reports_dir
            )
        else:
            self.narrative_agent = None
        
        self.logger.info("All agents initialized successfully")
        self.logger.info(f"Charts directory: {self.charts_dir}")
        self.logger.info(f"Reports directory: {self.reports_dir}")
    
    def execute(self, input_data: str) -> Dict[str, Any]:
        """
        Execute the complete data storytelling pipeline.
        
        This is a wrapper around run_pipeline() that accepts a file path string.
        
        Args:
            input_data: Path to the dataset file (CSV or Excel)
        
        Returns:
            Dictionary containing all pipeline outputs:
            {
                'status': 'success' | 'failed',
                'dataset_path': Path,
                'dataframe': pd.DataFrame,
                'metadata': Dict,
                'statistics': Dict,
                'insights': Dict,
                'visualizations': List[Path] or None,
                'reports': Dict[str, Path] or None,
                'execution_time': float,
                'errors': List[str]
            }
        
        Raises:
            AgentException: If the pipeline execution fails critically
        """
        return self.run_pipeline(input_data)
    
    def run_pipeline(self, file_path: str) -> Dict[str, Any]:
        """
        Run the complete autonomous data storytelling pipeline.
        
        This is the main entry point for executing the full workflow from
        raw data to final reports. The pipeline includes:
        
        Stage 1: Data Understanding
            - Load and validate dataset
            - Clean and preprocess data
            - Generate quality metrics
        
        Stage 2: Insight Extraction
            - Statistical analysis
            - Correlation detection
            - Trend identification
            - Outlier detection
            - Pattern discovery
        
        Stage 3: Visualization (optional)
            - Generate correlation heatmaps
            - Create distribution plots
            - Build trend charts
            - Design interactive visualizations
        
        Stage 4: Narrative Generation (optional)
            - AI-powered report writing
            - Structured report sections
            - Markdown and PDF export
        
        Args:
            file_path: Path to the dataset file (CSV or Excel)
        
        Returns:
            Complete pipeline results including all outputs
        
        Raises:
            AgentException: If pipeline execution fails
        """
        start_time = datetime.now()
        errors = []
        
        try:
            # Validate input
            self.validate_input(file_path)
            file_path_obj = Path(file_path)
            
            if not file_path_obj.exists():
                raise AgentException(
                    self.name,
                    f"File not found: {file_path}"
                )
            
            self.logger.info("=" * 70)
            self.logger.info("🚀 AUTONOMOUS DATA STORYTELLING PIPELINE")
            self.logger.info("=" * 70)
            self.logger.info(f"Dataset: {file_path_obj.name}")
            self.logger.info(f"Started: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
            self.logger.info("")
            
            # ================================================================
            # STAGE 1: DATA UNDERSTANDING
            # ================================================================
            self.logger.info("┌─────────────────────────────────────────────────────────────┐")
            self.logger.info("│ [STAGE 1/4] DATA UNDERSTANDING                              │")
            self.logger.info("└─────────────────────────────────────────────────────────────┘")
            
            try:
                # Execute DataUnderstandingAgent (returns tuple)
                df_clean, metadata_obj, statistics = self.data_understanding_agent.execute(file_path_obj)
                
                # Convert metadata object to dictionary if needed
                if hasattr(metadata_obj, '__dict__'):
                    metadata = {
                        'name': metadata_obj.name,
                        'rows': metadata_obj.shape[0],
                        'columns': metadata_obj.shape[1],
                        'quality_score': getattr(metadata_obj, 'quality_score', 0.0),
                        'column_names': metadata_obj.columns,
                        'dtypes': metadata_obj.dtypes,
                        'missing_values': metadata_obj.missing_values,
                        'path': str(metadata_obj.path)
                    }
                else:
                    # Already a dictionary
                    metadata = metadata_obj
                
                # Ensure we have the dataframe
                dataframe = df_clean
                
                # Validate Stage 1 output
                self._validate_stage1_output(dataframe, metadata, statistics)
                
                self.logger.info(f"✓ Data loaded: {metadata['rows']:,} rows × {metadata['columns']} columns")
                self.logger.info(f"✓ Quality score: {metadata.get('quality_score', 0.0):.2f}")
                self.logger.info(f"✓ Missing values: {statistics['data_quality']['missing_percentage']:.1f}%")
                self.logger.info("")
                
            except Exception as e:
                error_msg = f"Stage 1 failed: {str(e)}"
                errors.append(error_msg)
                self.logger.error(error_msg)
                self.logger.error(traceback.format_exc())
                raise AgentException(self.name, error_msg, e)
            
            # ================================================================
            # STAGE 2: INSIGHT EXTRACTION
            # ================================================================
            self.logger.info("┌─────────────────────────────────────────────────────────────┐")
            self.logger.info("│ [STAGE 2/4] INSIGHT EXTRACTION                              │")
            self.logger.info("└─────────────────────────────────────────────────────────────┘")
            
            try:
                # InsightAgent expects DataFrame directly
                insights = self.insight_agent.execute(dataframe)
                
                # Validate Stage 2 output
                self._validate_stage2_output(insights)
                
                num_insights = len(insights.get('ranked_insights', []))
                num_correlations = len(insights.get('correlations', {}).get('significant_pairs', []))
                num_trends = len(insights.get('trends', {}).get('detected_trends', []))
                
                self.logger.info(f"✓ Insights extracted: {num_insights}")
                self.logger.info(f"✓ Significant correlations: {num_correlations}")
                self.logger.info(f"✓ Trends detected: {num_trends}")
                self.logger.info("")
                
            except Exception as e:
                error_msg = f"Stage 2 failed: {str(e)}"
                errors.append(error_msg)
                self.logger.error(error_msg)
                self.logger.error(traceback.format_exc())
                raise AgentException(self.name, error_msg, e)
            
            # ================================================================
            # STAGE 3: VISUALIZATION (Optional)
            # ================================================================
            visualizations = None
            
            if self.enable_visualizations and self.visualization_agent:
                self.logger.info("┌─────────────────────────────────────────────────────────────┐")
                self.logger.info("│ [STAGE 3/4] VISUALIZATION GENERATION                        │")
                self.logger.info("└─────────────────────────────────────────────────────────────┘")
                
                try:
                    # Prepare input for VisualizationAgent
                    viz_input = {
                        'dataframe': dataframe,
                        'insights': insights,
                        'metadata': metadata
                    }
                    
                    # VisualizationAgent returns List[Path] directly
                    visualizations = self.visualization_agent.execute(viz_input)
                    
                    # Validate Stage 3 output
                    self._validate_stage3_output(visualizations)
                    
                    self.logger.info(f"✓ Charts generated: {len(visualizations)}")
                    for i, viz_path in enumerate(visualizations[:5], 1):
                        self.logger.info(f"  {i}. {viz_path.name}")
                    if len(visualizations) > 5:
                        self.logger.info(f"  ... and {len(visualizations) - 5} more")
                    self.logger.info("")
                    
                except Exception as e:
                    error_msg = f"Stage 3 (Visualization) failed: {str(e)}"
                    errors.append(error_msg)
                    self.logger.warning(error_msg)
                    self.logger.warning("Continuing without visualizations...")
                    visualizations = []
            else:
                self.logger.info("[STAGE 3/4] Visualization generation skipped (disabled)")
                self.logger.info("")
            
            # ================================================================
            # STAGE 4: NARRATIVE GENERATION (Optional)
            # ================================================================
            reports = None
            
            if self.enable_narratives and self.narrative_agent:
                self.logger.info("┌─────────────────────────────────────────────────────────────┐")
                self.logger.info("│ [STAGE 4/4] NARRATIVE REPORT GENERATION                     │")
                self.logger.info("└─────────────────────────────────────────────────────────────┘")
                
                try:
                    # Prepare input for NarrativeAgent
                    narrative_input = {
                        'dataframe': dataframe,
                        'insights': insights,
                        'metadata': metadata,
                        'visualizations': visualizations or [],
                        'statistics': statistics
                    }
                    
                    reports = self.narrative_agent.execute(narrative_input)
                    
                    # Validate Stage 4 output
                    self._validate_stage4_output(reports)
                    
                    self.logger.info(f"✓ Report generated: {reports['markdown'].name}")
                    if 'pdf' in reports and reports['pdf']:
                        self.logger.info(f"✓ PDF generated: {reports['pdf'].name}")
                    self.logger.info("")
                    
                except Exception as e:
                    error_msg = f"Stage 4 (Narrative) failed: {str(e)}"
                    errors.append(error_msg)
                    self.logger.warning(error_msg)
                    self.logger.warning("Continuing without narrative report...")
                    reports = None
            else:
                self.logger.info("[STAGE 4/4] Narrative generation skipped (disabled)")
                self.logger.info("")
            
            # ================================================================
            # PIPELINE COMPLETE
            # ================================================================
            end_time = datetime.now()
            execution_time = (end_time - start_time).total_seconds()
            
            self.logger.info("=" * 70)
            self.logger.info("✅ PIPELINE COMPLETED SUCCESSFULLY")
            self.logger.info("=" * 70)
            self.logger.info(f"Dataset: {file_path_obj.name}")
            self.logger.info(f"Rows: {metadata['rows']:,} | Columns: {metadata['columns']}")
            self.logger.info(f"Insights: {num_insights} | Charts: {len(visualizations) if visualizations else 0}")
            self.logger.info(f"Execution time: {execution_time:.2f} seconds")
            
            if reports and 'markdown' in reports:
                self.logger.info(f"📄 Report: {reports['markdown']}")
            if self.charts_dir and visualizations:
                self.logger.info(f"📊 Charts: {self.charts_dir}/")
            
            self.logger.info("=" * 70)
            self.logger.info("")
            
            # Return complete results
            return {
                'status': 'success',
                'dataset_path': file_path_obj,
                'dataframe': dataframe,
                'metadata': metadata,
                'statistics': statistics,
                'insights': insights,
                'visualizations': visualizations,
                'reports': reports,
                'execution_time': execution_time,
                'errors': errors,
                'timestamp': end_time.isoformat()
            }
            
        except AgentException:
            # Re-raise agent exceptions
            raise
            
        except Exception as e:
            # Wrap unexpected exceptions
            end_time = datetime.now()
            execution_time = (end_time - start_time).total_seconds()
            
            error_msg = f"Pipeline execution failed: {str(e)}"
            errors.append(error_msg)
            
            self.logger.error("=" * 70)
            self.logger.error("❌ PIPELINE FAILED")
            self.logger.error("=" * 70)
            self.logger.error(error_msg)
            self.logger.error(traceback.format_exc())
            self.logger.error("=" * 70)
            
            raise AgentException(self.name, error_msg, e)
    
    def _validate_stage1_output(
        self, 
        dataframe: Any, 
        metadata: Dict[str, Any], 
        statistics: Dict[str, Any]
    ) -> None:
        """
        Validate output from DataUnderstandingAgent.
        
        Args:
            dataframe: Cleaned DataFrame
            metadata: Dataset metadata
            statistics: Statistical summary
        
        Raises:
            AgentException: If validation fails
        """
        if dataframe is None:
            raise AgentException(
                self.name,
                "Stage 1 validation failed: DataFrame is None"
            )
        
        if not isinstance(metadata, dict):
            raise AgentException(
                self.name,
                "Stage 1 validation failed: metadata is not a dictionary"
            )
        
        required_metadata = ['rows', 'columns', 'quality_score']
        for key in required_metadata:
            if key not in metadata:
                raise AgentException(
                    self.name,
                    f"Stage 1 validation failed: missing metadata key '{key}'"
                )
        
        if metadata['rows'] == 0:
            raise AgentException(
                self.name,
                "Stage 1 validation failed: DataFrame is empty (0 rows)"
            )
        
        self.logger.debug("Stage 1 output validation passed")
    
    def _validate_stage2_output(self, insights: Dict[str, Any]) -> None:
        """
        Validate output from InsightAgent.
        
        Args:
            insights: Insights dictionary
        
        Raises:
            AgentException: If validation fails
        """
        if not isinstance(insights, dict):
            raise AgentException(
                self.name,
                "Stage 2 validation failed: insights is not a dictionary"
            )
        
        required_keys = ['ranked_insights', 'summary']
        for key in required_keys:
            if key not in insights:
                raise AgentException(
                    self.name,
                    f"Stage 2 validation failed: missing key '{key}'"
                )
        
        self.logger.debug("Stage 2 output validation passed")
    
    def _validate_stage3_output(self, visualizations: list) -> None:
        """
        Validate output from VisualizationAgent.
        
        Args:
            visualizations: List of visualization file paths
        
        Raises:
            AgentException: If validation fails
        """
        if not isinstance(visualizations, list):
            raise AgentException(
                self.name,
                "Stage 3 validation failed: visualizations is not a list"
            )
        
        # Check that files exist
        for viz_path in visualizations:
            if not Path(viz_path).exists():
                self.logger.warning(f"Visualization file not found: {viz_path}")
        
        self.logger.debug("Stage 3 output validation passed")
    
    def _validate_stage4_output(self, reports: Dict[str, Path]) -> None:
        """
        Validate output from NarrativeAgent.
        
        Args:
            reports: Dictionary of report file paths
        
        Raises:
            AgentException: If validation fails
        """
        if not isinstance(reports, dict):
            raise AgentException(
                self.name,
                "Stage 4 validation failed: reports is not a dictionary"
            )
        
        if 'markdown' not in reports:
            raise AgentException(
                self.name,
                "Stage 4 validation failed: missing 'markdown' report"
            )
        
        if not reports['markdown'].exists():
            raise AgentException(
                self.name,
                f"Stage 4 validation failed: Markdown report file not found: {reports['markdown']}"
            )
        
        self.logger.debug("Stage 4 output validation passed")
    
    def get_pipeline_status(self) -> Dict[str, Any]:
        """
        Get status information about the pipeline and agents.
        
        Returns:
            Dictionary with comprehensive pipeline status
        """
        return {
            "orchestrator": {
                "name": self.name,
                "version": "2.0",
                "agents_count": 4
            },
            "agents": {
                "data_understanding": str(self.data_understanding_agent),
                "insight": str(self.insight_agent),
                "visualization": str(self.visualization_agent) if self.visualization_agent else "Disabled",
                "narrative": str(self.narrative_agent) if self.narrative_agent else "Disabled"
            },
            "configuration": {
                "charts_dir": str(self.charts_dir),
                "reports_dir": str(self.reports_dir),
                "visualizations_enabled": self.enable_visualizations,
                "narratives_enabled": self.enable_narratives
            },
            "capabilities": {
                "supported_formats": ["CSV", "Excel (.xlsx, .xls)"],
                "analysis_features": [
                    "Statistical analysis",
                    "Correlation detection",
                    "Trend identification",
                    "Outlier detection",
                    "Pattern discovery"
                ],
                "visualization_types": [
                    "Correlation heatmaps",
                    "Distribution plots",
                    "Box plots",
                    "Bar charts",
                    "Time series"
                ],
                "report_formats": ["Markdown", "PDF"]
            }
        }
    
    def validate_input(self, input_data: str) -> None:
        """
        Validate input file path.
        
        Args:
            input_data: File path to validate
        
        Raises:
            ValueError: If input is invalid
        """
        super().validate_input(input_data)
        
        if not isinstance(input_data, (str, Path)):
            raise ValueError(
                f"{self.name}: Input must be a file path (string or Path object)"
            )
