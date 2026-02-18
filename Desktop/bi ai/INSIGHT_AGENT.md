# InsightAgent Documentation

## Overview

The `InsightAgent` is a sophisticated statistical analysis agent that generates comprehensive insights from datasets. It performs advanced analysis including correlation detection, trend identification, outlier detection, pattern recognition, and importance ranking.

---

## Features

### 1. **Summary Statistics**
- Comprehensive descriptive statistics for numeric variables
  - Mean, median, standard deviation
  - Min, max, quartiles (Q25, Q75)
  - Skewness and kurtosis
  - Range and coefficient of variation
- Categorical variable analysis
  - Unique value counts
  - Most frequent values
  - Entropy (distribution balance)

### 2. **Correlation Analysis**
- Pearson correlation matrix computation
- Identification of significant correlations
- Statistical significance testing (p-values)
- Correlation strength classification
  - Strong: |r| ≥ 0.7
  - Moderate: 0.5 ≤ |r| < 0.7
  - Weak: 0.3 ≤ |r| < 0.5
  - Very weak: |r| < 0.3

### 3. **Trend Detection**
- Linear regression-based trend analysis
- R-squared calculation for trend strength
- Statistical significance testing
- Automatic time-series detection
- Trend direction classification (increasing/decreasing)

### 4. **Outlier Detection**
Two methods available:
- **IQR Method**: Interquartile range (Q1 - 1.5×IQR, Q3 + 1.5×IQR)
- **Z-Score Method**: Values beyond 3 standard deviations
- **Combined**: Outliers detected by both methods

### 5. **Pattern Identification**
- Distribution patterns
  - Skewness detection (right/left skewed)
  - Kurtosis analysis (heavy/light tails)
- Categorical patterns
  - Dominant category detection (>70% frequency)
  - Balanced distribution detection
- Relationship patterns
  - Correlation clusters
  - Multi-variable relationships

### 6. **Insight Ranking**
- Importance scoring for all insights
- Ranking by statistical significance and effect size
- Top N insights extraction
- Structured output with descriptions

---

## Installation

### Requirements

```python
pandas >= 2.0.0
numpy >= 1.24.0
scipy >= 1.10.0
scikit-learn >= 1.3.0
```

Install dependencies:
```bash
pip install pandas numpy scipy scikit-learn
```

---

## Usage

### Basic Usage

```python
from agents.insight_agent import InsightAgent
import pandas as pd

# Load your data
df = pd.read_csv('data.csv')

# Initialize agent
agent = InsightAgent()

# Generate insights
insights = agent.execute(df)

# Access results
print(insights['summary'])
print(insights['ranked_insights'][:5])  # Top 5 insights
```

### Custom Configuration

```python
agent = InsightAgent(
    significance_level=0.05,    # Statistical significance threshold
    outlier_method='both',      # 'iqr', 'zscore', or 'both'
    min_correlation=0.3,        # Minimum correlation to report
    top_insights=20             # Number of top insights to return
)

insights = agent.execute(df)
```

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `significance_level` | float | 0.05 | P-value threshold for statistical significance |
| `outlier_method` | str | 'both' | Outlier detection method ('iqr', 'zscore', 'both') |
| `min_correlation` | float | 0.3 | Minimum absolute correlation to consider |
| `top_insights` | int | 20 | Number of top-ranked insights to return |

---

## Output Structure

The `execute()` method returns a comprehensive dictionary with the following structure:

### 1. Metadata
```python
insights['metadata'] = {
    'rows': 1000,
    'columns': 10,
    'numeric_columns': 7,
    'categorical_columns': 3,
    'total_cells': 10000,
    'memory_usage_mb': 0.08
}
```

