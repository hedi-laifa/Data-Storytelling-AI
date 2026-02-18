# NarrativeAgent Documentation

## Overview

The **NarrativeAgent** is the final component in the automated data storytelling pipeline. It converts statistical insights and visualizations into human-readable, professional narratives using AI-powered text generation.

### Key Capabilities

- **AI-Powered Storytelling**: Leverages OpenAI's GPT models to generate natural, engaging narratives from data insights
- **Structured Report Generation**: Creates comprehensive reports with 6 distinct sections
- **Dual Export Formats**: Outputs both Markdown and PDF formats
- **Intelligent Fallback**: Template-based content generation when AI is unavailable
- **Resilient API Integration**: Configurable retry logic with exponential backoff
- **Secure Configuration**: API key management via environment variables

---

## Architecture

### Class Hierarchy

```
BaseAgent[Dict[str, Any], Dict[str, Path]]
    └── NarrativeAgent
```

### Input/Output Types

- **Input**: `Dict[str, Any]` containing:
  - `dataframe`: pandas DataFrame (original dataset)
  - `insights`: Dict from InsightAgent
  - `metadata`: Dict with dataset information
  - `visualizations`: List of Path objects to chart files
  - `statistics`: Dict with statistical summaries
  
- **Output**: `Dict[str, Path]` containing:
  - `'markdown'`: Path to generated Markdown report
  - `'pdf'`: Path to generated PDF report (optional)

---

## Report Structure

The NarrativeAgent generates reports with 6 distinct sections:

### 1. Introduction
- Dataset context and scope
- Analysis objectives
- What the reader can expect

**Prompt Template Focus**: Engaging overview, setting expectations

### 2. Data Overview
- Dataset structure and dimensions
- Key statistics and data quality metrics
- Missing value analysis
- Data types and distributions

**Prompt Template Focus**: Technical details, quality assessment

### 3. Key Insights
- Top-ranked findings by importance
- Statistical significance
- Business/practical implications
- Supporting evidence

**Prompt Template Focus**: Actionable discoveries, context

### 4. Visualization Analysis
- Interpretation of generated charts
- Patterns visible in visualizations
- Cross-chart comparisons
- Visual evidence for insights

**Prompt Template Focus**: Chart interpretation, visual storytelling

### 5. Conclusion
- Summary of main findings
- Overall data quality assessment
- Key takeaways
- Analysis limitations

**Prompt Template Focus**: Synthesis, high-level perspective

### 6. Recommendations
- Actionable next steps
- Data quality improvements
- Further analysis suggestions
- Decision-making guidance

**Prompt Template Focus**: Practical actions, future directions

---

## Usage

### Basic Usage

```python
from agents.narrative_agent import NarrativeAgent

# Initialize with OpenAI API key
agent = NarrativeAgent(
    api_key='your-api-key-here',  # Optional: reads from .env
    model='gpt-3.5-turbo',         # Or 'gpt-4'
    max_retries=3,
    retry_delay=2,
    output_dir='reports'
)

# Prepare input data
input_data = {
    'dataframe': df,
    'insights': insights_from_insight_agent,
    'metadata': {
        'name': 'sales_data',
        'rows': 10000,
        'columns': 15,
        'quality_score': 0.92
    },
    'visualizations': [
        Path('charts/correlation_heatmap.png'),
        Path('charts/sales_trend.png')
    ],
    'statistics': statistics_dict
}

# Generate report
output_files = agent.execute(input_data)

print(f"Markdown report: {output_files['markdown']}")
print(f"PDF report: {output_files['pdf']}")
```

### Environment Configuration

Create a `.env` file:

```bash
OPENAI_API_KEY=your_actual_api_key_here
OPENAI_MODEL=gpt-3.5-turbo  # Optional
```

Then initialize without explicit API key:

```python
# Automatically loads from .env
agent = NarrativeAgent()
```

### Full Pipeline Integration

```python
from agents import (
    DataUnderstandingAgent,
    InsightAgent,
    VisualizationAgent,
    NarrativeAgent
)

# Stage 1: Data Understanding
data_agent = DataUnderstandingAgent()
clean_data = data_agent.execute('data/sales.csv')

# Stage 2: Insight Extraction
insight_agent = InsightAgent()
insights = insight_agent.execute(clean_data)

# Stage 3: Visualization
viz_agent = VisualizationAgent(output_dir='charts')
visualizations = viz_agent.execute({
    'dataframe': clean_data['dataframe'],
    'insights': insights
})

# Stage 4: Narrative Generation
narrative_agent = NarrativeAgent(output_dir='reports')
reports = narrative_agent.execute({
    'dataframe': clean_data['dataframe'],
    'insights': insights,
    'metadata': clean_data['metadata'],
    'visualizations': visualizations['files'],
    'statistics': clean_data['statistics']
})

print(f"Final report: {reports['markdown']}")
```

