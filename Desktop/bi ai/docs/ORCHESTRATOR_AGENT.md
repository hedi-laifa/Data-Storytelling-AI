# OrchestratorAgent Documentation

## Overview

The **OrchestratorAgent** is the master coordinator that manages the complete autonomous data storytelling pipeline. It orchestrates the execution of all four specialized agents and handles the data flow between them.

### Pipeline Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                    OrchestratorAgent                         │
│                  (Pipeline Coordinator)                      │
└────────────┬─────────────────────────────────────────────────┘
             │
             ├─► [Stage 1] DataUnderstandingAgent
             │   • Load CSV/Excel files
             │   • Clean and preprocess data
             │   • Generate quality metrics
             │   ↓ Output: Clean DataFrame + Metadata + Statistics
             │
             ├─► [Stage 2] InsightAgent
             │   • Statistical analysis
             │   • Correlation detection
             │   • Trend identification
             │   • Outlier detection
             │   ↓ Output: Ranked Insights + Patterns
             │
             ├─► [Stage 3] VisualizationAgent (Optional)
             │   • Generate correlation heatmaps
             │   • Create distribution plots
             │   • Build trend charts
             │   ↓ Output: PNG/HTML Charts
             │
             └─► [Stage 4] NarrativeAgent (Optional)
                 • AI-powered report generation
                 • 6-section structured reports
                 • Markdown + PDF export
                 ↓ Output: Professional Reports
```

---

## Key Features

✅ **Complete Pipeline Management**: Handles all 4 agents automatically  
✅ **Validation at Every Stage**: Validates outputs between agent transitions  
✅ **Comprehensive Logging**: Detailed logs for every pipeline step  
✅ **Graceful Error Handling**: Continues execution when possible  
✅ **Flexible Configuration**: Enable/disable specific stages  
✅ **Production Ready**: Full error recovery and status reporting  

---

## Installation

No additional dependencies beyond the base system:

```bash
pip install -r requirements.txt
```

Requirements:
- All base agent dependencies (pandas, numpy, scipy, scikit-learn)
- Visualization dependencies (matplotlib, seaborn, plotly) - if using visualizations
- Narrative dependencies (openai, reportlab) - if using AI narratives

---

## Quick Start

### Basic Usage (All Stages)

```python
from agents.orchestrator_agent import OrchestratorAgent

# Initialize orchestrator
orchestrator = OrchestratorAgent(
    output_dir='output',
    enable_visualizations=True,
    enable_narratives=True
)

# Run complete pipeline
result = orchestrator.run_pipeline('data/sales.csv')

# Access results
print(f"Status: {result['status']}")
print(f"Dataset: {result['metadata']['name']}")
print(f"Insights: {len(result['insights']['ranked_insights'])}")
print(f"Charts: {len(result['visualizations'])}")
print(f"Report: {result['reports']['markdown']}")
```

### Analysis Only (No Viz/Narrative)

Perfect for quick data exploration without OpenAI API key:

```python
# Initialize with minimal features
orchestrator = OrchestratorAgent(
    output_dir='output',
    enable_visualizations=False,
    enable_narratives=False
)

result = orchestrator.run_pipeline('data/mydata.csv')

# Access cleaned data and insights
df = result['dataframe']
insights = result['insights']
stats = result['statistics']
```

---

## Configuration Options

### Constructor Parameters

```python
OrchestratorAgent(
    output_dir=None,              # Base output directory
    charts_dir=None,              # Charts directory (overrides output_dir/charts)
    reports_dir=None,             # Reports directory (overrides output_dir/reports)
    missing_value_strategy='auto', # How to handle missing values
    enable_visualizations=True,    # Generate charts (Stage 3)
    enable_narratives=True,        # Generate reports (Stage 4)
    openai_api_key=None           # OpenAI API key (for narratives)
)
```

### Parameters Explained

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `output_dir` | str\|None | None | Base directory for all outputs |
| `charts_dir` | str\|None | None | Custom charts directory |
| `reports_dir` | str\|None | None | Custom reports directory |
| `missing_value_strategy` | str | 'auto' | Strategy for missing values: 'auto', 'mean', 'median', 'mode', 'drop' |
| `enable_visualizations` | bool | True | Whether to run Stage 3 (VisualizationAgent) |
| `enable_narratives` | bool | True | Whether to run Stage 4 (NarrativeAgent) |
| `openai_api_key` | str\|None | None | OpenAI API key. If None, loads from .env |

---

## Output Structure

### Return Value

The `run_pipeline()` method returns a comprehensive dictionary:

```python
{
    'status': 'success',              # 'success' or 'failed'
    'dataset_path': Path,             # Path to original file
    'dataframe': pd.DataFrame,        # Cleaned data
    'metadata': {                     # Dataset metadata
        'name': 'sales_data',
        'rows': 1000,
        'columns': 12,
        'quality_score': 0.92,
        'column_names': [...],
        ...
    },
    'statistics': {                   # Statistical summary
        'basic': {...},
        'data_quality': {...},
        'processing_summary': {...}
    },
    'insights': {                     # Analysis results
        'ranked_insights': [...],
        'summary': {...},
        'correlations': {...},
        'trends': {...},
        'outliers': {...},
        'patterns': {...}
    },
    'visualizations': [Path, ...],    # List of chart files (or None)
    'reports': {                      # Report files (or None)
        'markdown': Path,
        'pdf': Path
    },
    'execution_time': 45.2,           # Seconds
    'errors': [],                     # List of non-critical errors
    'timestamp': '2024-02-18T...'     # ISO format timestamp
}
```

---

## Usage Examples

### Example 1: Complete Pipeline with All Features

```python
from agents.orchestrator_agent import OrchestratorAgent
from pathlib import Path

