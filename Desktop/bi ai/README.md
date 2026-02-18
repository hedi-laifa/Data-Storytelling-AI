# Automated Data Storytelling System

An end-to-end autonomous AI system that transforms raw data into professional, insightful reports with zero manual intervention.

## ��� Overview

This project implements a **5-agent system** that automates the complete data analysis workflow:

```
                    OrchestratorAgent
                   (Pipeline Manager)
                           │
      ┌────────────────────┼────────────────────┐
      │                    │                    │
      ▼                    ▼                    ▼
Raw Data → Clean Data → Insights → Visualizations → AI Reports
  (CSV)    (Validated)  (Statistics)   (Charts)      (MD/PDF)
```

### Key Features

✅ **Fully Autonomous**: Load data → Generate reports (no human intervention)  
✅ **AI-Powered Narratives**: GPT-3.5/GPT-4 for natural, engaging storytelling  
✅ **Comprehensive Analysis**: 20+ statistical tests, correlation, trends, outliers  
✅ **Professional Visualizations**: 5 chart types (static + interactive)  
✅ **Multi-Format Output**: Markdown, PDF, PNG, HTML  
✅ **Production Ready**: Full test coverage, error handling, logging  

---

## ���️ Architecture

### Four Specialized Agents

#### 1. **DataUnderstandingAgent** 
��� *Data Loading & Preprocessing*

- Load CSV/Excel files
- Detect and convert data types
- Handle missing values (mean/median/mode/drop)
- Remove duplicates
- Quality metrics and validation

**Input**: File path (CSV/Excel)  
**Output**: Clean DataFrame + metadata + statistics

[Full Documentation](docs/DATA_UNDERSTANDING_AGENT.md)

---

#### 2. **InsightAgent** 
��� *Statistical Analysis & Pattern Discovery*

- Summary statistics (mean, median, std, quartiles)
- Correlation analysis (Pearson, Spearman, Kendall)
- Trend detection (linear regression, time series)
- Outlier detection (IQR, Z-score, Isolation Forest)
- Pattern identification (distribution tests, categorical analysis)
- Insight ranking by importance

**Input**: Clean DataFrame + metadata  
**Output**: Ranked insights + correlations + trends + outliers + patterns

[Full Documentation](docs/INSIGHT_AGENT.md)

---

#### 3. **VisualizationAgent** 
��� *Automatic Chart Generation*

- Correlation heatmaps (annotated)
- Histograms with KDE (distribution analysis)
- Box plots (outlier visualization)
- Bar charts (categorical analysis)
- Time series plots (trend visualization)
- Both static (PNG) and interactive (HTML) formats

**Input**: DataFrame + insights  
**Output**: 5-10 charts (PNG/HTML)

[Full Documentation](docs/VISUALIZATION_AGENT.md)

---

#### 4. **NarrativeAgent** 
��� *AI-Powered Report Generation*

- OpenAI GPT integration for natural language generation
- 6 structured report sections:
  1. Introduction (context and scope)
  2. Data Overview (structure and quality)
  3. Key Insights (findings and implications)
  4. Visualization Analysis (chart interpretation)
  5. Conclusion (summary and limitations)
  6. Recommendations (actionable next steps)
- Markdown and PDF export
- Fallback templates (works without API key)
- Retry logic for API resilience

**Input**: DataFrame + insights + visualizations + metadata  
**Output**: Professional reports (MD + PDF)

[Full Documentation](docs/NARRATIVE_AGENT.md)

---

#### 5. **OrchestratorAgent** 
🎯 *Pipeline Coordination & Workflow Management*

- Initialize and manage all 4 agents
- Control execution flow between agents
- Validate outputs at each stage
- Pass data between pipeline stages
- Handle errors gracefully
- Comprehensive logging
- Flexible configuration (enable/disable stages)

**Input**: File path (CSV/Excel)  
**Output**: Complete results including DataFrame, insights, visualizations, and reports

**Key Method**: `run_pipeline(file_path)` - Execute the complete autonomous workflow

[Full Documentation](docs/ORCHESTRATOR_AGENT.md)

