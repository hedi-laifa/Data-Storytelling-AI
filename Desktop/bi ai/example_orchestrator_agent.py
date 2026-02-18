"""
Example: OrchestratorAgent - Complete Autonomous Data Storytelling Pipeline

This example demonstrates how to use the OrchestratorAgent to run the
complete 4-agent pipeline from raw data to final reports.

The pipeline includes:
1. DataUnderstandingAgent - Data loading and preprocessing
2. InsightAgent - Statistical analysis and pattern discovery
3. VisualizationAgent - Chart generation
4. NarrativeAgent - AI-powered report writing

Usage:
    python example_orchestrator_agent.py
"""

from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

from agents.orchestrator_agent import OrchestratorAgent
from agents import AgentException


def create_sample_dataset(output_path: Path) -> None:
    """
    Create a realistic sample dataset for demonstration.
    
    Args:
        output_path: Where to save the CSV file
    """
    print("Creating sample dataset...")
    
    # Generate realistic sales data
    np.random.seed(42)
    n_records = 500
    
    # Date range
    start_date = datetime(2023, 1, 1)
    dates = [start_date + timedelta(days=i) for i in range(n_records)]
    
    # Product categories
    categories = ['Electronics', 'Clothing', 'Food', 'Books', 'Home & Garden']
    
    # Regions
    regions = ['North', 'South', 'East', 'West']
    
    # Generate correlated data
    base_price = np.random.uniform(10, 500, n_records)
    quantity = np.random.poisson(5, n_records) + 1
    
    # Revenue is price * quantity with some noise
    revenue = base_price * quantity * np.random.uniform(0.9, 1.1, n_records)
    
    # Customer age (with some correlation to revenue)
    customer_age = np.random.normal(35, 15, n_records) + (revenue / 1000)
    customer_age = np.clip(customer_age, 18, 85).astype(int)
    
    # Customer satisfaction (negatively correlated with price)
    satisfaction = 5 - (base_price / 200) + np.random.normal(0, 0.5, n_records)
    satisfaction = np.clip(satisfaction, 1, 5).round(1)
    
    # Create DataFrame
    df = pd.DataFrame({
        'date': dates,
        'product_category': np.random.choice(categories, n_records),
        'region': np.random.choice(regions, n_records),
        'price': base_price.round(2),
        'quantity': quantity,
        'revenue': revenue.round(2),
        'customer_age': customer_age,
        'customer_satisfaction': satisfaction,
        'is_weekend': [d.weekday() >= 5 for d in dates],
        'discount_applied': np.random.choice([True, False], n_records, p=[0.3, 0.7])
    })
    
    # Add some missing values (realistic scenario)
    missing_indices = np.random.choice(n_records, size=int(n_records * 0.02), replace=False)
    df.loc[missing_indices, 'customer_satisfaction'] = np.nan
    
    # Add a few duplicates
    df = pd.concat([df, df.iloc[:5]], ignore_index=True)
    
    # Save to CSV
    df.to_csv(output_path, index=False)
    print(f"✓ Sample dataset created: {output_path}")
    print(f"  Records: {len(df)}")
    print(f"  Columns: {len(df.columns)}")
    print()