# Setup
orchestrator = OrchestratorAgent(
    output_dir='pipeline_output',
    enable_visualizations=True,
    enable_narratives=True
)

# Run
result = orchestrator.run_pipeline('data/sales.csv')

# Results
print(f"✓ Analysis complete in {result['execution_time']:.1f}s")
print(f"✓ Quality Score: {result['metadata']['quality_score']:.0%}")
print(f"✓ Insights: {len(result['insights']['ranked_insights'])}")
print(f"✓ Charts: {len(result['visualizations'])}")
print(f"✓ Report: {result['reports']['markdown']}")

# Access top insights
for insight in result['insights']['ranked_insights'][:5]:
    print(f"  • {insight['description']} (importance: {insight['importance']:.2f})")
```

### Example 2: Custom Directory Structure

```python
# Organize outputs by date
from datetime import datetime

date_str = datetime.now().strftime('%Y%m%d')

orchestrator = OrchestratorAgent(
    charts_dir=f'outputs/{date_str}/charts',
    reports_dir=f'outputs/{date_str}/reports',
    enable_visualizations=True,
    enable_narratives=True
)

result = orchestrator.run_pipeline('data/quarterly_sales.csv')
```

### Example 3: Batch Processing Multiple Files

```python
import glob
from pathlib import Path

orchestrator = OrchestratorAgent(
    output_dir='batch_output',
    enable_visualizations=True,
    enable_narratives=False  # Skip for speed
)

# Process all CSV files
csv_files = glob.glob('data/*.csv')

results = []
for csv_file in csv_files:
    print(f"\nProcessing: {csv_file}")
    try:
        result = orchestrator.run_pipeline(csv_file)
        results.append({
            'file': csv_file,
            'status': 'success',
            'insights': len(result['insights']['ranked_insights'])
        })
    except Exception as e:
        results.append({
            'file': csv_file,
            'status': 'failed',
            'error': str(e)
        })

# Summary
print(f"\nProcessed {len(results)} files")
print(f"Successful: {sum(1 for r in results if r['status'] == 'success')}")
```

### Example 4: Integration with Existing Workflow

```python
# Part of a larger data pipeline
def analyze_and_report(data_path: str) -> dict:
    """Analyze data and generate reports."""
    
    orchestrator = OrchestratorAgent(
        output_dir='reports',
        missing_value_strategy='median',
        enable_visualizations=True,
        enable_narratives=True
    )
    
    result = orchestrator.run_pipeline(data_path)
    
    # Extract key metrics
    return {
        'quality': result['metadata']['quality_score'],
        'insights': result['insights']['ranked_insights'][:10],
        'report_path': str(result['reports']['markdown']),
        'execution_time': result['execution_time']
    }

