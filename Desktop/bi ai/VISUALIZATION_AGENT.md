# VisualizationAgent Documentation

## Overview

The `VisualizationAgent` is a sophisticated data visualization agent that automatically generates various types of charts and visualizations. It intelligently selects appropriate chart types based on data characteristics and creates both static (PNG) and interactive (HTML) visualizations using matplotlib, seaborn, and plotly.

---

## Features

### 1. **Automatic Chart Type Selection**
The agent analyzes your data and automatically generates appropriate visualizations:
- **Time Series**: Line plots with moving averages
- **Distributions**: Histograms with KDE overlays
- **Correlations**: Heatmaps with annotations
- **Outliers**: Box plots with IQR visualization
- **Categories**: Bar charts with frequency counts

### 2. **Dual Output Formats**
- **Static Images** (PNG): High-resolution publication-ready charts
- **Interactive HTML**: Plotly-powered interactive visualizations

### 3. **Professional Styling**
- Customizable matplotlib styles
- Seaborn color palettes
- Automatic titles and labels
- Grid lines and annotations
- Publication-ready quality

### 4. **Chart Types**

#### Correlation Heatmaps
- Pearson correlation matrix visualization
- Color-coded strength indicators
- Optional value annotations
- Both static and interactive versions

#### Distribution Histograms
- Frequency distributions with bins
- KDE (Kernel Density Estimation) overlay
- Mean and median markers
- Multi-panel layout for multiple variables

#### Box Plots
- Outlier detection visualization
- IQR (Interquartile Range) display
- Median and quartile markers
- Multi-variable comparison

#### Bar Charts
- Categorical frequency analysis
- Top category highlighting
- Value labels on bars
- Color-coded categories

#### Time Series Line Plots
- Trend visualization over time
- Moving average overlays
- Automatic date formatting
- Multi-variable comparison

---

## Installation

### Requirements

```python
matplotlib >= 3.7.0
seaborn >= 0.12.0
plotly >= 5.14.0
pandas >= 2.0.0
numpy >= 1.24.0
scipy >= 1.10.0
```

Install dependencies:
```bash
pip install matplotlib seaborn plotly pandas numpy scipy
```

---

## Usage

### Basic Usage

```python
from agents.visualization_agent import VisualizationAgent
import pandas as pd

# Load your data
df = pd.read_csv('data.csv')

# Initialize agent
agent = VisualizationAgent()

# Prepare input
input_data = {
    'dataframe': df,
    'insights': {},  # Optional: from InsightAgent
    'metadata': {}   # Optional: dataset metadata
}

# Generate visualizations
file_paths = agent.execute(input_data)

# Access generated files
for path in file_paths:
    print(f"Generated: {path}")
```

### Custom Configuration

```python
from pathlib import Path

agent = VisualizationAgent(
    output_dir=Path('my_charts'),
    style='seaborn-v0_8',
    color_palette='viridis',
    fig_size=(14, 10),
    dpi=300,
    interactive=True
)

file_paths = agent.execute(input_data)
```

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `output_dir` | Path | `Config.CHARTS_DIR` | Directory to save figures |
| `style` | str | `'seaborn-v0_8'` | Matplotlib style |
| `color_palette` | str | `'viridis'` | Seaborn color palette |
| `fig_size` | Tuple[int, int] | `(12, 8)` | Figure size (width, height) in inches |
| `dpi` | int | `300` | Resolution for saved figures |
| `interactive` | bool | `True` | Generate interactive Plotly charts |

---

## Input Structure

The `execute()` method accepts a dictionary with the following keys:

```python
input_data = {
    'dataframe': pd.DataFrame,      # Required: Data to visualize
    'insights': Dict[str, Any],     # Optional: Insights from InsightAgent
    'metadata': Dict[str, Any]      # Optional: Dataset metadata
}
```

### Required Keys
- **dataframe**: Pandas DataFrame containing the data to visualize

### Optional Keys
- **insights**: Dictionary from InsightAgent (can enhance visualizations)
- **metadata**: Dataset metadata (used for titles and annotations)

---

## Output

### Return Value

Returns a `List[Path]` containing file paths to all generated visualizations:

```python
file_paths = agent.execute(input_data)
# [
#   Path('reports/figures/correlation_heatmap_20260218_143052.png'),
#   Path('reports/figures/correlation_heatmap_interactive_20260218_143052.html'),
#   Path('reports/figures/distributions_20260218_143052.png'),
#   ...
# ]
```

### File Naming Convention