---

## Configuration Options

### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `api_key` | str \| None | None | OpenAI API key. If None, loads from `.env` |
| `model` | str | 'gpt-3.5-turbo' | OpenAI model to use |
| `max_retries` | int | 3 | Number of retry attempts for API calls |
| `retry_delay` | float | 2.0 | Seconds to wait between retries |
| `output_dir` | str \| Path | 'reports' | Directory for saving reports |

### Supported Models

- **gpt-3.5-turbo**: Fast, cost-effective, good for most reports
- **gpt-4**: Higher quality, more nuanced narratives, slower and more expensive
- **gpt-4-turbo**: Balance of quality and speed

---

## Prompt Engineering

### Prompt Templates

The agent uses 6 specialized prompt templates, each optimized for a specific report section:

#### Example: Insights Template

```python
INSIGHTS_TEMPLATE = """
You are a data storytelling expert. Analyze and explain the following insights.

Ranked Insights (by importance):
{ranked_insights}

Statistical Details:
{statistical_details}

Task:
1. Explain the significance of each top insight
2. Provide business/practical implications
3. Use clear, non-technical language
4. Highlight actionable findings

Write 3-4 paragraphs covering the most important insights.
"""
```

### Customizing Prompts

Subclass NarrativeAgent to customize prompts:

```python
class CustomNarrativeAgent(NarrativeAgent):
    INSIGHTS_TEMPLATE = """
    Your custom prompt here...
    Focus on: {custom_focus}
    """
    
    def _generate_key_insights(self, insights, statistics):
        # Override to use custom template
        prompt = self.INSIGHTS_TEMPLATE.format(
            custom_focus='financial impact'
        )
        return self._call_openai(prompt)
```

---

## Fallback Mechanisms

### When Fallback Triggers

The agent uses template-based fallback generation when:

1. No API key is provided
2. API calls fail after max retries
3. OpenAI service is unavailable
4. Rate limits are exceeded

### Fallback Quality

Fallback templates provide:
- ✅ Structured, readable output
- ✅ All key information included
- ✅ Professional formatting
- ❌ Less engaging/natural language
- ❌ No contextual interpretation
- ❌ Template-like feel

### Example Fallback Output

```markdown
## 1. Introduction

This report presents a comprehensive analysis of the sales_data dataset,
which contains 10,000 records across 15 variables. The dataset has a quality
score of 0.92, indicating high data reliability...
```

---

## Output Formats

### Markdown Output

**File**: `{dataset_name}_report.md`

**Features**:
- Clean, readable formatting
- Proper heading hierarchy
- Embedded visualizations (relative paths)
- Code blocks for technical details
- Lists and tables for structured data

**Example Structure**:
```markdown
# Data Analysis Report: Sales Data

Generated on 2024-01-15 14:30:00

---

## 1. Introduction
...

## 2. Data Overview
...

## 3. Key Insights
...
```

### PDF Output

**File**: `{dataset_name}_report.pdf`

**Features**:
- Professional layout with headers/footers
- Embedded visualizations (if image files provided)
- Page breaks between sections
- Paragraph formatting with justification
- Custom styling (title, headings, body text)

**Layout**:
- Page size: Letter (8.5" × 11")
- Margins: 1 inch
- Font: Default sans-serif
- Line spacing: 1.2

**Limitations**:
- Markdown formatting is converted to plain text
- Complex tables may not render perfectly
- Requires valid image file paths for visualizations

---

## Error Handling

### Common Exceptions

#### 1. Missing Required Keys

```python
# Missing 'insights' key
input_data = {'dataframe': df}
agent.execute(input_data)
# Raises: AgentException("Missing required key 'insights' in input_data")
```

#### 2. Invalid API Key

```python
agent = NarrativeAgent(api_key='invalid_key')
# Will use fallback after 3 retries
# Logs warning: "OpenAI API call failed after 3 attempts"
```

#### 3. File System Errors

```python
agent = NarrativeAgent(output_dir='/readonly/path')
agent.execute(input_data)
# Raises: AgentException("Failed to save reports: [Errno 13] Permission denied")
```

### Best Practices

1. **Always validate input data**:
```python
required_keys = ['dataframe', 'insights', 'metadata', 'statistics', 'visualizations']
if not all(key in input_data for key in required_keys):
    raise ValueError("Missing required input keys")
```