### 2. Summary Statistics
```python
insights['summary_statistics'] = {
    'numeric': {
        'feature1': {
            'count': 1000,
            'mean': 100.5,
            'median': 98.2,
            'std': 15.3,
            'min': 50.0,
            'max': 150.0,
            'q25': 88.5,
            'q75': 112.3,
            'skewness': 0.15,
            'kurtosis': -0.42,
            'range': 100.0,
            'cv': 0.152
        }
    },
    'categorical': {
        'category': {
            'count': 1000,
            'unique': 5,
            'top_value': 'A',
            'top_frequency': 350,
            'top_percentage': 35.0,
            'entropy': 1.52
        }
    }
}
```

### 3. Correlations
```python
insights['correlations'] = {
    'matrix': {...},  # Full correlation matrix
    'significant_pairs': [
        {
            'variable1': 'sales',
            'variable2': 'revenue',
            'correlation': 0.85,
            'abs_correlation': 0.85,
            'direction': 'positive',
            'strength': 'strong',
            'p_value': 0.0001,
            'significant': True
        }
    ],
    'total_significant': 12,
    'strongest': {...}
}
```

### 4. Trends
```python
insights['trends'] = {
    'detected_trends': [
        {
            'variable': 'website_traffic',
            'slope': 2.5,
            'direction': 'increasing',
            'r_squared': 0.82,
            'p_value': 0.0001,
            'significant': True,
            'trend_strength': 'strong'
        }
    ],
    'total_trends': 5,
    'significant_trends': 3,
    'strongest_trend': {...}
}
```

### 5. Outliers
```python
insights['outliers'] = {
    'by_column': {
        'feature1': {
            'iqr_method': {
                'count': 25,
                'percentage': 2.5,
                'lower_bound': 45.0,
                'upper_bound': 155.0,
                'min_outlier': 20.5,
                'max_outlier': 180.3
            },
            'zscore_method': {
                'count': 18,
                'percentage': 1.8,
                'threshold': 3.0,
                'min_outlier': 25.0,
                'max_outlier': 175.0
            },
            'combined': {
                'count': 15,
                'percentage': 1.5
            }
        }
    },
    'summary': {
        'total_outliers_iqr': 87,
        'total_outliers_zscore': 62,
        'columns_with_outliers': 4
    }
}
```

### 6. Patterns
```python
insights['patterns'] = {
    'distribution_patterns': [
        {
            'variable': 'income',
            'pattern': 'highly_skewed',
            'direction': 'right',
            'skewness': 1.8,
            'description': 'income is highly right-skewed'
        }
    ],
    'categorical_patterns': [
        {
            'variable': 'region',
            'pattern': 'dominant_category',
            'dominant_value': 'North',
            'percentage': 75.0,
            'description': 'North dominates region (75.0%)'
        }
    ],
    'relationship_patterns': [...]
}
```

### 7. Ranked Insights
```python
insights['ranked_insights'] = [
    {
        'type': 'correlation',
        'importance': 0.85,
        'description': 'Strong strong positive correlation between sales and revenue (r=0.850, p=0.0001)',
        'details': {...}
    },
    {
        'type': 'trend',
        'importance': 0.82,
        'description': 'Increasing trend in website_traffic (R²=0.820, p=0.0001)',
        'details': {...}
    }
]
```

### 8. Summary
```python
insights['summary'] = {
    'total_insights': 15,
    'significant_correlations': 8,
    'significant_trends': 3,
    'total_outliers': 87,
    'distribution_patterns': 5,
    'categorical_patterns': 2,
    'top_insight': 'Strong strong positive correlation between sales and revenue (r=0.850, p=0.0001)'
}
```

---

## Advanced Examples

### Example 1: Financial Data Analysis

