"""
Example usage of the NarrativeAgent.

This script demonstrates how to use the NarrativeAgent to generate
AI-powered data storytelling reports.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta

from agents.narrative_agent import NarrativeAgent


def print_section(title: str):
    """Print a formatted section header."""
    print(f"\n{'='*80}")
    print(f"  {title}")
    print(f"{'='*80}\n")


def create_sample_insights() -> dict:
    """Create sample insights data."""
    return {
        'ranked_insights': [
            {
                'type': 'correlation',
                'importance': 0.85,
                'description': 'Strong positive correlation between marketing_spend and revenue (r=0.850, p=0.0001)'
            },
            {
                'type': 'trend',
                'importance': 0.78,
                'description': 'Increasing trend in website_traffic (R²=0.780, p=0.0001)'
            },
            {
                'type': 'outlier',
                'importance': 0.65,
                'description': 'customer_satisfaction has 25 outliers (2.5% of data)'
            },
            {
                'type': 'distribution_pattern',
                'importance': 0.60,
                'description': 'revenue is moderately right-skewed'
            },
            {
                'type': 'categorical_pattern',
                'importance': 0.55,
                'description': 'North region dominates sales (45.2% of total)'
            }
        ],
        'summary': {
            'total_insights': 15,
            'significant_correlations': 3,
            'significant_trends': 2,
            'total_outliers': 47,
            'distribution_patterns': 4,
            'categorical_patterns': 3
        },
        'correlations': {
            'significant_pairs': [
                {
                    'variable1': 'marketing_spend',
                    'variable2': 'revenue',
                    'correlation': 0.850,
                    'p_value': 0.0001
                },
                {
                    'variable1': 'customer_count',
                    'variable2': 'revenue',
                    'correlation': 0.720,
                    'p_value': 0.0002
                }
            ]
        },
        'trends': {
            'detected_trends': [
                {
                    'variable': 'website_traffic',
                    'direction': 'increasing',
                    'r_squared': 0.78,
                    'slope': 12.5
                },
                {
                    'variable': 'conversion_rate',
                    'direction': 'increasing',
                    'r_squared': 0.45,
                    'slope': 0.002
                }
            ]
        },
        'outliers': {
            'summary': {
                'total_outliers_iqr': 47,
                'total_outliers_zscore': 32,
                'columns_with_outliers': 3
            }
        },
        'patterns': {
            'distribution_patterns': [
                {
                    'variable': 'revenue',
                    'pattern': 'moderately_skewed',
                    'direction': 'right',
                    'description': 'revenue distribution is moderately right-skewed'
                }
            ],
            'categorical_patterns': [
                {
                    'variable': 'region',
                    'pattern': 'dominant_category',
                    'dominant_value': 'North',
                    'percentage': 45.2,
                    'description': 'North region dominates with 45.2% of records'
                }
            ]
        }
    }


def create_sample_metadata() -> dict:
    """Create sample metadata."""
    return {
        'name': 'SalesData_Q4_2024',
        'rows': 1000,
        'columns': 12,
        'quality_score': 0.85,
        'completeness': '95.5%'
    }


def create_sample_statistics() -> dict:
    """Create sample statistics."""
    return {
        'basic': {
            'total_records': 1000,
            'total_missing': 45,
            'missing_percentage': 4.5
        },
        'data_quality': {
            'quality_score': 0.85,
            'completeness': 0.955
        },
        'processing_summary': {
            'duplicates_removed': 12
        }
    }


def main():
    """Demonstrate NarrativeAgent capabilities."""
    
    print_section("NarrativeAgent - AI-Powered Data Storytelling")
    
    print("This example demonstrates the NarrativeAgent's ability to:")
    print("  • Generate engaging introductions")
    print("  • Summarize data characteristics")
    print("  • Explain statistical insights in plain language")
    print("  • Interpret visualizations")
    print("  • Provide conclusions and recommendations")
    print("  • Export to Markdown and PDF")
    
    # Initialize NarrativeAgent
    print_section("Initializing NarrativeAgent")
    
    print("Note: This agent requires an OpenAI API key.")
    print("Set OPENAI_API_KEY in .env file or pass as parameter.")
    print()
    
    agent = NarrativeAgent(
        model='gpt-3.5-turbo',
        max_retries=3,
        retry_delay=2
    )
    
    print(f"✓ Agent: {agent.name}")
    print(f"✓ Model: {agent.model}")
    print(f"✓ Output Directory: {agent.output_dir}")
    print(f"✓ Max Retries: {agent.max_retries}")
    print(f"✓ API Key Loaded: {'Yes' if agent.api_key else 'No (will use fallback)'}")
    
    if not agent.api_key:
        print()
        print("⚠ Warning: No API key found. The agent will use fallback templates.")
        print("   To enable AI generation:")
        print("   1. Create a .env file in the project root")
        print("   2. Add: OPENAI_API_KEY=your_key_here")
        print("   3. Get a key from: https://platform.openai.com/api-keys")
    
    # Prepare sample data
    print_section("Preparing Sample Data")
    
    insights = create_sample_insights()
    metadata = create_sample_metadata()
    statistics = create_sample_statistics()
    
    # Create sample visualizations list (paths would normally come from VisualizationAgent)
    visualizations = [
        Path('reports/figures/correlation_heatmap_20260218_143052.png'),
        Path('reports/figures/distributions_20260218_143052.png'),
        Path('reports/figures/boxplots_20260218_143053.png'),
        Path('reports/figures/bar_charts_20260218_143054.png'),
        Path('reports/figures/time_series_20260218_143055.png')
    ]
    
    # Simple sample dataframe
    np.random.seed(42)
    df = pd.DataFrame({
        'revenue': np.random.normal(10000, 2000, 1000),
        'marketing_spend': np.random.normal(2000, 500, 1000),
        'date': pd.date_range('2024-01-01', periods=1000, freq='H')
    })
    
    print(f"Sample dataset: {df.shape}")
    print(f"Insights: {len(insights['ranked_insights'])} ranked findings")
    print(f"Visualizations: {len(visualizations)} charts")
    print(f"Metadata: {metadata['name']}")
    
    # Prepare input
    input_data = {
        'dataframe': df,
        'insights': insights,
        'metadata': metadata,
        'visualizations': visualizations,
        'statistics': statistics
    }
    
    # Generate narrative report
    print_section("Generating Data Storytelling Report")
    
    print("Generating report sections...")
    print("This may take a moment if using AI generation...")
    print()
    
    try:
        output_files = agent.execute(input_data)
        
        # Display results
        print_section("Report Generated Successfully!")
        
        for format_type, file_path in output_files.items():
            size_kb = file_path.stat().st_size / 1024 if file_path.exists() else 0
            print(f"✓ {format_type.upper()}: {file_path.name} ({size_kb:.1f} KB)")
            print(f"  Location: {file_path.absolute()}")
            print()
        
        # Show markdown preview
        if 'markdown' in output_files:
            md_path = output_files['markdown']
            
            print_section("Report Preview (First 50 lines)")
            
            with open(md_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                for i, line in enumerate(lines[:50], 1):
                    print(line.rstrip())
                
                if len(lines) > 50:
                    print(f"\n... ({len(lines) - 50} more lines)\n")
        
        # Report structure
        print_section("Report Structure")
        
        print("The generated report includes:")
        print("  1. Executive Summary (Introduction)")
        print("  2. Data Overview")
        print("  3. Key Insights")
        print("  4. Visualization Analysis")
        print("  5. Conclusion")
        print("  6. Recommendations")
        print("  7. Appendix (Methodology & Metrics)")
        
        # Integration example
        print_section("Complete Pipeline Example")
        
        print("Full workflow with all agents:")
        print("""