2. **Handle API failures gracefully**:
```python
try:
    reports = agent.execute(input_data)
except AgentException as e:
    logger.error(f"Report generation failed: {e}")
    # Send notification or retry later
```

3. **Verify output files exist**:
```python
reports = agent.execute(input_data)
if reports['markdown'].exists():
    print("Report generated successfully")
```

---

## Performance Considerations

### API Usage

**Token Consumption** (approximate per report section):

| Section | Tokens (Input) | Tokens (Output) | Total |
|---------|----------------|-----------------|-------|
| Introduction | 400 | 300 | 700 |
| Data Overview | 600 | 400 | 1,000 |
| Key Insights | 800 | 600 | 1,400 |
| Visualizations | 500 | 400 | 900 |
| Conclusion | 400 | 300 | 700 |
| Recommendations | 400 | 400 | 800 |
| **TOTAL** | **3,100** | **2,400** | **5,500** |

**Pricing** (as of 2024, subject to change):
- GPT-3.5-turbo: ~$0.008 per report
- GPT-4: ~$0.165 per report

### Generation Time

| Model | Avg. Time | Notes |
|-------|-----------|-------|
| gpt-3.5-turbo | 15-30 sec | Fast, recommended for most use cases |
| gpt-4 | 45-90 sec | Slower but higher quality |
| Fallback | 1-2 sec | Instant, no API calls |

### Optimization Tips

1. **Batch Processing**:
```python
# Process multiple datasets efficiently
for dataset in datasets:
    reports = agent.execute(dataset)
    # Rate limiting handled by retry logic
```

2. **Caching Results**:
```python
from functools import lru_cache

@lru_cache(maxsize=100)
def get_cached_report(dataset_hash):
    return agent.execute(input_data)
```

3. **Parallel Execution** (be mindful of rate limits):
```python
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=3) as executor:
    futures = [executor.submit(agent.execute, data) for data in datasets]
    reports = [f.result() for f in futures]
```

---

## Advanced Features

### 1. Custom Report Sections

Add custom sections by subclassing:

```python
class ExtendedNarrativeAgent(NarrativeAgent):
    def _generate_methodology(self, metadata):
        """Add methodology section."""
        prompt = f"""
        Describe the methodology used for analyzing {metadata['name']}.
        Dataset: {metadata['rows']} rows, {metadata['columns']} columns.
        """
        return self._call_openai(prompt)
    
    def _compile_report(self, *args, **kwargs):
        # Call super to get base report
        base_report = super()._compile_report(*args, **kwargs)
        
        # Add methodology section
        methodology = self._generate_methodology(kwargs['metadata'])
        
        # Insert after data overview
        sections = base_report.split('## 3. Key Insights')
        return f"{sections[0]}\n\n## 3. Methodology\n\n{methodology}\n\n## 4. Key Insights{sections[1]}"
```

### 2. Multi-Language Support

```python
class MultilingualNarrativeAgent(NarrativeAgent):
    def __init__(self, language='english', **kwargs):
        super().__init__(**kwargs)
        self.language = language
    
    def _call_openai(self, prompt):
        # Add language instruction
        multilingual_prompt = f"{prompt}\n\nRespond in {self.language}."
        return super()._call_openai(multilingual_prompt)

# Usage
agent = MultilingualNarrativeAgent(language='Spanish')
```

### 3. Domain-Specific Narratives

```python
FINANCIAL_INSIGHTS_TEMPLATE = """
As a financial analyst, interpret these insights:
{insights}

Focus on:
- Revenue impact
- Cost implications  
- ROI considerations
- Risk factors
"""

class FinancialNarrativeAgent(NarrativeAgent):
    INSIGHTS_TEMPLATE = FINANCIAL_INSIGHTS_TEMPLATE
```

---

## Testing

### Unit Tests

```python
import unittest
from agents.narrative_agent import NarrativeAgent

class TestNarrativeAgent(unittest.TestCase):
    def test_fallback_generation(self):
        """Test report generation without API."""
        agent = NarrativeAgent(api_key=None)
        
        input_data = {
            'dataframe': df,
            'insights': mock_insights,
            'metadata': {'name': 'test', 'rows': 100, 'columns': 5},
            'visualizations': [],
            'statistics': mock_stats
        }
        
        reports = agent.execute(input_data)
        
        self.assertTrue(reports['markdown'].exists())
        with open(reports['markdown']) as f:
            content = f.read()
            self.assertIn('Data Analysis Report', content)
```

### Integration Tests