---
## 🎯 AnalysisPipeline (Simplified Interface)

For even simpler usage, the **AnalysisPipeline** class provides a clean, minimal API:

```python
from pipeline import AnalysisPipeline

# Create pipeline
pipeline = AnalysisPipeline(output_dir='reports')

# Execute complete analysis with one line
report = pipeline.execute('data/sales.csv')

print(f"✅ Report: {report}")
```

**Features**:
- ✨ **Simple API**: Just `pipeline.execute(file_path)`
- 📊 **Batch processing**: `execute_batch([file1, file2, ...])`
- ⚡ **Quick mode**: Skip viz/narratives for fast analysis
- 📈 **Statistics tracking**: Automatic execution metrics
- 🔧 **Builder pattern**: Fluent configuration interface

**Examples**:

```python
# Quick mode (analysis only, no visualizations/narratives)
from pipeline import create_pipeline
pipeline = create_pipeline('output', quick_mode=True)
report = pipeline.execute('data.csv')

# Builder pattern
from pipeline import PipelineBuilder
pipeline = (PipelineBuilder()
    .with_output_dir('reports')
    .with_visualizations()
    .without_narratives()
    .build())

# Batch processing
results = pipeline.execute_batch(['data1.csv', 'data2.csv'])
print(f"Processed {results['successful']}/{results['total']} files")

# Track statistics
stats = pipeline.get_statistics()
print(f"Success rate: {stats['success_rate']:.1%}")
```

See [example_pipeline.py](example_pipeline.py) for complete examples.

---
## ��� Quick Start

### Installation

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

Required packages:
- pandas>=2.0.0, numpy>=1.24.0, scipy>=1.10.0
- scikit-learn>=1.3.0, matplotlib>=3.7.0, seaborn>=0.12.0
- plotly>=5.14.0, openpyxl>=3.1.0
- openai>=1.0.0, python-dotenv>=1.0.0, reportlab>=4.0.0
- streamlit>=1.28.0 (for web interface)

2. **Configure OpenAI API** (optional but recommended):
```bash
# Copy template
cp .env.example .env

# Edit .env and add your API key
# OPENAI_API_KEY=sk-your-key-here
```

---

### 🌐 Web Interface (Easiest!)

**Launch the browser-based UI** - No coding required:

```bash
streamlit run app.py
```

Then open your browser to `http://localhost:8501`

**Features:**
- 📤 Drag & drop file upload
- 👁️ Interactive dataset preview
- ⚙️ Point-and-click configuration
- 📊 Live visualizations
- 📄 One-click report downloads
- 🎯 Demo mode with sample data

Perfect for:
- Non-technical users
- Quick data exploration
- Presentations and demos
- Interactive analysis

See [docs/STREAMLIT_GUIDE.md](docs/STREAMLIT_GUIDE.md) for complete web UI documentation.

---

### Basic Usage - Complete Pipeline

```python
from agents import (
    DataUnderstandingAgent,
    InsightAgent,
    VisualizationAgent,
    NarrativeAgent
)

# Stage 1: Load and clean data
data_agent = DataUnderstandingAgent()
clean_data = data_agent.execute('data/sales.csv')

# Stage 2: Extract insights
insight_agent = InsightAgent()
insights = insight_agent.execute(clean_data)

# Stage 3: Generate visualizations
viz_agent = VisualizationAgent(output_dir='charts')
visualizations = viz_agent.execute({
    'dataframe': clean_data['dataframe'],
    'insights': insights
})

# Stage 4: Create narrative report
narrative_agent = NarrativeAgent(output_dir='reports')
reports = narrative_agent.execute({
    'dataframe': clean_data['dataframe'],
    'insights': insights,
    'metadata': clean_data['metadata'],
    'visualizations': visualizations['files'],
    'statistics': clean_data['statistics']
})

print(f"✅ Analysis complete!")
print(f"��� Charts: {len(visualizations['files'])}")
print(f"��� Report: {reports['markdown']}")
```

---

## ��� Project Structure

