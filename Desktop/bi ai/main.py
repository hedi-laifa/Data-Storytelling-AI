"""
Main entry point for the Autonomous Data Storytelling System.

This module provides a command-line interface for running the multi-agent
data storytelling pipeline.

Usage:
    python main.py                          # Interactive mode
    python main.py path/to/dataset.csv      # Direct mode
    python main.py --help                   # Show help
"""

import sys
import argparse
from pathlib import Path
from typing import Optional

from agents.orchestrator import OrchestratorAgent
from agents import AgentException
from config import Config
from logger import setup_logger


# Module-level logger
logger = setup_logger(__name__)


def parse_arguments() -> argparse.Namespace:
    """
    Parse command-line arguments.
    
    Returns:
        Parsed arguments
    """
    parser = argparse.ArgumentParser(
        description="Autonomous Data Storytelling System - Multi-Agent AI Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py data/sales.csv              Run analysis on sales.csv
  python main.py                             Interactive mode - prompts for dataset path
  python main.py --dataset data/customers.xlsx   Specify dataset with flag

Supported formats: CSV, Excel (.xlsx, .xls), JSON, Parquet

The system will generate:
  - Statistical insights and analysis
  - Visualizations and charts (saved to reports/charts/)
  - Comprehensive narrative report (saved to reports/)
        """
    )
    
    parser.add_argument(
        'dataset',
        nargs='?',
        type=str,
        help='Path to the dataset file (CSV, Excel, JSON, or Parquet)'
    )
    
    parser.add_argument(
        '--dataset',
        '-d',
        dest='dataset_flag',
        type=str,
        help='Alternative way to specify dataset path'
    )
    
    parser.add_argument(
        '--output',
        '-o',
        type=str,
        help='Custom output directory for reports (default: reports/)'
    )
    
    parser.add_argument(
        '--log-level',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
        default='INFO',
        help='Set logging level (default: INFO)'
    )
    
    parser.add_argument(
        '--version',
        action='version',
        version='Autonomous Data Storytelling System v1.0.0'
    )
    
    return parser.parse_args()


def get_dataset_path_interactive() -> Path:
    """
    Prompt user for dataset path interactively.
    
    Returns:
        Path to dataset file
    
    Raises:
        KeyboardInterrupt: If user cancels
    """
    print("\n" + "="*60)
    print("  Autonomous Data Storytelling System")
    print("  Multi-Agent AI Pipeline")
    print("="*60 + "\n")
    
    while True:
        try:
            path_str = input("Enter path to your dataset file: ").strip()
            
            if not path_str:
                print("❌ Path cannot be empty. Please try again.\n")
                continue
            
            # Remove quotes if user included them
            path_str = path_str.strip('"').strip("'")
            
            dataset_path = Path(path_str)
            
            if not dataset_path.exists():
                print(f"❌ File not found: {dataset_path}")
                print("Please check the path and try again.\n")
                continue
            
            if not dataset_path.is_file():
                print(f"❌ Not a file: {dataset_path}")
                print("Please provide a path to a data file.\n")
                continue
            
            # Check file extension
            supported_extensions = {'.csv', '.xlsx', '.xls', '.json', '.parquet'}
            if dataset_path.suffix.lower() not in supported_extensions:
                print(f"⚠️  Warning: {dataset_path.suffix} may not be supported.")
                print(f"Supported formats: {', '.join(supported_extensions)}")
                
                confirm = input("Continue anyway? (y/n): ").strip().lower()
                if confirm != 'y':
                    continue
            
            return dataset_path
            
        except KeyboardInterrupt:
            print("\n\n❌ Cancelled by user.")
            raise
        except Exception as e:
            print(f"❌ Error: {e}\n")
            continue


def validate_dataset_path(path_str: str) -> Path:
    """
    Validate a dataset path string.
    
    Args:
        path_str: String path to validate
    
    Returns:
        Validated Path object
    
    Raises:
        ValueError: If path is invalid
    """
    if not path_str:
        raise ValueError("Dataset path cannot be empty")
    
    dataset_path = Path(path_str)
    
    if not dataset_path.exists():
        raise ValueError(f"File not found: {dataset_path}")
    
    if not dataset_path.is_file():
        raise ValueError(f"Not a file: {dataset_path}")
    
    return dataset_path


def print_summary(story) -> None:
    """
    Print a summary of the generated story.
    
    Args:
        story: DataStory object
    """
    print("\n" + "="*60)
    print("  📊 Analysis Complete!")
    print("="*60)
    print(f"\n📁 Dataset: {story.dataset_metadata.name}")
    print(f"📏 Size: {story.dataset_metadata.shape[0]:,} rows × {story.dataset_metadata.shape[1]} columns")
    print(f"\n💡 Insights Generated: {len(story.statistical_insights)}")
    print(f"📈 Charts Created: {len(story.generated_charts)}")
    print(f"\n📄 Report: {story.report_path}")
    print(f"🖼️  Charts: {Config.CHARTS_DIR}")
    print("\n" + "="*60)
    
    # Show top 3 insights
    if story.statistical_insights:
        print("\n🔍 Top Insights:\n")
        for i, insight in enumerate(story.statistical_insights[:3], 1):
            print(f"{i}. {insight.title}")
            print(f"   {insight.description[:100]}...")
            print()


def main() -> int:
    """
    Main entry point for the application.
    
    Returns:
        Exit code (0 for success, 1 for error)
    """
    try:
        # Parse arguments
        args = parse_arguments()
        
        # Set log level
        if args.log_level:
            Config.LOG_LEVEL = args.log_level
        
        # Ensure directories exist
        Config.create_directories()
        
        # Determine dataset path
        dataset_path: Optional[Path] = None
        
        if args.dataset:
            dataset_path = validate_dataset_path(args.dataset)
        elif args.dataset_flag:
            dataset_path = validate_dataset_path(args.dataset_flag)
        else:
            # Interactive mode
            dataset_path = get_dataset_path_interactive()
        
        logger.info(f"Starting analysis of: {dataset_path}")
        
        # Custom output directory if specified
        if args.output:
            Config.REPORTS_DIR = Path(args.output)
            Config.CHARTS_DIR = Config.REPORTS_DIR / "charts"
            Config.create_directories()
            logger.info(f"Using custom output directory: {Config.REPORTS_DIR}")
        
        # Initialize orchestrator
        print("\n🤖 Initializing AI agents...")
        orchestrator = OrchestratorAgent()
        
        # Execute pipeline
        print("🚀 Running analysis pipeline...\n")
        story = orchestrator.execute(dataset_path)
        
        # Print summary
        print_summary(story)
        
        print("\n✅ Success! Your data story is ready.")
        print(f"📖 Open the report: {story.report_path}\n")
        
        return 0
        
    except KeyboardInterrupt:
        logger.info("Operation cancelled by user")
        print("\n\n👋 Goodbye!")
        return 1
        
    except AgentException as e:
        logger.error(f"Agent error: {e}")
        print(f"\n❌ Error in {e.agent_name}: {str(e)}")
        if e.original_exception:
            logger.debug(f"Original exception: {e.original_exception}", exc_info=True)
        return 1
        
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        print(f"\n❌ Validation Error: {e}")
        return 1
        
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        print(f"\n❌ Unexpected Error: {e}")
        print("Please check the logs for more details.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
