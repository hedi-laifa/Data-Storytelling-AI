# DataUnderstandingAgent - Documentation

## Overview

The `DataUnderstandingAgent` is a specialized agent responsible for loading, validating, cleaning, and understanding datasets. It performs comprehensive data quality checks and preprocessing to prepare data for analysis.

## Features

### 🔍 Core Capabilities

1. **Data Loading**
   - CSV files (multiple encodings supported)
   - Excel files (.xlsx, .xls)
   - JSON files
   - Parquet files
   - Automatic encoding detection
   - Robust error handling

2. **Data Validation**
   - Empty dataset detection
   - Column validation
   - Duplicate column name handling
   - Unnamed column detection

3. **Data Cleaning**
   - Duplicate row removal
   - Missing value handling (auto/drop/fill/keep)
   - Column name normalization
   - Data type optimization

4. **Column Type Detection**
   - Continuous numeric
   - Categorical numeric
   - Boolean
   - Datetime
   - Categorical (low/medium/high cardinality)
   - Text

5. **Statistics Generation**
   - Descriptive statistics
   - Type distribution
   - Data quality metrics
   - Processing summary

## Usage

### Basic Usage

```python
from pathlib import Path
from agents.data_understanding import DataUnderstandingAgent

# Initialize agent
agent = DataUnderstandingAgent()

# Execute on a dataset
df_clean, metadata, statistics = agent.execute(Path("data/mydata.csv"))

# Access cleaned data
print(f"Shape: {df_clean.shape}")
print(f"Quality Score: {statistics['data_quality']['quality_score']:.2%}")
```

### Advanced Configuration

```python
# Custom configuration
agent = DataUnderstandingAgent(
    handle_missing="auto",      # "auto", "drop", "fill", "keep"
    remove_duplicates=True,     # Remove duplicate rows
    normalize_columns=True      # Normalize column names
)

df_clean, metadata, statistics = agent.execute(data_path)
```

## Configuration Options

### Missing Value Handling Strategies

| Strategy | Description | Best For |
|----------|-------------|----------|
| **auto** (default) | Smart handling based on percentage:<br>- Drop columns with >50% missing<br>- Fill columns with 5-50% missing<br>- Keep columns with <5% missing | General purpose, most datasets |
| **drop** | Remove all rows with any missing values | Complete case analysis |
| **fill** | Fill missing values:<br>- Numeric: median<br>- Categorical: mode or 'Unknown' | Maximum data retention |
| **keep** | Keep missing values as-is | Custom handling later |

### Other Parameters

- `remove_duplicates` (bool): Remove duplicate rows (default: True)
- `normalize_columns` (bool): Normalize column names (default: True)

## Column Name Normalization

The agent normalizes column names to follow Python identifier conventions:

**Transformations Applied:**
1. Convert to lowercase
2. Replace spaces and hyphens with underscores
3. Remove special characters
4. Remove leading/trailing underscores
5. Remove consecutive underscores
6. Ensure doesn't start with a number
7. Make unique if duplicates exist

**Examples:**

| Original | Normalized |
|----------|------------|
| `Customer ID` | `customer_id` |
| `Product-Category` | `product_category` |
| `  Discount % ` | `discount` |
| `2023 Sales` | `col_2023_sales` |
| `Price ($)` | `price` |

## Output Structure

The agent returns a tuple of three elements:

### 1. Cleaned DataFrame (`pd.DataFrame`)

The processed and cleaned dataset ready for analysis.

### 2. Metadata (`DatasetMetadata`)

```python
DatasetMetadata(
    path=Path("data/mydata.csv"),
    name="mydata",
    shape=(1000, 15),
    columns=["col1", "col2", ...],
    dtypes={"col1": "int64", ...},
    missing_values={"col1": 0, "col2": 5, ...},
    memory_usage=123456,
    loaded_at=datetime.now()
)
```

### 3. Statistics Dictionary (`Dict[str, Any]`)

```python
{
    'basic': {
        'rows': 1000,
        'columns': 15,
        'memory_mb': 0.12,
        'total_cells': 15000
    },
    
    'column_types': {
        'customer_id': 'continuous',
        'product_category': 'categorical_low',
        'price': 'continuous',
        ...
    },
    
    'type_distribution': {
        'continuous': 8,
        'categorical_low': 5,
        'categorical_medium': 2
    },
    
    'numeric_summary': {
        'price': {
            'mean': 50.5,
            'median': 45.0,
            'std': 15.2,
            'min': 10.0,
            'max': 100.0
        },
        ...
    },
    
    'categorical_summary': {
        'category': {
            'unique_values': 5,
            'most_common': 'Electronics',
            'most_common_count': 450
        },
        ...
    },
    
    'data_quality': {
        'completeness': 0.95,
        'missing_values': 50,
        'missing_percentage': 0.33,
        'quality_score': 0.92
    },
    
    'processing_summary': {
        'original_rows': 1050,
        'original_columns': 15,
        'final_rows': 1000,
        'final_columns': 15,
        'rows_removed': 50,
        'duplicates_removed': 25,
        'columns_renamed': True
    }
}
```

