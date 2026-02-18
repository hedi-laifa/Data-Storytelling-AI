"""
Example: AnalysisPipeline - Simplified Pipeline Interface

This example demonstrates the simplified AnalysisPipeline class for
running data analysis workflows with a clean, simple API.

Usage:
    python example_pipeline.py
"""

from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

from pipeline import AnalysisPipeline, PipelineBuilder, create_pipeline


def create_sample_data():
    """Create sample datasets for testing."""
    data_dir = Path('data')
    data_dir.mkdir(exist_ok=True)
    
    # Dataset 1: Sales data
    np.random.seed(42)
    n = 200
    
    sales_data = pd.DataFrame({
        'date': pd.date_range('2024-01-01', periods=n, freq='D'),
        'revenue': np.random.normal(5000, 1000, n),
        'costs': np.random.normal(3000, 500, n),
        'customers': np.random.poisson(50, n),
        'region': np.random.choice(['North', 'South', 'East', 'West'], n),
        'product': np.random.choice(['A', 'B', 'C'], n)
    })
    sales_data['profit'] = sales_data['revenue'] - sales_data['costs']
    
    sales_path = data_dir / 'sample_sales.csv'
    sales_data.to_csv(sales_path, index=False)
    
    # Dataset 2: Customer data
    customer_data = pd.DataFrame({
        'customer_id': range(1, 101),
        'age': np.random.randint(18, 80, 100),
        'income': np.random.normal(50000, 15000, 100),
        'satisfaction': np.random.uniform(1, 5, 100),
        'purchases': np.random.poisson(10, 100)
    })
    
    customer_path = data_dir / 'sample_customers.csv'
    customer_data.to_csv(customer_path, index=False)
    
    return sales_path, customer_path


def example_basic_usage():
    """Example 1: Basic pipeline usage."""
    print("=" * 70)
    print("EXAMPLE 1: Basic Pipeline Usage")
    print("=" * 70)
    print()
    
    # Create sample data
    sales_path, _ = create_sample_data()
    
    # Create pipeline
    pipeline = AnalysisPipeline(
        output_dir='pipeline_output',
        enable_visualizations=True,
        enable_narratives=True
    )
    
    print(f"Pipeline: {pipeline}")
    print()
    
    # Execute pipeline
    print("Executing pipeline...")
    try:
        report_path = pipeline.execute(str(sales_path))
        
        print()
        print(f"✅ Success!")
        print(f"Report generated: {report_path}")
        print()
        
        # Show statistics
        stats = pipeline.get_statistics()
        print("Pipeline Statistics:")
        print(f"  Total executions: {stats['total_executions']}")
        print(f"  Successful: {stats['successful']}")
        print(f"  Failed: {stats['failed']}")
        print(f"  Success rate: {stats['success_rate']:.1%}")
        print(f"  Average time: {stats['average_time']:.2f}s")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def example_quick_mode():
    """Example 2: Quick mode (analysis only)."""
    print("\n" + "=" * 70)
    print("EXAMPLE 2: Quick Mode (No Viz/Narrative)")
    print("=" * 70)
    print()
    
    # Create sample data
    sales_path, _ = create_sample_data()
    
    # Use convenience function for quick mode
    pipeline = create_pipeline('pipeline_output', quick_mode=True)
    
    print(f"Pipeline: {pipeline}")
    print("Mode: Quick (visualizations and narratives disabled)")
    print()
    
    try:
        report_path = pipeline.execute(str(sales_path))
        print(f"✅ Quick analysis complete: {report_path}")
        
        stats = pipeline.get_statistics()
        print(f"Execution time: {stats['average_time']:.2f}s")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def example_builder_pattern():
    """Example 3: Using PipelineBuilder."""
    print("\n" + "=" * 70)
    print("EXAMPLE 3: Pipeline Builder Pattern")
    print("=" * 70)
    print()
    
    # Create sample data
    sales_path, _ = create_sample_data()
    
    # Build pipeline with fluent interface
    pipeline = (PipelineBuilder()
        .with_output_dir('custom_output')
        .with_visualizations()
        .without_narratives()  # Skip narratives for speed
        .with_missing_value_strategy('median')
        .build())
    
    print(f"Pipeline: {pipeline}")
    print()
    
    try:
        report_path = pipeline.execute(str(sales_path))
        print(f"✅ Analysis complete: {report_path}")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def example_batch_processing():
    """Example 4: Batch processing multiple files."""
    print("\n" + "=" * 70)
    print("EXAMPLE 4: Batch Processing")
    print("=" * 70)
    print()
    
    # Create sample data
    sales_path, customer_path = create_sample_data()
    
    # Create pipeline
    pipeline = create_pipeline('batch_output', quick_mode=True)
    
    # Process multiple files
    files = [str(sales_path), str(customer_path)]
    
    print(f"Processing {len(files)} files...")
    print()
    
    try:
        results = pipeline.execute_batch(files)
        
        print()
        print("Batch Results:")
        print(f"  Total: {results['total']}")
        print(f"  Successful: {results['successful']}")
        print(f"  Failed: {results['failed']}")
        print(f"  Total time: {results['total_time']:.2f}s")
        print(f"  Average time: {results['average_time']:.2f}s/file")
        print()
        
        if results['reports']:
            print("Generated Reports:")
            for i, report in enumerate(results['reports'], 1):
                print(f"  {i}. {report}")
        
        if results['errors']:
            print("\nErrors:")
            for error in results['errors']:
                print(f"  - {error['file']}: {error['error']}")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def example_custom_configuration():
    """Example 5: Custom configuration."""
    print("\n" + "=" * 70)
    print("EXAMPLE 5: Custom Configuration")
    print("=" * 70)
    print()
    
    # Create sample data
    sales_path, _ = create_sample_data()
    
    # Create pipeline with custom settings
    pipeline = AnalysisPipeline(
        output_dir='custom_reports',
        enable_visualizations=True,
        enable_narratives=False,  # No OpenAI API key needed
        missing_value_strategy='mean'  # Fill missing with mean
    )
    
    print("Pipeline Configuration:")
    print(f"  Output: {pipeline.output_dir}")
    print(f"  Visualizations: {pipeline.enable_visualizations}")
    print(f"  Narratives: {pipeline.enable_narratives}")
    print(f"  Missing strategy: {pipeline.missing_value_strategy}")
    print()
    
    try:
        report_path = pipeline.execute(str(sales_path))
        print(f"✅ Custom analysis complete: {report_path}")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def example_error_handling():
    """Example 6: Error handling."""
    print("\n" + "=" * 70)
    print("EXAMPLE 6: Error Handling")
    print("=" * 70)
    print()
    
    pipeline = create_pipeline('pipeline_output', quick_mode=True)
    
    # Test 1: Non-existent file
    print("Test 1: Non-existent file")
    try:
        pipeline.execute('data/nonexistent.csv')
    except FileNotFoundError as e:
        print(f"  ✓ Caught expected error: {e}")
    
    # Test 2: Invalid file type
    print("\nTest 2: Invalid file type")
    try:
        pipeline.execute('README.md')
    except ValueError as e:
        print(f"  ✓ Caught expected error: {e}")
    
    # Test 3: Empty path
    print("\nTest 3: Empty path")
    try:
        pipeline.execute('')
    except ValueError as e:
        print(f"  ✓ Caught expected error: {e}")
    
    # Show statistics
    print("\nPipeline Statistics:")
    stats = pipeline.get_statistics()
    print(f"  Total attempts: {stats['total_executions']}")
    print(f"  Failed: {stats['failed']}")