def example_basic_pipeline():
    """
    Example 1: Basic pipeline execution (all stages enabled).
    """
    print("=" * 70)
    print("EXAMPLE 1: Basic Pipeline Execution")
    print("=" * 70)
    print()
    
    # Create sample dataset
    data_dir = Path('data')
    data_dir.mkdir(exist_ok=True)
    dataset_path = data_dir / 'sample_sales.csv'
    
    if not dataset_path.exists():
        create_sample_dataset(dataset_path)
    
    # Initialize orchestrator (all features enabled)
    orchestrator = OrchestratorAgent(
        output_dir='pipeline_output',
        enable_visualizations=True,
        enable_narratives=True  # Requires OpenAI API key in .env
    )
    
    try:
        # Run the complete pipeline
        print("Starting pipeline...\n")
        result = orchestrator.run_pipeline(str(dataset_path))
        
        # Display results
        print("\n" + "=" * 70)
        print("PIPELINE RESULTS")
        print("=" * 70)
        print(f"Status: {result['status']}")
        print(f"Dataset: {result['dataset_path'].name}")
        print(f"Rows: {result['metadata']['rows']:,}")
        print(f"Columns: {result['metadata']['columns']}")
        print(f"Quality Score: {result['metadata']['quality_score']:.2f}")
        print(f"Execution Time: {result['execution_time']:.2f} seconds")
        print()
        
        # Insights summary
        insights = result['insights']
        print(f"📊 Analysis Results:")
        print(f"  Total Insights: {len(insights['ranked_insights'])}")
        print(f"  Correlations: {len(insights.get('correlations', {}).get('significant_pairs', []))}")
        print(f"  Trends: {len(insights.get('trends', {}).get('detected_trends', []))}")
        print()
        
        # Visualizations
        if result['visualizations']:
            print(f"📈 Visualizations Generated: {len(result['visualizations'])}")
            for i, viz in enumerate(result['visualizations'][:3], 1):
                print(f"  {i}. {viz.name}")
            if len(result['visualizations']) > 3:
                print(f"  ... and {len(result['visualizations']) - 3} more")
            print()
        
        # Reports
        if result['reports']:
            print(f"📝 Reports Generated:")
            print(f"  Markdown: {result['reports']['markdown']}")
            if 'pdf' in result['reports'] and result['reports']['pdf']:
                print(f"  PDF: {result['reports']['pdf']}")
            print()
        
        # Top insights preview
        print("🔍 Top 3 Insights:")
        for i, insight in enumerate(insights['ranked_insights'][:3], 1):
            print(f"  {i}. [{insight['type'].upper()}] {insight['description']}")
            print(f"     Importance: {insight['importance']:.2f}")
        print()
        
    except AgentException as e:
        print(f"\n❌ Pipeline failed: {e}")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")


def example_partial_pipeline():
    """
    Example 2: Pipeline with only data understanding and insights (no viz/narrative).
    """
    print("=" * 70)
    print("EXAMPLE 2: Partial Pipeline (Analysis Only)")
    print("=" * 70)
    print()
    
    # Create sample dataset
    data_dir = Path('data')
    data_dir.mkdir(exist_ok=True)
    dataset_path = data_dir / 'sample_sales.csv'
    
    if not dataset_path.exists():
        create_sample_dataset(dataset_path)
    
    # Initialize orchestrator with visualization and narrative disabled
    orchestrator = OrchestratorAgent(
        output_dir='pipeline_output',
        enable_visualizations=False,
        enable_narratives=False
    )
    
    try:
        # Run pipeline (only stages 1-2)
        print("Starting analysis-only pipeline...\n")
        result = orchestrator.run_pipeline(str(dataset_path))
        
        print("\n" + "=" * 70)
        print("ANALYSIS RESULTS")
        print("=" * 70)
        
        # Display dataframe info
        df = result['dataframe']
        print(f"\n📊 Cleaned DataFrame:")
        print(f"  Shape: {df.shape}")
        print(f"  Columns: {list(df.columns)}")
        print(f"  Data types: {df.dtypes.value_counts().to_dict()}")
        print()
        
        # Display statistics
        stats = result['statistics']
        print(f"📈 Data Quality:")
        print(f"  Quality Score: {result['metadata']['quality_score']:.2f}")
        print(f"  Missing Values: {stats['basic']['missing_percentage']:.2f}%")
        print(f"  Total Records: {stats['basic']['total_records']:,}")
        print()
        
        # Correlation insights
        correlations = result['insights'].get('correlations', {})
        if correlations.get('significant_pairs'):
            print(f"🔗 Top Correlations:")
            for corr in correlations['significant_pairs'][:3]:
                print(f"  {corr['variable1']} ↔ {corr['variable2']}: {corr['correlation']:.3f}")
            print()
        
        # Trend insights
        trends = result['insights'].get('trends', {})
        if trends.get('detected_trends'):
            print(f"📈 Detected Trends:")
            for trend in trends['detected_trends'][:3]:
                print(f"  {trend['variable']}: {trend['direction']} (R²={trend['r_squared']:.3f})")
            print()
        
    except AgentException as e:
        print(f"\n❌ Pipeline failed: {e}")