```python
def test_full_pipeline():
    """Test complete data storytelling pipeline."""
    # 1. Data Understanding
    data_agent = DataUnderstandingAgent()
    clean_data = data_agent.execute('test_data.csv')
    
    # 2. Insights
    insight_agent = InsightAgent()
    insights = insight_agent.execute(clean_data)
    
    # 3. Visualization
    viz_agent = VisualizationAgent()
    charts = viz_agent.execute({'dataframe': clean_data['dataframe'], 'insights': insights})
    
    # 4. Narrative
    narrative_agent = NarrativeAgent()
    reports = narrative_agent.execute({
        'dataframe': clean_data['dataframe'],
        'insights': insights,
        'metadata': clean_data['metadata'],
        'visualizations': charts['files'],
        'statistics': clean_data['statistics']
    })
    
    # Verify
    assert reports['markdown'].exists()
    assert reports['pdf'].exists()
```

---

## Troubleshooting

### Issue: "No module named 'openai'"

**Solution**:
```bash
pip install openai>=1.0.0
```

### Issue: "Invalid API key"

**Solution**:
1. Check `.env` file exists
2. Verify API key format: `sk-...`
3. Test key directly:
```python
from openai import OpenAI
client = OpenAI(api_key='your-key')
client.models.list()  # Should not raise error
```

### Issue: "Rate limit exceeded"

**Solution**:
- Wait a few minutes and retry
- Reduce parallel execution
- Upgrade OpenAI plan
- Increase `retry_delay`:
```python
agent = NarrativeAgent(max_retries=5, retry_delay=5)
```

### Issue: PDF generation fails

**Solution**:
```bash
pip install reportlab>=4.0.0
```

Or disable PDF:
```python
# Modify _save_reports to skip PDF
```

### Issue: Low-quality narratives

**Solutions**:
1. Upgrade to GPT-4:
```python
agent = NarrativeAgent(model='gpt-4')
```

2. Provide more context in metadata:
```python
metadata = {
    'name': 'Q4_sales',
    'rows': 10000,
    'columns': 15,
    'description': 'Quarterly sales data for retail locations',
    'time_period': 'Oct-Dec 2023',
    'business_context': 'Holiday season analysis'
}
```

3. Enhance insights quality (improve InsightAgent output)

---

## API Reference

### NarrativeAgent

#### Constructor

```python
NarrativeAgent(
    api_key: str | None = None,
    model: str = 'gpt-3.5-turbo',
    max_retries: int = 3,
    retry_delay: float = 2.0,
    output_dir: str | Path = 'reports'
)
```

#### Methods

##### execute(input_data: Dict[str, Any]) -> Dict[str, Path]

Generate comprehensive data storytelling report.

**Parameters**:
- `input_data`: Dict containing:
  - `dataframe`: pandas.DataFrame
  - `insights`: Dict from InsightAgent
  - `metadata`: Dict with dataset info
  - `visualizations`: List[Path] to chart files
  - `statistics`: Dict with stats

**Returns**:
- Dict with keys:
  - `'markdown'`: Path to .md file
  - `'pdf'`: Path to .pdf file

**Raises**:
- `AgentException`: If required keys missing or file save fails

##### _call_openai(prompt: str) -> str

Call OpenAI API with retry logic.

**Parameters**:
- `prompt`: Complete prompt text

**Returns**:
- Generated text or fallback message

##### _compile_report(...) -> str

Assemble all sections into final Markdown.

**Returns**:
- Complete Markdown report as string

##### _generate_pdf(markdown_content: str, output_path: Path, ...)

Generate PDF from Markdown content.

**Parameters**:
- `markdown_content`: Markdown text
- `output_path`: Where to save PDF
- `metadata`: Dataset metadata
- `visualizations`: Chart file paths

---

## Changelog

### Version 1.0.0 (2024-01-15)
- Initial release
- 6 structured report sections
- OpenAI GPT-3.5/GPT-4 integration
- Markdown and PDF export
- Fallback template generation
- Retry logic with exponential backoff
- Environment-based configuration

### Future Enhancements
- [ ] HTML export format
- [ ] Interactive visualizations in reports
- [ ] Multi-language support
- [ ] Custom branding/styling
- [ ] Report templates library
- [ ] Streaming generation for long reports
- [ ] Executive summary generation
- [ ] Automated email distribution

---

## Examples

See [example_narrative_agent.py](../example_narrative_agent.py) for complete working examples including:

- Basic usage
- Full 4-agent pipeline integration
- Custom configuration
- Error handling
- Report preview

---

## License

MIT License - See LICENSE file for details.

---

## Support

For issues, questions, or contributions, please contact the development team or open an issue in the project repository.
