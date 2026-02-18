"""
Example usage of the InsightAgent.

This script demonstrates how to use the InsightAgent to generate
comprehensive statistical insights from a dataset.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from agents.insight_agent import InsightAgent


def print_section(title: str):
    """Print a formatted section header."""
    print(f"\n{'='*80}")
    print(f"  {title}")
    print(f"{'='*80}\n")


def main():
    """Demonstrate InsightAgent capabilities."""
    
    print_section("InsightAgent - Advanced Statistical Insights")
    
    # Create sample data
    np.random.seed(42)
    n_samples = 1000
    
    df = pd.DataFrame({
        # Strongly correlated variables
        'sales': np.random.normal(10000, 2000, n_samples),
        'marketing_spend': np.random.normal(5000, 1000, n_samples),
        
        # Add correlation
        'revenue': None,
        
        # Variable with outliers
        'customer_satisfaction': np.random.normal(4.0, 0.5, n_samples),
        
        # Categorical variables
        'region': np.random.choice(['North', 'South', 'East', 'West'], n_samples),
        'product_category': np.random.choice(['Electronics', 'Clothing', 'Food'], n_samples, p=[0.5, 0.3, 0.2]),
        
        # Trend variable
        'month': range(n_samples),
        'website_traffic': None
    })
    
    # Create correlations
    df['revenue'] = df['sales'] * 1.5 + df['marketing_spend'] * 0.8 + np.random.normal(0, 500, n_samples)
    
    # Add outliers to satisfaction
    outlier_indices = np.random.choice(n_samples, 50, replace=False)
    df.loc[outlier_indices, 'customer_satisfaction'] = np.random.choice([1.0, 5.0], 50)
    
    # Create trend
    df['website_traffic'] = 1000 + df['month'] * 2 + np.random.normal(0, 100, n_samples)
    
    # Add some missing values
    missing_indices = np.random.choice(n_samples, 20, replace=False)
    df.loc[missing_indices, 'customer_satisfaction'] = np.nan
    
    print(f"Dataset shape: {df.shape}")
    print(f"Columns: {', '.join(df.columns)}")
    
    # Initialize InsightAgent
    print_section("Initializing InsightAgent")
    
    agent = InsightAgent(
        significance_level=0.05,
        outlier_method='both',
        min_correlation=0.3,
        top_insights=15
    )
    
    print(f"✓ Agent: {agent.name}")
    print(f"✓ Significance Level: {agent.significance_level}")
    print(f"✓ Outlier Method: {agent.outlier_method}")
    print(f"✓ Min Correlation: {agent.min_correlation}")
    
    # Execute insight generation
    print_section("Generating Insights")
    
    insights = agent.execute(df)
    
    # Display metadata
    print_section("Dataset Metadata")
    
    meta = insights['metadata']
    print(f"Rows: {meta['rows']:,}")
    print(f"Columns: {meta['columns']}")
    print(f"Numeric Columns: {meta['numeric_columns']}")
    print(f"Categorical Columns: {meta['categorical_columns']}")
    print(f"Memory Usage: {meta['memory_usage_mb']:.2f} MB")
    
    # Display summary statistics
    print_section("Summary Statistics - Top 3 Numeric Variables")
    
    numeric_stats = insights['summary_statistics']['numeric']
    for i, (col, stats) in enumerate(list(numeric_stats.items())[:3]):
        print(f"\n{col}:")
        print(f"  Mean: {stats['mean']:.2f} ± {stats['std']:.2f}")
        print(f"  Median: {stats['median']:.2f}")
        print(f"  Range: [{stats['min']:.2f}, {stats['max']:.2f}]")
        print(f"  Skewness: {stats['skewness']:.3f}")
        print(f"  Kurtosis: {stats['kurtosis']:.3f}")
    
    # Display correlations
    print_section("Top Correlations")
    
    if 'significant_pairs' in insights['correlations']:
        for i, corr in enumerate(insights['correlations']['significant_pairs'][:5], 1):
            print(f"{i}. {corr['variable1']} ↔ {corr['variable2']}")
            print(f"   Correlation: {corr['correlation']:.4f} ({corr['strength']}, {corr['direction']})")
            print(f"   P-value: {corr['p_value']:.4e}")
            print(f"   Significant: {'✓' if corr['significant'] else '✗'}")
            print()
    
    # Display trends
    print_section("Detected Trends")
    
    if 'detected_trends' in insights['trends']:
        trends = insights['trends']['detected_trends']
        print(f"Total trends detected: {len(trends)}")
        print(f"Significant trends: {insights['trends']['significant_trends']}\n")
        
        for i, trend in enumerate(trends[:5], 1):
            print(f"{i}. {trend['variable']}")
            print(f"   Direction: {trend['direction']}")
            print(f"   R-squared: {trend['r_squared']:.4f}")
            print(f"   Slope: {trend['slope']:.4e}")
            print(f"   Significant: {'✓' if trend['significant'] else '✗'}")
            print()
    
    # Display outliers
    print_section("Outlier Detection")
    
    outlier_summary = insights['outliers']['summary']
    print(f"Total outliers (IQR method): {outlier_summary['total_outliers_iqr']}")
    print(f"Total outliers (Z-score method): {outlier_summary['total_outliers_zscore']}")
    print(f"Columns with outliers: {outlier_summary['columns_with_outliers']}\n")
    
    # Show top column with outliers
    outlier_cols = insights['outliers']['by_column']
    for col, info in list(outlier_cols.items())[:3]:
        if info['iqr_method']['count'] > 0:
            print(f"{col}:")
            print(f"  IQR method: {info['iqr_method']['count']} outliers "
                  f"({info['iqr_method']['percentage']:.1f}%)")
            print(f"  Range: [{info['iqr_method']['lower_bound']:.2f}, "
                  f"{info['iqr_method']['upper_bound']:.2f}]")
            print()
    
    # Display patterns
    print_section("Identified Patterns")
    
    patterns = insights['patterns']
    print(f"Distribution patterns: {len(patterns['distribution_patterns'])}")
    print(f"Categorical patterns: {len(patterns['categorical_patterns'])}")
    print(f"Relationship patterns: {len(patterns['relationship_patterns'])}\n")
    
    # Show some patterns
    for pattern in patterns['distribution_patterns'][:3]:
        print(f"• {pattern['description']}")
    
    for pattern in patterns['categorical_patterns'][:3]:
        print(f"• {pattern['description']}")
    
    # Display ranked insights
    print_section("Top 10 Ranked Insights")
    
    for i, insight in enumerate(insights['ranked_insights'][:10], 1):
        print(f"{i}. [{insight['type'].upper()}] (Importance: {insight['importance']:.3f})")
        print(f"   {insight['description']}")
        print()
    
    # Display summary
    print_section("Summary")
    
    summary = insights['summary']
    print(f"Total insights generated: {summary['total_insights']}")
    print(f"Significant correlations: {summary['significant_correlations']}")
    print(f"Significant trends: {summary['significant_trends']}")
    print(f"Total outliers detected: {summary['total_outliers']}")
    print(f"Distribution patterns: {summary['distribution_patterns']}")
    print(f"Categorical patterns: {summary['categorical_patterns']}")
    print(f"\nTop insight: {summary['top_insight']}")
    
    print_section("Complete!")
    print("InsightAgent successfully generated comprehensive insights.")
    print("Check the insights dictionary for complete analysis results.")


if __name__ == "__main__":
    main()
