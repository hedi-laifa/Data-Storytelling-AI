# AnalysisPipeline - Quick Start Guide

## Overview

**AnalysisPipeline** is a simplified, user-friendly interface for the autonomous data storytelling system. It provides a clean API for running complete data analysis workflows.

## Why Use AnalysisPipeline?

✨ **Simplest API**: Just call `pipeline.execute(file_path)` 
📦 **All-in-one**: Handles all 4 agents automatically  
⚡ **Quick mode**: Skip visualizations/narratives for speed  
📊 **Batch processing**: Process multiple files at once  
📈 **Statistics**: Automatic execution tracking  
🔧 **Flexible**: Builder pattern for custom configuration  

## Installation

```bash
pip install -r requirements.txt
```

## Basic Usage

### 1. Simplest Execution

```python
from pipeline import AnalysisPipeline

# Create pipeline
pipeline = AnalysisPipeline(output_dir='reports')

# Execute complete analysis
report = pipeline.execute('data/sales.csv')

print(f"✅ Report: {report}")
```

**That's it!** This automatically:
- Loads and cleans the data
- Extracts insights
- Generates visualizations
- Creates AI-powered narrative report

### 2. Quick Mode (Fast Analysis)

Skip visualizations and narratives for speed:

```python
from pipeline import create_pipeline

# Quick mode disables viz and narrative
pipeline = create_pipeline('reports', quick_mode=True)
report = pipeline.execute('data/sales.csv')
```

Use this when:
- You only need statistical insights
- Testing on large datasets
- No OpenAI API key available

### 3. Batch Processing

Process multiple files at once:

```python
from pipeline import AnalysisPipeline

pipeline = AnalysisPipeline(output_dir='batch_reports')

files = ['data/sales.csv', 'data/revenue.csv', 'data/customers.csv']
results = pipeline.execute_batch(files)

print(f"Processed: {results['successful']}/{results['total']} files")
print(f"Average time: {results['average_time']:.2f}s/file")

# Access individual reports
for report in results['reports']:
    print(f"  - {report}")

# Check errors
if results['errors']:
    for error in results['errors']:
        print(f"  ✗ {error['file']}: {error['error']}")
```

### 4. Builder Pattern

Fluent interface for custom configuration:

```python
from pipeline import PipelineBuilder

pipeline = (PipelineBuilder()
    .with_output_dir('custom_reports')
    .with_visualizations()          # Enable charts
    .without_narratives()            # Disable AI reports (no API key needed)
    .with_missing_value_strategy('median')
    .build())

report = pipeline.execute('data/sales.csv')
```

### 5. Track Statistics

Monitor pipeline performance:

```python
from pipeline import AnalysisPipeline

pipeline = AnalysisPipeline(output_dir='reports')

# Execute multiple times
pipeline.execute('data/sales.csv')
pipeline.execute('data/revenue.csv')
pipeline.execute('data/customers.csv')

# Get statistics
stats = pipeline.get_statistics()

print(f"Total executions: {stats['total_executions']}")
print(f"Successful: {stats['successful']}")
print(f"Failed: {stats['failed']}")
print(f"Success rate: {stats['success_rate']:.1%}")
print(f"Total time: {stats['total_time']:.2f}s")
print(f"Average time: {stats['average_time']:.2f}s")

# Reset statistics
pipeline.reset_statistics()
```

## Configuration Options

### Constructor Parameters

```python
AnalysisPipeline(
    output_dir=None,              # Output directory (default: current dir)
    enable_visualizations=True,    # Generate charts (default: True)
    enable_narratives=True,        # Generate AI reports (default: True)
    openai_api_key=None,          # API key (default: from .env)
    missing_value_strategy='auto' # 'auto', 'mean', 'median', 'mode', 'drop'
)
```

### Examples

**No visualizations (faster)**:
```python
pipeline = AnalysisPipeline(
    output_dir='reports',
    enable_visualizations=False
)
```

**Analysis only (no viz, no narrative)**:
```python
pipeline = AnalysisPipeline(
    output_dir='reports',
    enable_visualizations=False,
    enable_narratives=False
)
```

**Custom missing value strategy**:
```python
pipeline = AnalysisPipeline(
    output_dir='reports',
    missing_value_strategy='median'  # Use median for missing values
)
```

**Custom API key**:
```python
pipeline = AnalysisPipeline(
    output_dir='reports',
    openai_api_key='sk-your-key-here'
)
```

## API Reference

### AnalysisPipeline

#### Methods

**`execute(file_path: str) -> Path`**

Execute complete analysis pipeline on a single dataset.

- **Args**: `file_path` - Path to CSV/Excel file
- **Returns**: Path to generated report (Markdown)
- **Raises**: `ValueError`, `FileNotFoundError`, `AgentException`

**`execute_batch(file_paths: list) -> Dict`**

Execute pipeline on multiple datasets.

- **Args**: `file_paths` - List of file paths
- **Returns**: Dictionary with results:
  ```python
  {
      'total': int,
      'successful': int,
      'failed': int,
      'reports': List[Path],
      'errors': List[Dict],
      'total_time': float,
      'average_time': float
  }
  ```

**`get_statistics() -> Dict`**

Get pipeline execution statistics.

- **Returns**: Dictionary with stats:
  ```python
  {
      'total_executions': int,
      'successful': int,
      'failed': int,
      'success_rate': float,
      'total_time': float,
      'average_time': float
  }
  ```

**`reset_statistics() -> None`**

Reset execution statistics to zero.

### PipelineBuilder

Fluent builder for creating pipelines.

#### Methods