from pathlib import Path
from agents.data_understanding import DataUnderstandingAgent
from agents.insight_agent import InsightAgent
from agents.visualization_agent import VisualizationAgent
from agents.narrative_agent import NarrativeAgent

# Step 1: Clean and understand data
data_agent = DataUnderstandingAgent()
df_clean, metadata, stats = data_agent.execute(Path('data.csv'))

# Step 2: Generate statistical insights
insight_agent = InsightAgent()
insights = insight_agent.execute(df_clean)

# Step 3: Create visualizations
viz_agent = VisualizationAgent()
viz_files = viz_agent.execute({
    'dataframe': df_clean,
    'insights': insights,
    'metadata': metadata
})

# Step 4: Generate narrative report
narrative_agent = NarrativeAgent()
reports = narrative_agent.execute({
    'dataframe': df_clean,
    'insights': insights,
    'metadata': metadata,
    'visualizations': viz_files,
    'statistics': stats
})

print(f"Report saved: {reports['markdown']}")
        """)
        
        print_section("Files Generated")
        
        print(f"Output directory: {agent.output_dir.absolute()}")
        print()
        
        for format_type, file_path in output_files.items():
            print(f"{format_type.upper()}:")
            print(f"  {file_path.absolute()}")
        
        print_section("Summary")
        
        print(f"✓ Successfully generated {len(output_files)} report format(s)")
        print(f"✓ Report sections: 6 main sections + appendix")
        print(f"✓ Total insights included: {insights['summary']['total_insights']}")
        print(f"✓ Visualizations referenced: {len(visualizations)}")
        
        if agent.api_key:
            print(f"✓ AI-generated content using: {agent.model}")
        else:
            print(f"✓ Fallback templates used (no API key)")
        
    except Exception as e:
        print(f"Error generating report: {str(e)}")
        print()
        print("Troubleshooting:")
        print("  1. Check that .env file exists with OPENAI_API_KEY")
        print("  2. Verify API key is valid")
        print("  3. Ensure output directory is writable")
        print("  4. Check that all required dependencies are installed")
    
    print_section("Complete!")
    print("Review the generated reports for data-driven insights and recommendations.")
    print()
    print("To enable AI generation:")
    print("  1. Copy .env.example to .env")
    print("  2. Add your OpenAI API key")
    print("  3. Run this example again")


if __name__ == "__main__":
    main()