## Data Quality Score

The agent calculates an overall quality score (0-1) based on:

1. **Completeness (40%)**: Percentage of non-missing values
2. **Uniqueness (30%)**: Percentage of non-duplicate rows  
3. **Type Consistency (30%)**: Percentage of columns with identifiable types

**Quality Rating:**
- 🟢 **>80%**: Excellent quality
- 🟡 **60-80%**: Good quality
- 🔴 **<60%**: Poor quality - review needed

## Column Type Detection

The agent goes beyond basic pandas dtypes to detect semantic types:

| Type | Description | Example |
|------|-------------|---------|
| `continuous` | Numeric with high cardinality | Prices, measurements |
| `categorical_numeric` | Numeric with low cardinality | Ratings (1-5) |
| `categorical_low` | <10 unique values | Status, Gender |
| `categorical_medium` | 10-50 unique values | Country, Category |
| `text` | >50 unique values | Names, Descriptions |
| `boolean` | True/False values | Flags |
| `datetime` | Date/time values | Timestamps |

## Example: Running the Agent

```python
from pathlib import Path
from agents.data_understanding import DataUnderstandingAgent

# Initialize
agent = DataUnderstandingAgent(
    handle_missing="auto",
    remove_duplicates=True,
    normalize_columns=True
)

# Execute
df_clean, metadata, stats = agent.execute(Path("data/sales.csv"))

# Review results
print(f"Dataset: {metadata.name}")
print(f"Shape: {metadata.shape}")
print(f"Quality: {stats['data_quality']['quality_score']:.1%}")
print(f"Duplicates removed: {stats['processing_summary']['duplicates_removed']}")

# Check column types
for col, col_type in stats['column_types'].items():
    print(f"{col}: {col_type}")

# Use cleaned data
print("\nFirst 5 rows:")
print(df_clean.head())
```

## Integration with Pipeline

The DataUnderstandingAgent can be integrated into the existing pipeline:

```python
from agents.orchestrator import OrchestratorAgent
from agents.data_understanding import DataUnderstandingAgent

# Use as preprocessing step before DataAnalyzerAgent
understanding_agent = DataUnderstandingAgent()
df_clean, metadata, stats = understanding_agent.execute(data_path)

# Then pass cleaned data to analyzer
# ... continue with pipeline
```

## Error Handling

The agent raises `AgentException` for all errors with detailed context:

```python
from agents import AgentException

try:
    df, metadata, stats = agent.execute(path)
except AgentException as e:
    print(f"Agent: {e.agent_name}")
    print(f"Error: {str(e)}")
    print(f"Original: {e.original_exception}")
```

## Best Practices

1. **Review Quality Score**: Always check the quality score before proceeding
2. **Inspect Statistics**: Review processing summary to understand changes
3. **Validate Column Types**: Ensure detected types match expectations
4. **Handle Low Quality Data**: Quality <60% may need manual intervention
5. **Log Configuration**: Keep track of which strategies were used

## Logging

The agent provides detailed logging at multiple levels:

```python
# DEBUG: Column-by-column processing details
# INFO: Major steps and summaries
# WARNING: Data quality issues
# ERROR: Processing failures

# Access logs at: logs/storytelling_system.log
```

## Testing

Run the included tests:

```bash
# All tests
python -m unittest tests.test_system.TestDataUnderstandingAgent

# Specific test
python -m unittest tests.test_system.TestDataUnderstandingAgent.test_execute_full_pipeline
```

## Example Script

See `example_data_understanding.py` for a complete working example:

```bash
python example_data_understanding.py
```

## Limitations

1. **Large Files**: Very large files (>1GB) may require chunking
2. **Complex Types**: Some complex nested types may be detected as 'text'
3. **Encoding**: Non-standard encodings may fail (limited to common encodings)
4. **Memory**: Entire dataset loaded into memory

## Future Enhancements

- [ ] Streaming support for large files
- [ ] More sophisticated type detection (emails, URLs, etc.)
- [ ] Configurable column normalization rules
- [ ] Support for more file formats
- [ ] Advanced outlier detection during understanding
- [ ] Data profiling reports
- [ ] Schema validation

## Version

- **Version**: 1.0.0
- **Date**: February 2026
- **Status**: Production Ready

## See Also

- [BaseAgent](agents/__init__.py) - Base agent class
- [DataAnalyzerAgent](agents/data_analyzer.py) - Statistical analysis
- [Example Usage](example_data_understanding.py) - Working example
- [Tests](tests/test_system.py) - Unit tests