```
bi ai/
├── agents/
│   ├── __init__.py
│   ├── data_understanding.py      # Data preprocessing
│   ├── insight_agent.py           # Statistical analysis
│   ├── visualization_agent.py     # Chart generation
│   ├── narrative_agent.py         # Report generation
│   └── orchestrator_agent.py      # Pipeline coordinator
├── pages/                          # Streamlit multi-page app
│   ├── 1_📊_Demo_Mode.py          # Sample data exploration
│   └── 2_📚_Documentation.py      # User guide & docs
├── tests/
│   └── test_system.py             # Comprehensive test suite
├── docs/
│   ├── DATA_UNDERSTANDING_AGENT.md
│   ├── INSIGHT_AGENT.md
│   ├── VISUALIZATION_AGENT.md
│   ├── NARRATIVE_AGENT.md
│   ├── ORCHESTRATOR_AGENT.md
│   ├── PIPELINE.md
│   └── STREAMLIT_GUIDE.md         # Web UI documentation
├── examples/
│   ├── example_data_understanding.py
│   ├── example_insight_agent.py
│   ├── example_visualization_agent.py
│   ├── example_narrative_agent.py
│   └── example_orchestrator_agent.py
├── app.py                         # Streamlit web interface (main)
├── pipeline.py                    # AnalysisPipeline (simplified interface)
├── example_pipeline.py            # Pipeline examples
├── requirements.txt               # Dependencies
├── .env.example                   # API key template
└── README.md                      # This file
```
```

---

## ��� Testing

Run comprehensive test suite:

```bash
python -m pytest tests/ -v
```

Or use unittest:

```bash
python -m unittest tests.test_system
```

**Test Coverage**: 81 unit tests across all 5 agents + pipeline

---

## ��� Example Output

### Generated Report Structure

```markdown
# Data Analysis Report: Sales Data
Generated on 2024-01-15 14:30:00

## 1. Introduction
Analysis scope and objectives...

## 2. Data Overview
Dataset structure, quality metrics...

## 3. Key Insights
Top findings with statistical significance...

## 4. Visualization Analysis
Chart interpretations...

## 5. Conclusion
Summary and limitations...

## 6. Recommendations
Actionable next steps...
```

### Sample Visualizations

1. **Correlation Heatmap**: All variable relationships
2. **Distribution Plots**: Histograms with KDE
3. **Box Plots**: Outlier visualization
4. **Bar Charts**: Categorical analysis
5. **Time Series**: Trend analysis

---

## ��� Documentation
- [AnalysisPipeline](pipeline.py) - **Simplest usage** (see example_pipeline.py)
- [OrchestratorAgent](docs/ORCHESTRATOR_AGENT.md) - Complete pipeline automation
- [DataUnderstandingAgent](docs/DATA_UNDERSTANDING_AGENT.md)
- [InsightAgent](docs/INSIGHT_AGENT.md)
- [VisualizationAgent](docs/VISUALIZATION_AGENT.md)
- [NarrativeAgent](docs/NARRATIVE_AGENT.md)

---

## ��� Troubleshooting

**"No module named 'openai'"**
```bash
pip install openai>=1.0.0
```

**"Invalid API key"**
- Check `.env` file exists
- Verify key format: `sk-...`

**PDF generation fails**
```bash
pip install reportlab>=4.0.0
```

---

## ��� License

MIT License - See LICENSE file for details.

---

## ��� Roadmap

### Completed ✅
- [x] DataUnderstandingAgent
- [x] InsightAgent  
- [x] VisualizationAgent
- [x] NarrativeAgent
- [x] OrchestratorAgent - Complete pipeline automation
- [x] AnalysisPipeline - **Simplified interface**
- [x] Web UI (Streamlit) - **Browser-based interface**
- [x] Full test coverage (81 tests)
- [x] Comprehensive documentation

### Planned 🔮
- [ ] Database connectors (SQL, MongoDB)
- [ ] Real-time streaming analysis
- [ ] Multi-language support (i18n)
- [ ] Cloud deployment guides (AWS, Azure, GCP)
- [ ] Custom report templates
- [ ] API server (REST/GraphQL)

---

**Made with ❤️ for automated data storytelling**