Files are named with timestamps to prevent overwriting:
```
{chart_type}_{timestamp}.{extension}
```

Examples:
- `correlation_heatmap_20260218_143052.png`
- `distributions_interactive_20260218_143053.html`
- `boxplots_20260218_143053.png`
- `time_series_20260218_143054.png`

---

## Chart Types in Detail

### 1. Correlation Heatmaps

**When Generated**: 2+ numeric columns

**Features**:
- Pearson correlation coefficients
- Color-coded from -1 (negative) to +1 (positive)
- Annotations for <= 10 variables
- Symmetric matrix layout

**Static Version**: High-resolution PNG
**Interactive Version**: Hoverable Plotly heatmap

```python
# Static heatmap is automatically annotated for small datasets
# Interactive version shows values on hover
```

### 2. Distribution Histograms

**When Generated**: 1+ numeric columns

**Features**:
- Frequency bins (30 bins default)
- KDE (Kernel Density Estimation) overlay
- Mean marker (red dashed line)
- Median marker (green dashed line)
- Multi-panel layout (up to 9 variables)

**Displays**: Top 9 variables in 3x3 grid

```python
# Each panel shows:
# - Histogram bars (blue)
# - KDE curve (red)
# - Mean and median lines
# - Statistics in legend
```

### 3. Box Plots

**When Generated**: 1+ numeric columns

**Features**:
- Median (red line)
- Quartiles (box edges)
- Whiskers (1.5 × IQR)
- Outliers (individual points)
- IQR displayed in title

**Displays**: Up to 12 variables in multi-panel layout

```python
# Box plot components:
# - Box: Q1 to Q3
# - Line: Median
# - Whiskers: Q1 - 1.5×IQR to Q3 + 1.5×IQR
# - Points: Outliers beyond whiskers
```

### 4. Bar Charts

**When Generated**: 1+ categorical columns

**Features**:
- Frequency counts for each category
- Top 15 categories (if more exist)
- Value labels on bars
- Color-coded categories
- Sorted by frequency

**Displays**: Up to 6 categorical variables

```python
# Shows:
# - Category names on x-axis
# - Frequency counts on y-axis
# - Numbers on top of bars
# - Color gradient
```

### 5. Time Series Line Plots

**When Generated**: Datetime column OR sequential data

**Features**:
- Line plot of values over time
- Moving average overlay (if 10+ data points)
- Automatic date formatting
- Grid for readability
- Multi-variable comparison

**Detects Time Series**:
- Explicit datetime columns
- Column names with 'date', 'time', 'year'
- Sequential index (RangeIndex)

```python
# Automatic moving average:
# - Window size: min(10, n/5)
# - Centered moving average
# - Red dashed line
```

---

## Advanced Examples

### Example 1: Complete Pipeline with Insights

```python
from pathlib import Path
from agents.data_understanding import DataUnderstandingAgent
from agents.insight_agent import InsightAgent
from agents.visualization_agent import VisualizationAgent

# Step 1: Clean data
data_agent = DataUnderstandingAgent()
df_clean, metadata, stats = data_agent.execute(Path('data.csv'))

# Step 2: Generate insights
insight_agent = InsightAgent()
insights = insight_agent.execute(df_clean)

# Step 3: Create visualizations
viz_agent = VisualizationAgent(
    style='seaborn-v0_8',
    dpi=300,
    interactive=True
)

# Visualizations can use insights
viz_files = viz_agent.execute({
    'dataframe': df_clean,
    'insights': insights,
    'metadata': metadata
})

print(f"Generated {len(viz_files)} visualizations")
```

### Example 2: Custom Styling

```python
from agents.visualization_agent import VisualizationAgent

# Use different style and colors
agent = VisualizationAgent(
    style='ggplot',
    color_palette='Set2',
    fig_size=(16, 12),
    dpi=150,
    interactive=False  # Only static charts
)

# Generate charts
viz_files = agent.execute({'dataframe': df})
```

### Example 3: Financial Data Visualization

```python
import pandas as pd
from agents.visualization_agent import VisualizationAgent

# Load financial data
df = pd.read_csv('stock_prices.csv', parse_dates=['date'])

# Create agent
agent = VisualizationAgent(
    output_dir=Path('financial_charts'),
    color_palette='coolwarm',
    dpi=300
)

# Generate time series and correlation charts
input_data = {
    'dataframe': df,
    'metadata': {
        'name': 'Stock Price Analysis',
        'period': '2024-2025'
    }
}

file_paths = agent.execute(input_data)

# Separate by type
static = [f for f in file_paths if f.suffix == '.png']
interactive = [f for f in file_paths if f.suffix == '.html']

print(f"Static charts: {len(static)}")
print(f"Interactive charts: {len(interactive)}")
```