- `with_output_dir(dir: str) -> PipelineBuilder`
- `with_visualizations() -> PipelineBuilder`
- `without_visualizations() -> PipelineBuilder`
- `with_narratives() -> PipelineBuilder`
- `without_narratives() -> PipelineBuilder`
- `with_openai_key(key: str) -> PipelineBuilder`
- `with_missing_value_strategy(strategy: str) -> PipelineBuilder`
- `build() -> AnalysisPipeline`

### Convenience Functions

**`create_pipeline(output_dir=None, quick_mode=False) -> AnalysisPipeline`**

Create pipeline with sensible defaults.

- **Args**:
  - `output_dir` - Output directory
  - `quick_mode` - If True, disable viz/narratives
- **Returns**: Configured AnalysisPipeline

## Examples

See [example_pipeline.py](../example_pipeline.py) for complete working examples:

1. Basic pipeline usage
2. Quick mode (analysis only)
3. Builder pattern
4. Batch processing
5. Custom configuration
6. Error handling
7. Statistics tracking

## Error Handling

The pipeline validates inputs and provides clear error messages:

```python
from pipeline import AnalysisPipeline

pipeline = AnalysisPipeline(output_dir='reports')

try:
    report = pipeline.execute('data/sales.csv')
    print(f"✅ Success: {report}")
except FileNotFoundError as e:
    print(f"❌ File not found: {e}")
except ValueError as e:
    print(f"❌ Invalid input: {e}")
except Exception as e:
    print(f"❌ Error: {e}")
```

**Common Errors**:

| Error | Cause | Solution |
|-------|-------|----------|
| `FileNotFoundError` | File doesn't exist | Check file path |
| `ValueError` | Invalid file format | Use CSV/Excel files |
| `AgentException` | Pipeline execution failed | Check logs for details |

## Comparison with OrchestratorAgent

| Feature | AnalysisPipeline | OrchestratorAgent |
|---------|-----------------|-------------------|
| API Simplicity | ⭐⭐⭐⭐⭐ Very simple | ⭐⭐⭐ Moderate |
| Return Type | Path (report) | Dict (full results) |
| Statistics Tracking | ✅ Built-in | ❌ Manual |
| Batch Processing | ✅ Built-in | ❌ Manual loop |
| Builder Pattern | ✅ Yes | ❌ No |
| Access to Raw Results | ❌ Limited | ✅ Full access |
| Use Case | Quick analysis | Advanced integration |

**When to use AnalysisPipeline**:
- Quick data analysis
- Batch processing
- Simple scripts
- Minimal code

**When to use OrchestratorAgent**:
- Need raw results
- Custom post-processing
- Advanced workflows
- Fine-grained control

## Performance

Typical execution times (500-row dataset):

| Configuration | Time |
|--------------|------|
| Analysis only (quick mode) | ~2-5s |
| With visualizations | ~5-10s |
| Full pipeline (with narrative) | ~10-20s |

Factors affecting performance:
- Dataset size
- Number of columns
- OpenAI API latency
- Visualization complexity

## Tips & Best Practices

### 1. Start with Quick Mode

Test your data first with quick mode:

```python
pipeline = create_pipeline('test_output', quick_mode=True)
report = pipeline.execute('data.csv')
# Review results before running full pipeline
```

### 2. Use Batch Processing Wisely

For many files, use batch processing with quick mode:

```python
pipeline = create_pipeline('batch_output', quick_mode=True)
results = pipeline.execute_batch(file_list)
# Then run full pipeline on selected files
```

### 3. Track Statistics

Monitor pipeline performance over time:

```python
pipeline = AnalysisPipeline(output_dir='reports')

# Process multiple datasets
for file in dataset_files:
    try:
        pipeline.execute(file)
    except Exception as e:
        print(f"Failed: {file} - {e}")

# Review statistics
stats = pipeline.get_statistics()
print(f"Success rate: {stats['success_rate']:.1%}")
```

### 4. Handle Errors Gracefully

Always use try-except for production code:

```python
pipeline = AnalysisPipeline(output_dir='reports')

for file in files:
    try:
        report = pipeline.execute(file)
        print(f"✓ {file} -> {report}")
    except Exception as e:
        print(f"✗ {file}: {e}")
        # Log error, send notification, etc.
```

## Troubleshooting

**Issue**: "No module named 'openai'"
- **Solution**: Run `pip install openai>=1.0.0`

**Issue**: "Invalid API key"
- **Solution**: Check `.env` file or pass `openai_api_key` parameter

**Issue**: Pipeline very slow
- **Solution**: Use quick mode or disable narratives

**Issue**: Large datasets crash
- **Solution**: Pre-filter data or increase system memory

## Next Steps

1. **Try Examples**: Run `python example_pipeline.py`
2. **Read Documentation**: See [ORCHESTRATOR_AGENT.md](ORCHESTRATOR_AGENT.md) for underlying implementation
3. **Explore Agents**: Check individual agent docs for details
4. **Customize**: Use builder pattern for custom configuration

## Related Documentation

- [OrchestratorAgent](ORCHESTRATOR_AGENT.md) - Underlying pipeline coordinator
- [DataUnderstandingAgent](DATA_UNDERSTANDING_AGENT.md) - Data preprocessing
- [InsightAgent](INSIGHT_AGENT.md) - Statistical analysis
- [VisualizationAgent](VISUALIZATION_AGENT.md) - Chart generation
- [NarrativeAgent](NARRATIVE_AGENT.md) - Report writing

---

**AnalysisPipeline** - The simplest way to turn data into insights! 🚀