```python
import pandas as pd
from agents.insight_agent import InsightAgent

# Load financial data
df = pd.read_csv('stock_prices.csv')

# Configure for financial analysis
agent = InsightAgent(
    significance_level=0.01,    # Stricter significance
    outlier_method='both',       # Detect extreme movements
    min_correlation=0.5,         # Focus on strong correlations
    top_insights=10
)

insights = agent.execute(df)

# Extract key insights
print("Top Financial Insights:")
for i, insight in enumerate(insights['ranked_insights'][:5], 1):
    print(f"{i}. {insight['description']}")

# Check for outliers (potential anomalies)
outlier_summary = insights['outliers']['summary']
print(f"\nAnomalies detected: {outlier_summary['total_outliers_iqr']}")

# Examine correlations
if insights['correlations']['significant_pairs']:
    strongest = insights['correlations']['strongest']
    print(f"\nStrongest correlation: {strongest['variable1']} ↔ {strongest['variable2']}")
    print(f"Correlation: {strongest['correlation']:.3f}")
```

### Example 2: Marketing Campaign Analysis

```python
from agents.insight_agent import InsightAgent
import pandas as pd

# Load campaign data
df = pd.read_csv('marketing_campaigns.csv')

agent = InsightAgent(
    min_correlation=0.3,
    top_insights=15
)

insights = agent.execute(df)

# Analyze trends
trends = insights['trends']['detected_trends']
print("Campaign Trends:")
for trend in trends:
    if trend['significant']:
        print(f"- {trend['variable']}: {trend['direction']} (R²={trend['r_squared']:.3f})")

# Identify patterns
patterns = insights['patterns']['categorical_patterns']
print("\nCampaign Patterns:")
for pattern in patterns:
    print(f"- {pattern['description']}")
```

### Example 3: Quality Control Analysis

```python
from agents.insight_agent import InsightAgent
import pandas as pd

# Load manufacturing data
df = pd.read_csv('quality_metrics.csv')

# Focus on outlier detection
agent = InsightAgent(
    outlier_method='both',
    significance_level=0.01
)

insights = agent.execute(df)

# Identify quality issues
print("Quality Control Report:")
print(f"Total outliers detected: {insights['outliers']['summary']['total_outliers_iqr']}")

# Check each metric
for metric, outlier_info in insights['outliers']['by_column'].items():
    iqr_count = outlier_info['iqr_method']['count']
    if iqr_count > 0:
        pct = outlier_info['iqr_method']['percentage']
        print(f"\n{metric}:")
        print(f"  Outliers: {iqr_count} ({pct:.1f}%)")
        print(f"  Acceptable range: [{outlier_info['iqr_method']['lower_bound']:.2f}, "
              f"{outlier_info['iqr_method']['upper_bound']:.2f}]")
```

---

## Integration with Other Agents

### Workflow Integration

```python
from pathlib import Path
from agents.data_understanding import DataUnderstandingAgent
from agents.insight_agent import InsightAgent

# Step 1: Clean and prepare data
data_agent = DataUnderstandingAgent(
    handle_missing='auto',
    remove_duplicates=True
)
df_clean, metadata, stats = data_agent.execute(Path('raw_data.csv'))

# Step 2: Generate insights
insight_agent = InsightAgent(
    min_correlation=0.3,
    top_insights=20
)
insights = insight_agent.execute(df_clean)

# Step 3: Use insights for reporting
print(f"Dataset: {metadata.name}")
print(f"Quality Score: {stats['data_quality']['quality_score']:.2f}")
print(f"\nTop Insights:")
for i, insight in enumerate(insights['ranked_insights'][:5], 1):
    print(f"{i}. {insight['description']}")
```

---

## Best Practices

### 1. Data Preparation
- Ensure data is cleaned before analysis
- Handle missing values appropriately
- Remove or flag duplicate records
- Verify data types are correct

### 2. Parameter Selection
- Use `significance_level=0.01` for critical analyses
- Use `significance_level=0.05` for exploratory analyses
- Adjust `min_correlation` based on domain (finance: 0.5+, exploratory: 0.3)
- Set `top_insights` based on reporting needs

### 3. Outlier Detection
- Use `'both'` method for comprehensive detection
- Use `'iqr'` for robust detection in skewed data
- Use `'zscore'` for normally distributed data
- Always investigate outliers before removal

