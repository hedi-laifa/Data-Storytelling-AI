"""
Example usage of the DataUnderstandingAgent.

This script demonstrates how to use the DataUnderstandingAgent to:
- Load datasets
- Clean and validate data
- Generate descriptive statistics
- Get data quality metrics
"""

from pathlib import Path
from agents.data_understanding import DataUnderstandingAgent


def main():
    """Demonstrate DataUnderstandingAgent usage."""
    
    print("=" * 70)
    print("DataUnderstandingAgent - Example Usage")
    print("=" * 70)
    
    # Initialize the agent with different strategies
    print("\n1. Creating DataUnderstandingAgent with 'auto' strategy...")
    agent = DataUnderstandingAgent(
        handle_missing="auto",
        remove_duplicates=True,
        normalize_columns=True
    )
    
    # Path to sample data
    data_path = Path("data/sample_sales.csv")
    
    if not data_path.exists():
        print(f"\n❌ Sample data not found at: {data_path}")
        print("Please ensure data/sample_sales.csv exists.")
        return
    
    # Execute data understanding
    print(f"\n2. Loading and analyzing: {data_path}")
    print("-" * 70)
    
    try:
        df_clean, metadata, statistics = agent.execute(data_path)
        
        print("\n" + "=" * 70)
        print("✅ DATA UNDERSTANDING COMPLETE")
        print("=" * 70)
        
        # Display metadata
        print("\n📊 DATASET METADATA")
        print("-" * 70)
        print(f"Name:              {metadata.name}")
        print(f"Shape:             {metadata.shape[0]:,} rows × {metadata.shape[1]} columns")
        print(f"Memory Usage:      {metadata.memory_usage / (1024**2):.2f} MB")
        print(f"Load Time:         {metadata.loaded_at.strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Display column info
        print("\n📋 COLUMNS")
        print("-" * 70)
        for i, (col, dtype) in enumerate(zip(metadata.columns, metadata.dtypes.values()), 1):
            missing = metadata.missing_values.get(col, 0)
            missing_pct = (missing / metadata.shape[0] * 100) if metadata.shape[0] > 0 else 0
            col_type = statistics['column_types'].get(col, 'unknown')
            print(f"{i:2d}. {col:20s} | {dtype:15s} | Type: {col_type:20s} | Missing: {missing:4d} ({missing_pct:5.1f}%)")
        
        # Display processing summary
        print("\n🔧 PROCESSING SUMMARY")
        print("-" * 70)
        proc = statistics['processing_summary']
        print(f"Original:          {proc['original_rows']:,} rows × {proc['original_columns']} columns")
        print(f"Final:             {proc['final_rows']:,} rows × {proc['final_columns']} columns")
        print(f"Rows Removed:      {proc['rows_removed']:,} ({proc['rows_removed']/proc['original_rows']*100:.1f}%)")
        print(f"Duplicates:        {proc['duplicates_removed']:,}")
        print(f"Columns Renamed:   {'Yes' if proc['columns_renamed'] else 'No'}")
        
        # Display data quality
        print("\n✨ DATA QUALITY METRICS")
        print("-" * 70)
        quality = statistics['data_quality']
        print(f"Overall Score:     {quality['quality_score']:.1%} {'🟢' if quality['quality_score'] > 0.8 else '🟡' if quality['quality_score'] > 0.6 else '🔴'}")
        print(f"Completeness:      {quality['completeness']:.1%}")
        print(f"Missing Values:    {quality['missing_values']:,} ({quality['missing_percentage']:.2f}%)")
        
        # Display type distribution
        print("\n📊 COLUMN TYPE DISTRIBUTION")
        print("-" * 70)
        for col_type, count in statistics['type_distribution'].items():
            print(f"{col_type:25s}: {count:3d} columns")
        
        # Display numeric summary (first 5 columns)
        if statistics['numeric_summary']:
            print("\n📈 NUMERIC SUMMARY (Sample)")
            print("-" * 70)
            for col, stats_dict in list(statistics['numeric_summary'].items())[:3]:
                print(f"\n{col}:")
                print(f"  Mean:   {stats_dict.get('mean', 0):>12.2f}")
                print(f"  Median: {stats_dict.get('50%', 0):>12.2f}")
                print(f"  Std:    {stats_dict.get('std', 0):>12.2f}")
                print(f"  Min:    {stats_dict.get('min', 0):>12.2f}")
                print(f"  Max:    {stats_dict.get('max', 0):>12.2f}")
        
        # Display categorical summary
        if statistics['categorical_summary']:
            print("\n🏷️  CATEGORICAL SUMMARY")
            print("-" * 70)
            for col, cat_stats in statistics['categorical_summary'].items():
                print(f"{col}:")
                print(f"  Unique values:  {cat_stats['unique_values']:,}")
                print(f"  Most common:    '{cat_stats['most_common']}' ({cat_stats['most_common_count']:,} times)")
        
        # Display first few rows
        print("\n👀 PREVIEW (First 5 rows)")
        print("-" * 70)
        print(df_clean.head())
        
        print("\n" + "=" * 70)
        print("✅ Example complete! DataUnderstandingAgent is working correctly.")
        print("=" * 70)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
