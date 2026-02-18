"""
Orchestrator Agent - Coordinates the multi-agent pipeline.

This is the main controller that manages the workflow between all agents
and ensures proper execution of the data storytelling pipeline.
"""

from pathlib import Path
from typing import Optional
from datetime import datetime

from agents import BaseAgent, AgentException
from agents.data_analyzer import DataAnalyzerAgent
from agents.visualization import VisualizationAgent
from agents.narrative import NarrativeAgent
from models import DataStory
from config import Config


class OrchestratorAgent(BaseAgent[Path, DataStory]):
    """
    Orchestrator agent that coordinates all other agents in the pipeline.
    
    Pipeline flow:
    1. DataAnalyzerAgent: Load and analyze dataset
    2. VisualizationAgent: Generate charts
    3. NarrativeAgent: Create narrative report
    4. Save outputs to reports directory
    """
    
    def __init__(self):
        super().__init__(name="OrchestratorAgent")
        
        # Initialize sub-agents
        self.data_analyzer = DataAnalyzerAgent()
        self.visualizer = VisualizationAgent()
        self.narrator = NarrativeAgent()
        
        self.logger.info("All agents initialized successfully")
    
    def execute(self, input_data: Path) -> DataStory:
        """
        Execute the complete data storytelling pipeline.
        
        Args:
            input_data: Path to the dataset file
        
        Returns:
            Complete DataStory object with all outputs
        
        Raises:
            AgentException: If any stage of the pipeline fails
        """
        try:
            self.validate_input(input_data)
            
            self.logger.info("="*60)
            self.logger.info("Starting Autonomous Data Storytelling Pipeline")
            self.logger.info("="*60)
            
            # Stage 1: Data Analysis
            self.logger.info("\n[Stage 1/4] Data Analysis")
            df, metadata, insights = self.data_analyzer.execute(input_data)
            self.logger.info(f"✓ Analysis complete: {len(insights)} insights extracted")
            
            # Stage 2: Visualization
            self.logger.info("\n[Stage 2/4] Visualization Generation")
            charts = self.visualizer.execute((df, insights))
            self.logger.info(f"✓ Visualization complete: {len(charts)} charts generated")
            
            # Stage 3: Narrative Generation
            self.logger.info("\n[Stage 3/4] Narrative Report Generation")
            narrative = self.narrator.execute((metadata, insights, charts))
            self.logger.info(f"✓ Narrative complete: {len(narrative)} characters")
            
            # Stage 4: Save Report
            self.logger.info("\n[Stage 4/4] Saving Report")
            report_path = self._save_report(narrative, metadata.name)
            self.logger.info(f"✓ Report saved: {report_path}")
            
            # Create final data story
            story = DataStory(
                dataset_metadata=metadata,
                statistical_insights=insights,
                generated_charts=charts,
                narrative_report=narrative,
                report_path=report_path
            )
            
            self.logger.info("\n" + "="*60)
            self.logger.info("Pipeline completed successfully!")
            self.logger.info("="*60)
            self.logger.info(f"Report location: {report_path}")
            self.logger.info(f"Charts location: {Config.CHARTS_DIR}")
            
            return story
            
        except AgentException:
            # Re-raise agent exceptions
            raise
        except Exception as e:
            # Wrap other exceptions
            raise AgentException(
                self.name,
                f"Pipeline execution failed: {str(e)}",
                e
            )
    
    def _save_report(self, narrative: str, dataset_name: str) -> Path:
        """
        Save the narrative report to a file.
        
        Args:
            narrative: Report content
            dataset_name: Name of the dataset
        
        Returns:
            Path to the saved report
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"report_{dataset_name}_{timestamp}.md"
        report_path = Config.REPORTS_DIR / filename
        
        # Write report
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(narrative)
        
        return report_path
    
    def get_pipeline_status(self) -> dict:
        """
        Get status information about the pipeline and agents.
        
        Returns:
            Dictionary with pipeline status
        """
        return {
            "orchestrator": self.name,
            "agents": {
                "data_analyzer": str(self.data_analyzer),
                "visualizer": str(self.visualizer),
                "narrator": str(self.narrator)
            },
            "config": {
                "reports_dir": str(Config.REPORTS_DIR),
                "charts_dir": str(Config.CHARTS_DIR),
                "max_insights": Config.MAX_INSIGHTS
            }
        }