### 4. Interpretation
- Consider domain context when interpreting correlations
- Check p-values for statistical significance
- Examine effect sizes, not just significance
- Validate trends with domain knowledge

### 5. Performance
- Filter to relevant columns before analysis
- Sample large datasets (>1M rows) if needed
- Use `top_insights` to limit output size
- Cache results for repeated analyses

---

## Troubleshooting

### Common Issues

**Issue**: No significant correlations found
- **Solution**: Lower `min_correlation` threshold
- **Solution**: Check if data has sufficient variance
- **Solution**: Verify numeric columns have meaningful relationships

**Issue**: Too many outliers detected
- **Solution**: Check if data distribution is actually normal
- **Solution**: Use domain knowledge to set custom thresholds
- **Solution**: Consider using `outlier_method='zscore'` for skewed data

**Issue**: No trends detected
- **Solution**: Ensure data has temporal ordering
- **Solution**: Check for sufficient data points (need 3+)
- **Solution**: Verify trends are linear (agent uses linear regression)

**Issue**: Empty insights returned
- **Solution**: Verify DataFrame is not empty
- **Solution**: Check that DataFrame has numeric columns
- **Solution**: Ensure data types are correctly inferred

---

## Technical Details

### Statistical Methods

#### Correlation Significance
Uses t-test for correlation significance:
```
t = r * sqrt(n-2) / sqrt(1-r²)
p-value = 2 * (1 - t.cdf(|t|, df=n-2))
```

#### Trend Detection
Uses ordinary least squares regression:
```
y = β₀ + β₁x + ε
R² = 1 - (SS_res / SS_tot)
```

#### Outlier Detection (IQR)
```
Q1 = 25th percentile
Q3 = 75th percentile
IQR = Q3 - Q1
Lower bound = Q1 - 1.5 * IQR
Upper bound = Q3 + 1.5 * IQR
```

#### Outlier Detection (Z-Score)
```
z = (x - μ) / σ
Outlier if |z| > 3
```

### Importance Scoring

Ranked insights use weighted importance:
- **Correlations**: importance = |r| × (1 - p-value)
- **Trends**: importance = R² × (1 - p-value)
- **Outliers**: importance = min(percentage / 10, 1.0)
- **Patterns**: Fixed weights (0.5-0.6)

---

## API Reference

### Class: InsightAgent

```python
class InsightAgent(BaseAgent[pd.DataFrame, Dict[str, Any]])
```

#### Constructor

```python
__init__(
    significance_level: float = 0.05,
    outlier_method: str = "both",
    min_correlation: float = 0.3,
    top_insights: int = 20
)
```

#### Methods

##### execute(input_data: pd.DataFrame) → Dict[str, Any]
Generate comprehensive insights from a DataFrame.

**Parameters:**
- `input_data` (pd.DataFrame): Cleaned DataFrame to analyze

**Returns:**
- `Dict[str, Any]`: Comprehensive insights dictionary

**Raises:**
- `AgentException`: If analysis fails

##### _generate_summary_stats(df, numeric_cols, categorical_cols) → Dict
Generate descriptive statistics.

##### _compute_correlations(df_numeric) → Dict
Compute correlation matrix and identify significant pairs.

##### _detect_trends(df, numeric_cols) → Dict
Detect linear trends using regression.

##### _detect_outliers(df, numeric_cols) → Dict
Detect outliers using IQR and/or Z-score methods.

##### _identify_patterns(df, numeric_cols, categorical_cols) → Dict
Identify distribution, categorical, and relationship patterns.

##### _rank_insights(insights) → List[Dict]
Rank all insights by importance.

---

## License

Part of the Autonomous Data Storytelling System.

---

## Support

For issues or questions:
1. Check this documentation
2. Review example scripts
3. Examine test cases in `tests/test_system.py`
4. Verify input data quality and format
