"""
Example usage of the VisualizationAgent.

This script demonstrates how to use the VisualizationAgent to automatically
generate various types of charts and visualizations.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta

from agents.visualization_agent import VisualizationAgent


def print_section(title: str):
    """Print a formatted section header."""
    print(f"\n{'='*80}")
    print(f"  {title}")
    print(f"{'='*80}\n")


def create_sample_data() -> pd.DataFrame:
    """Create sample dataset with various data types."""
    np.random.seed(42)
    n_samples = 500
    
    # Create date range
    start_date = datetime(2024, 1, 1)
    dates = [start_date + timedelta(days=i) for i in range(n_samples)]
    
    # Generate data
    df = pd.DataFrame({
        'date': dates,
        
        # Time series data with trend
        'revenue': 10000 + np.arange(n_samples) * 20 + np.random.normal(0, 500, n_samples),
        'expenses': 6000 + np.arange(n_samples) * 10 + np.random.normal(0, 300, n_samples),
        'profit': None,
        
        # Correlated variables
        'marketing_spend': np.random.normal(2000, 400, n_samples),
        'customer_count': None,
        
        # Variables with outliers
        'website_traffic': np.random.normal(5000, 800, n_samples),
        'conversion_rate': np.random.normal(0.05, 0.01, n_samples),
        
        # Categorical variables
        'region': np.random.choice(['North', 'South', 'East', 'West'], n_samples, p=[0.4, 0.3, 0.2, 0.1]),
        'product_category': np.random.choice(['Electronics', 'Clothing', 'Food', 'Books'], n_samples),
        'customer_segment': np.random.choice(['Premium', 'Standard', 'Basic'], n_samples, p=[0.2, 0.5, 0.3]),
        
        # Distribution analysis
        'satisfaction_score': np.random.beta(8, 2, n_samples) * 5,  # Right-skewed
        'response_time_ms': np.random.gamma(2, 50, n_samples),  # Gamma distribution
    })
    
    # Create derived columns
    df['profit'] = df['revenue'] - df['expenses']
    df['customer_count'] = (df['marketing_spend'] * 2.5 + np.random.normal(0, 200, n_samples)).astype(int)
    
    # Add some outliers
    outlier_indices = np.random.choice(n_samples, 20, replace=False)
    df.loc[outlier_indices, 'website_traffic'] = np.random.uniform(10000, 15000, 20)
    
    # Add some missing values
    missing_indices = np.random.choice(n_samples, 10, replace=False)
    df.loc[missing_indices, 'conversion_rate'] = np.nan
    
    return df


def main():
    """Demonstrate VisualizationAgent capabilities."""
    
    print_section("VisualizationAgent - Automatic Chart Generation")
    
    # Create sample data
    print("Creating sample dataset...")
    df = create_sample_data()
    
    print(f"Dataset shape: {df.shape}")
    print(f"Columns: {', '.join(df.columns[:8])}...")
    print(f"Date range: {df['date'].min()} to {df['date'].max()}")
    
    # Initialize VisualizationAgent
    print_section("Initializing VisualizationAgent")
    
    agent = VisualizationAgent(
        style='seaborn-v0_8',
        color_palette='viridis',
        fig_size=(12, 8),
        dpi=300,
        interactive=True
    )
    
    print(f"✓ Agent: {agent.name}")
    print(f"✓ Output Directory: {agent.output_dir}")
    print(f"✓ Style: {agent.style}")
    print(f"✓ DPI: {agent.dpi}")
    print(f"✓ Interactive Mode: {agent.interactive}")
    
    # Prepare input data
    input_data = {
        'dataframe': df,
        'insights': {},  # Could include insights from InsightAgent
        'metadata': {
            'name': 'Sample Business Data',
            'description': 'Sample dataset for visualization demonstration'
        }
    }
    
    # Generate visualizations
    print_section("Generating Visualizations")
    
    print("Running visualization pipeline...")
    generated_files = agent.execute(input_data)
    
    # Display results
    print_section("Generated Visualizations")
    
    print(f"Total files generated: {len(generated_files)}\n")
    
    # Categorize files
    static_files = [f for f in generated_files if f.suffix == '.png']
    interactive_files = [f for f in generated_files if f.suffix == '.html']
    
    print(f"Static visualizations (.png): {len(static_files)}")
    for file in static_files:
        size_kb = file.stat().st_size / 1024
        print(f"  ✓ {file.name} ({size_kb:.1f} KB)")
    
    print(f"\nInteractive visualizations (.html): {len(interactive_files)}")
    for file in interactive_files:
        size_kb = file.stat().st_size / 1024
        print(f"  ✓ {file.name} ({size_kb:.1f} KB)")
    
    # Chart type summary
    print_section("Chart Types Generated")
    
    chart_types = {
        'Correlation Heatmaps': len([f for f in generated_files if 'correlation' in f.name]),
        'Distribution Histograms': len([f for f in generated_files if 'distribution' in f.name]),
        'Box Plots': len([f for f in generated_files if 'boxplot' in f.name]),
        'Bar Charts': len([f for f in generated_files if 'bar_chart' in f.name]),
        'Time Series Plots': len([f for f in generated_files if 'time_series' in f.name])
    }
    
    for chart_type, count in chart_types.items():
        if count > 0:
            print(f"✓ {chart_type}: {count}")
    
    # Integration Example
    print_section("Integration with InsightAgent")
    
    print("Example workflow:")
    print("1. DataUnderstandingAgent → Clean and prepare data")
    print("2. InsightAgent → Generate statistical insights")
    print("3. VisualizationAgent → Create charts based on insights")
    print("4. NarrativeAgent → Generate report with embedded visualizations")
    
    print("\nCode example:")
    print("""
    # Step 1: Clean data
    data_agent = DataUnderstandingAgent()
    df_clean, metadata, stats = data_agent.execute(Path('data.csv'))
    
    # Step 2: Generate insights
    insight_agent = InsightAgent()
    insights = insight_agent.execute(df_clean)
    
    # Step 3: Create visualizations
    viz_agent = VisualizationAgent()
    viz_files = viz_agent.execute({
        'dataframe': df_clean,
        'insights': insights,
        'metadata': metadata
    })
    
    # Step 4: Generate report
    narrative_agent = NarrativeAgent()
    report = narrative_agent.execute({
        'insights': insights,
        'visualizations': viz_files
    })
    """)
    
    # File locations
    print_section("Output Files")
    
    print(f"All visualizations saved to: {agent.output_dir}")
    print(f"Absolute path: {agent.output_dir.absolute()}")
    
    if static_files:
        print(f"\nView static charts:")
        for file in static_files[:3]:  # Show first 3
            print(f"  {file.absolute()}")
    
    if interactive_files:
        print(f"\nView interactive charts (open in browser):")
        for file in interactive_files[:3]:  # Show first 3
            print(f"  {file.absolute()}")
    
    print_section("Summary")
    
    print(f"✓ Successfully generated {len(generated_files)} visualizations")
    print(f"✓ Static images: {len(static_files)} files")
    print(f"✓ Interactive HTML: {len(interactive_files)} files")
    print(f"✓ All files saved to: {agent.output_dir}")
    
    print("\nChart types:")
    print(f"  • Correlation heatmaps (static + interactive)")
    print(f"  • Distribution histograms with KDE")
    print(f"  • Box plots for outlier detection")
    print(f"  • Categorical bar charts")
    print(f"  • Time series line plots with moving averages")
    
    print_section("Complete!")
    print("VisualizationAgent successfully generated comprehensive visualizations.")
    print("Open the HTML files in your browser for interactive exploration!")


if __name__ == "__main__":
    main()