### Example 4: Marketing Campaign Analysis

```python
from agents.visualization_agent import VisualizationAgent
import pandas as pd

# Load campaign data
df = pd.read_csv('campaigns.csv')

# Initialize agent
agent = VisualizationAgent(
    color_palette='husl',
    fig_size=(14, 10)
)

# Visualize
input_data = {'dataframe': df}
charts = agent.execute(input_data)

# Charts generated:
# - Bar charts for campaign types, regions
# - Histograms for performance metrics
# - Box plots for conversion rates
# - Time series for daily trends
```

---

## Integration Patterns

### Pattern 1: Full Analysis Pipeline

```python
def analyze_dataset(data_path: Path):
    """Complete analysis with visualizations."""
    # Clean
    data_agent = DataUnderstandingAgent()
    df_clean, metadata, stats = data_agent.execute(data_path)
    
    # Analyze
    insight_agent = InsightAgent()
    insights = insight_agent.execute(df_clean)
    
    # Visualize
    viz_agent = VisualizationAgent()
    viz_files = viz_agent.execute({
        'dataframe': df_clean,
        'insights': insights,
        'metadata': metadata
    })
    
    return {
        'metadata': metadata,
        'statistics': stats,
        'insights': insights,
        'visualizations': viz_files
    }
```

### Pattern 2: Custom Chart Selection

```python
from agents.visualization_agent import VisualizationAgent

class CustomVizAgent(VisualizationAgent):
    """Extended agent with custom logic."""
    
    def execute(self, input_data):
        """Generate only specific chart types."""
        df = input_data['dataframe']
        files = []
        
        # Only correlations and time series
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        if len(numeric_cols) >= 2:
            files.extend(self._generate_correlation_heatmap(df, numeric_cols, {}))
        
        if 'date' in df.columns:
            files.extend(self._generate_time_series_plots(df, numeric_cols, ['date']))
        
        return files
```

---

## Best Practices

### 1. Data Preparation
- Clean data before visualization
- Handle missing values appropriately
- Ensure proper data types (especially dates)
- Remove or document outliers

### 2. Chart Selection
- Trust automatic selection for exploratory analysis
- Override for specific reporting needs
- Consider audience when choosing interactive vs static

### 3. Performance
- Limit to relevant columns before visualization
- Sample large datasets (>100K rows)
- Reduce DPI for draft visualizations (150 DPI)
- Disable interactive mode for faster generation

### 4. Styling
- Use consistent color palettes across charts
- Choose appropriate figure sizes for medium
- Use high DPI (300+) for publications
- Test readability at target size

### 5. File Management
- Organize output directories by analysis date
- Keep interactive and static versions together
- Document which charts were generated when
- Clean up old visualizations periodically

---

## Customization

### Available Matplotlib Styles

```python
# Classic styles
'default', 'classic', 'ggplot', 'bmh'

# Seaborn styles (v0.8+)
'seaborn-v0_8', 'seaborn-v0_8-darkgrid', 'seaborn-v0_8-whitegrid'

# Dark backgrounds
'dark_background', 'seaborn-v0_8-dark'

# Minimal
'seaborn-v0_8-white', 'seaborn-v0_8-ticks'
```

### Available Seaborn Palettes

```python
# Qualitative
'deep', 'muted', 'pastel', 'bright', 'dark', 'colorblind'

# Sequential
'viridis', 'plasma', 'inferno', 'magma', 'cividis'

# Diverging
'coolwarm', 'RdBu', 'PRGn'

# Set palettes
'Set1', 'Set2', 'Set3'
```

### Custom Color Schemes

```python
# Define custom palette
import seaborn as sns
custom_colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A']
sns.set_palette(sns.color_palette(custom_colors))

# Use with agent
agent = VisualizationAgent(color_palette=custom_colors)
```

---

## Troubleshooting

### Common Issues

**Issue**: No charts generated
- **Solution**: Check that DataFrame is not empty
- **Solution**: Verify input dictionary has 'dataframe' key
- **Solution**: Ensure at least one numeric or categorical column

**Issue**: Interactive charts not generated
- **Solution**: Set `interactive=True` in agent initialization
- **Solution**: Ensure plotly is installed: `pip install plotly`
- **Solution**: Check output directory permissions