def example_statistics_tracking():
    """Example 7: Statistics tracking."""
    print("\n" + "=" * 70)
    print("EXAMPLE 7: Statistics Tracking")
    print("=" * 70)
    print()
    
    # Create sample data
    sales_path, customer_path = create_sample_data()
    
    pipeline = create_pipeline('pipeline_output', quick_mode=True)
    
    # Execute multiple times
    files = [sales_path, customer_path, sales_path]  # Process sales twice
    
    for i, file_path in enumerate(files, 1):
        print(f"\nExecution {i}:")
        try:
            report = pipeline.execute(str(file_path))
            print(f"  ✓ Success: {report.name}")
        except Exception as e:
            print(f"  ✗ Failed: {e}")
    
    # Show cumulative statistics
    print("\n" + "-" * 70)
    print("Cumulative Statistics:")
    print("-" * 70)
    
    stats = pipeline.get_statistics()
    print(f"Total executions: {stats['total_executions']}")
    print(f"Successful: {stats['successful']} ({stats['success_rate']:.1%})")
    print(f"Failed: {stats['failed']}")
    print(f"Total time: {stats['total_time']:.2f}s")
    print(f"Average time: {stats['average_time']:.2f}s/execution")
    
    # Reset statistics
    print("\nResetting statistics...")
    pipeline.reset_statistics()
    
    stats = pipeline.get_statistics()
    print(f"After reset - Total executions: {stats['total_executions']}")


def main():
    """Run all examples."""
    print("\n")
    print("╔═══════════════════════════════════════════════════════════════════╗")
    print("║           ANALYSIS PIPELINE - EXAMPLES & DEMONSTRATIONS          ║")
    print("╚═══════════════════════════════════════════════════════════════════╝")
    print()
    
    print("This script demonstrates the AnalysisPipeline class - a simplified")
    print("interface for running the complete data analysis workflow.")
    print()
    
    try:
        # Run examples
        example_basic_usage()
        example_quick_mode()
        example_builder_pattern()
        example_batch_processing()
        example_custom_configuration()
        example_error_handling()
        example_statistics_tracking()
        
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
    print("Key Features Demonstrated:")
    print("  ✓ Simple API: pipeline.execute(file_path)")
    print("  ✓ Batch processing: execute_batch(files)")
    print("  ✓ Builder pattern: PipelineBuilder()")
    print("  ✓ Quick mode: create_pipeline(quick_mode=True)")
    print("  ✓ Statistics tracking: get_statistics()")
    print("  ✓ Error handling and validation")
    print()
    print("📖 Documentation:")
    print("   - pipeline.py - Implementation")
    print("   - docs/ORCHESTRATOR_AGENT.md - Underlying orchestrator")
    print("   - README.md - System overview")
    print()


if __name__ == '__main__':
    main()