# Use in workflow
summary = analyze_and_report('data/monthly_data.csv')
print(f"Quality: {summary['quality']:.0%}")
print(f"Report: {summary['report_path']}")
```

---

## Pipeline Stages

### Stage 1: Data Understanding

**Agent**: DataUnderstandingAgent  
**Input**: File path (CSV/Excel)  
**Output**: Clean DataFrame + Metadata + Statistics

**What it does**:
- Loads data from file
- Validates file format
- Removes duplicates
- Handles missing values
- Detects column types
- Generates quality metrics

**Validation**: Checks for non-empty DataFrame, valid metadata structure

---

### Stage 2: Insight Extraction

**Agent**: InsightAgent  
**Input**: Clean DataFrame + Metadata  
**Output**: Ranked Insights + Patterns + Statistics

**What it does**:
- Statistical analysis (mean, median, std, etc.)
- Correlation detection (Pearson, Spearman)
- Trend identification (linear regression, time series)
- Outlier detection (IQR, Z-score)
- Pattern discovery (distributions, categories)
- Insight ranking by importance

**Validation**: Checks for required insight keys and structure

---

### Stage 3: Visualization (Optional)

**Agent**: VisualizationAgent  
**Input**: DataFrame + Insights + Metadata  
**Output**: List of chart files (PNG/HTML)

**What it does**:
- Correlation heatmaps
- Distribution histograms
- Box plots (outliers)
- Bar charts (categories)
- Time series (trends)
- Interactive HTML charts

**Validation**: Checks that visualization files were created

**Skip if**: `enable_visualizations=False`

---

### Stage 4: Narrative Generation (Optional)

**Agent**: NarrativeAgent  
**Input**: DataFrame + Insights + Visualizations + Metadata + Statistics  
**Output**: Report files (Markdown + PDF)

**What it does**:
- AI-powered text generation (via OpenAI)
- 6-section reports:
  1. Introduction
  2. Data Overview
  3. Key Insights
  4. Visualization Analysis
  5. Conclusion
  6. Recommendations
- Markdown export
- PDF generation

**Validation**: Checks that Markdown report was created

**Skip if**: `enable_narratives=False`

---

## Error Handling

### Validation Errors

The orchestrator validates outputs between each stage:

```python
# Stage 1 validation
if dataframe is None:
    raise AgentException("DataFrame is None")

# Stage 2 validation
if 'ranked_insights' not in insights:
    raise AgentException("Missing insights structure")

# Stage 3 validation
if not isinstance(visualizations, list):
    raise AgentException("Invalid visualizations format")

# Stage 4 validation
if 'markdown' not in reports:
    raise AgentException("Missing Markdown report")
```

### Graceful Degradation

**Visualization Failure**: Pipeline continues without charts  
**Narrative Failure**: Pipeline continues without reports  
**Critical Failures**: Stages 1-2 errors abort pipeline

### Error Recovery Example

```python
try:
    result = orchestrator.run_pipeline('data/sales.csv')
    
    if result['errors']:
        print("⚠️  Pipeline completed with warnings:")
        for error in result['errors']:
            print(f"  - {error}")
    
except AgentException as e:
    print(f"❌ Pipeline failed: {e}")
    print(f"   Agent: {e.agent_name}")
    if e.original_exception:
        print(f"   Cause: {e.original_exception}")
```

---

## Logging

The orchestrator provides detailed logging at each stage:

### Log Output Example

```
======================================================================
🚀 AUTONOMOUS DATA STORYTELLING PIPELINE
======================================================================
Dataset: sales_data.csv
Started: 2024-02-18 14:30:00

┌─────────────────────────────────────────────────────────────┐
│ [STAGE 1/4] DATA UNDERSTANDING                              │
└─────────────────────────────────────────────────────────────┘
✓ Data loaded: 1,000 rows × 12 columns
✓ Quality score: 0.92
✓ Missing values: 2.3%

┌─────────────────────────────────────────────────────────────┐
│ [STAGE 2/4] INSIGHT EXTRACTION                              │
└─────────────────────────────────────────────────────────────┘
✓ Insights extracted: 15
✓ Significant correlations: 8
✓ Trends detected: 3

┌─────────────────────────────────────────────────────────────┐
│ [STAGE 3/4] VISUALIZATION GENERATION                        │
└─────────────────────────────────────────────────────────────┘
✓ Charts generated: 5
  1. correlation_heatmap_20240218_143052.png
  2. distributions_20240218_143052.png
  3. boxplots_20240218_143053.png
  ...

┌─────────────────────────────────────────────────────────────┐
│ [STAGE 4/4] NARRATIVE REPORT GENERATION                     │
└─────────────────────────────────────────────────────────────┘
✓ Report generated: sales_data_report_20240218_143102.md
✓ PDF generated: sales_data_report_20240218_143102.pdf

======================================================================
✅ PIPELINE COMPLETED SUCCESSFULLY
======================================================================
Dataset: sales_data.csv
Rows: 1,000 | Columns: 12
Insights: 15 | Charts: 5
Execution time: 45.23 seconds
📄 Report: reports/sales_data_report_20240218_143102.md
📊 Charts: charts/
======================================================================
```

---

## Pipeline Status

Get comprehensive pipeline information:

```python
status = orchestrator.get_pipeline_status()