**Issue**: Chart labels overlap
- **Solution**: Increase `fig_size` parameter
- **Solution**: Reduce number of categories/variables shown
- **Solution**: Use `plt.tight_layout()` (done automatically)

**Issue**: Low image quality
- **Solution**: Increase `dpi` parameter (300+ for publication)
- **Solution**: Increase `fig_size` for larger charts
- **Solution**: Save as vector format (modify code to use PDF/SVG)

**Issue**: Out of memory with large datasets
- **Solution**: Sample data: `df.sample(n=10000)`
- **Solution**: Reduce number of variables visualized
- **Solution**: Disable interactive mode
- **Solution**: Generate charts one type at a time

---

## Technical Details

### Chart Generation Process

1. **Data Type Detection**
   - Identify numeric, categorical, and datetime columns
   - Determine appropriate chart types

2. **Chart Generation**
   - Create matplotlib figures with styling
   - Apply color palettes and themes
   - Add titles, labels, and legends

3. **Enhancement**
   - Add statistical annotations (mean, median)
   - Include grid lines for readability
   - Format axes appropriately

4. **Saving**
   - Save static version as PNG
   - Optionally create interactive HTML
   - Return file paths

### Performance Characteristics

- **Time Complexity**: O(n·m) for most charts
  - n = rows, m = columns
  - Heatmap: O(m²)
  
- **Memory**: 3-5x DataFrame size during generation

- **Disk Space**: 
  - PNG: 50-500 KB per chart (depends on DPI)
  - HTML: 200KB-2MB per interactive chart

### File Size Optimization

```python
# Reduce file sizes
agent = VisualizationAgent(
    dpi=150,           # Lower resolution
    interactive=False,  # Skip HTML files
    fig_size=(10, 6)   # Smaller figures
)

# Or compress existing PNGs
from PIL import Image
img = Image.open('chart.png')
img.save('chart_compressed.png', optimize=True, quality=85)
```

---

## API Reference

### Class: VisualizationAgent

```python
class VisualizationAgent(BaseAgent[Dict[str, Any], List[Path]])
```

#### Constructor

```python
__init__(
    output_dir: Optional[Path] = None,
    style: str = 'seaborn-v0_8',
    color_palette: str = 'viridis',
    fig_size: Tuple[int, int] = (12, 8),
    dpi: int = 300,
    interactive: bool = True
)
```

#### Methods

##### execute(input_data: Dict[str, Any]) → List[Path]
Generate visualizations from data.

**Parameters:**
- `input_data` (Dict[str, Any]): Input dictionary with 'dataframe', 'insights', 'metadata'

**Returns:**
- `List[Path]`: Paths to generated visualization files

**Raises:**
- `AgentException`: If visualization generation fails

##### _generate_correlation_heatmap(df, numeric_cols, insights) → List[Path]
Generate correlation heatmap visualizations.

##### _generate_histograms(df, numeric_cols) → List[Path]
Generate distribution histogram visualizations.

##### _generate_box_plots(df, numeric_cols, insights) → List[Path]
Generate box plot visualizations for outlier detection.

##### _generate_bar_charts(df, categorical_cols) → List[Path]
Generate bar chart visualizations for categorical data.

##### _generate_time_series_plots(df, numeric_cols, datetime_cols) → List[Path]
Generate time series line plot visualizations.

##### _has_time_series_pattern(df) → bool
Check if DataFrame has time series characteristics.

##### _timestamp() → str
Generate timestamp string for file naming.

---

## Examples Gallery

### Output Examples

**Correlation Heatmap**
- Shows relationships between all numeric variables
- Color intensity indicates correlation strength
- Red (positive), Blue (negative), White (no correlation)

**Distribution Histogram**
- Blue bars show frequency distribution
- Red dashed line marks the mean
- Green dashed line marks the median
- Red curve shows kernel density estimate

**Box Plot**
- Blue box shows Q1 to Q3 range
- Red line shows median
- Whiskers extend to 1.5×IQR
- Individual points show outliers

**Bar Chart**
- Each bar represents a category
- Height shows frequency
- Numbers on top show exact counts
- Colors help distinguish categories

**Time Series Plot**
- Solid line shows actual values
- Dashed red line shows moving average
- X-axis formatted for dates
- Grid aids reading values

---

## License

Part of the Autonomous Data Storytelling System.

---

## Support

For issues or questions:
1. Check this documentation
2. Review example scripts (`example_visualization_agent.py`)
3. Examine test cases in `tests/test_system.py`
4. Verify dependencies are installed
5. Check output directory permissions