def example_custom_configuration():
    """
    Example 3: Pipeline with custom configuration.
    """
    print("=" * 70)
    print("EXAMPLE 3: Custom Configuration")
    print("=" * 70)
    print()
    
    # Create sample dataset
    data_dir = Path('data')
    data_dir.mkdir(exist_ok=True)
    dataset_path = data_dir / 'sample_sales.csv'
    
    if not dataset_path.exists():
        create_sample_dataset(dataset_path)
    
    # Initialize with custom directories and settings
    orchestrator = OrchestratorAgent(
        charts_dir='custom_charts',
        reports_dir='custom_reports',
        missing_value_strategy='median',  # Use median for missing values
        enable_visualizations=True,
        enable_narratives=False  # Skip narrative (no API key required)
    )
    
    # Display pipeline status
    status = orchestrator.get_pipeline_status()
    
    print("Pipeline Configuration:")
    print(f"  Orchestrator: {status['orchestrator']['name']} v{status['orchestrator']['version']}")
    print(f"  Charts Directory: {status['configuration']['charts_dir']}")
    print(f"  Reports Directory: {status['configuration']['reports_dir']}")
    print(f"  Visualizations: {'Enabled' if status['configuration']['visualizations_enabled'] else 'Disabled'}")
    print(f"  Narratives: {'Enabled' if status['configuration']['narratives_enabled'] else 'Disabled'}")
    print()
    
    print("Agents:")
    for agent_name, agent_info in status['agents'].items():
        print(f"  - {agent_name}: {agent_info}")
    print()
    
    try:
        # Run pipeline
        print("Starting pipeline with custom configuration...\n")
        result = orchestrator.run_pipeline(str(dataset_path))
        
        print(f"\n✓ Pipeline completed in {result['execution_time']:.2f} seconds")
        print(f"✓ Charts saved to: custom_charts/")
        print(f"✓ Generated {len(result['visualizations'])} visualizations")
        
    except AgentException as e:
        print(f"\n❌ Pipeline failed: {e}")


def example_error_handling():
    """
    Example 4: Demonstrate error handling and validation.
    """
    print("=" * 70)
    print("EXAMPLE 4: Error Handling")
    print("=" * 70)
    print()
    
    orchestrator = OrchestratorAgent(
        output_dir='pipeline_output',
        enable_visualizations=False,
        enable_narratives=False
    )
    
    # Test 1: Non-existent file
    print("Test 1: Non-existent file")
    try:
        orchestrator.run_pipeline('data/nonexistent.csv')
    except AgentException as e:
        print(f"  ✓ Caught expected error: {e}")
    print()
    
    # Test 2: Invalid input type
    print("Test 2: Invalid input type")
    try:
        orchestrator.execute(12345)  # Should be string or Path
    except (ValueError, AgentException) as e:
        print(f"  ✓ Caught expected error: {e}")
    print()
    
    # Test 3: Pipeline status
    print("Test 3: Get pipeline status (should work)")
    status = orchestrator.get_pipeline_status()
    print(f"  ✓ Status retrieved: {status['orchestrator']['agents_count']} agents loaded")
    print()


def main():
    """
    Run all examples.
    """
    print("\n")
    print("╔═══════════════════════════════════════════════════════════════════╗")
    print("║         ORCHESTRATOR AGENT - EXAMPLES & DEMONSTRATIONS           ║")
    print("╚═══════════════════════════════════════════════════════════════════╝")
    print()
    
    print("This script demonstrates the OrchestratorAgent - the coordinator")
    print("of the complete autonomous data storytelling pipeline.")
    print()
    
    # Create data directory
    Path('data').mkdir(exist_ok=True)
    
    # Run examples
    try:
        # Example 1: Full pipeline (comment out if no OpenAI API key)
        # example_basic_pipeline()
        # print("\n" + "─" * 70 + "\n")
        
        # Example 2: Analysis only (no API key required)
        example_partial_pipeline()
        print("\n" + "─" * 70 + "\n")
        
        # Example 3: Custom configuration
        example_custom_configuration()
        print("\n" + "─" * 70 + "\n")
        
        # Example 4: Error handling
        example_error_handling()
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
    
    print()
    print("╔═══════════════════════════════════════════════════════════════════╗")
    print("║                      EXAMPLES COMPLETED                           ║")
    print("╚═══════════════════════════════════════════════════════════════════╝")
    print()
    print("📚 For full pipeline with narrative reports:")
    print("   1. Set up OpenAI API key in .env file")
    print("   2. Uncomment example_basic_pipeline() above")
    print("   3. Re-run this script")
    print()
    print("📖 Documentation:")
    print("   - agents/orchestrator_agent.py - Implementation")
    print("   - tests/test_system.py - Test suite")
    print("   - README.md - Complete system overview")
    print()


if __name__ == '__main__':
    main()