print(status)
# {
#     'orchestrator': {
#         'name': 'OrchestratorAgent',
#         'version': '2.0',
#         'agents_count': 4
#     },
#     'agents': {
#         'data_understanding': 'DataUnderstandingAgent(name=...)',
#         'insight': 'InsightAgent(name=...)',
#         'visualization': 'VisualizationAgent(...)',
#         'narrative': 'NarrativeAgent(...)'
#     },
#     'configuration': {
#         'charts_dir': 'charts',
#         'reports_dir': 'reports',
#         'visualizations_enabled': True,
#         'narratives_enabled': True
#     },
#     'capabilities': {
#         'supported_formats': ['CSV', 'Excel'],
#         'analysis_features': [...],
#         'visualization_types': [...],
#         'report_formats': ['Markdown', 'PDF']
#     }
# }
```

---

## Best Practices

### 1. Directory Management

```python
# Use timestamped directories for archival
from datetime import datetime

timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
orchestrator = OrchestratorAgent(
    output_dir=f'analysis_{timestamp}'
)
```

### 2. Error Logging

```python
import logging

logging.basicConfig(level=logging.INFO)

try:
    result = orchestrator.run_pipeline('data.csv')
except AgentException as e:
    logging.error(f"Pipeline failed: {e}")
    # Handle error
```

### 3. Resource Management

```python
# For large datasets, disable features you don't need
orchestrator = OrchestratorAgent(
    enable_visualizations=False,  # Saves time
    enable_narratives=False        # No API calls
)
```

### 4. Batch Processing

```python
# Use separate orchestrators for parallel processing
from concurrent.futures import ThreadPoolExecutor

def process_file(file_path):
    orch = OrchestratorAgent(output_dir=f'output/{file_path.stem}')
    return orch.run_pipeline(str(file_path))

with ThreadPoolExecutor(max_workers=4) as executor:
    results = executor.map(process_file, csv_files)
```

---

## Troubleshooting

### Issue: "Module not found: agents.data_understanding"

**Solution**: Ensure all agent files exist:
- `agents/data_understanding.py`
- `agents/insight_agent.py`
- `agents/visualization_agent.py`
- `agents/narrative_agent.py`

### Issue: "Pipeline failed at Stage 1"

**Possible causes**:
- File not found
- Unsupported file format
- Corrupted data
- Insufficient permissions

**Solution**: Check file path and format, verify data integrity

### Issue: "Pipeline failed at Stage 4" (Narrative)

**Possible causes**:
- No OpenAI API key
- Invalid API key
- Rate limit exceeded

**Solution**: 
1. Check `.env` file exists with `OPENAI_API_KEY=...`
2. Verify API key is valid
3. Disable narratives if not needed: `enable_narratives=False`

### Issue: Pipeline very slow

**Solutions**:
- Disable visualizations: `enable_visualizations=False`
- Disable narratives: `enable_narratives=False`
- Use smaller dataset for testing
- Switch to GPT-3.5-turbo (faster than GPT-4)

---

## Performance

### Typical Execution Times

| Dataset Size | Stage 1 | Stage 2 | Stage 3 | Stage 4 | Total |
|--------------|---------|---------|---------|---------|-------|
| 1K rows | 0.5s | 2s | 5s | 20s | ~27s |
| 10K rows | 1s | 5s | 8s | 20s | ~34s |
| 100K rows | 5s | 15s | 12s | 25s | ~57s |

*Stage 4 time assumes GPT-3.5-turbo. GPT-4 is 2-3x slower.*

---

## API Reference

### OrchestratorAgent Class

#### Methods

##### `__init__(**kwargs)`
Initialize the orchestrator with configuration.

##### `run_pipeline(file_path: str) -> Dict[str, Any]`
Execute the complete pipeline.

**Parameters**:
- `file_path`: Path to CSV/Excel file

**Returns**: Complete results dictionary

##### `execute(input_data: str) -> Dict[str, Any]`
Wrapper around `run_pipeline()` for BaseAgent compatibility.

##### `get_pipeline_status() -> Dict[str, Any]`
Get comprehensive pipeline status information.

##### `validate_input(input_data: str) -> None`
Validate input file path.

---

## See Also

- [DataUnderstandingAgent Documentation](DATA_UNDERSTANDING_AGENT.md)
- [InsightAgent Documentation](INSIGHT_AGENT.md)
- [VisualizationAgent Documentation](VISUALIZATION_AGENT.md)
- [NarrativeAgent Documentation](NARRATIVE_AGENT.md)
- [Complete System README](../README.md)

---

## License

MIT License - See LICENSE file for details.
