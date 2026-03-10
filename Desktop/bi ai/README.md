# AI Data Storytelling Platform

> **LangChain · Groq (LLaMA 3.3 70B) · Streamlit · Python 3.10+**

An end-to-end AI data storytelling application that turns raw CSV / Excel files
into insights, charts, and narratives — powered by the Groq LLM API.

---

## Features

| Feature | Description |
|---|---|
| Dataset upload | CSV and Excel (.xlsx / .xls) |
| AI analysis | Structural + statistical analysis via LLaMA 3.3 70B |
| Insight extraction | Key patterns, anomalies and trends |
| Smart chart generation | Up to **8 charts** — bar, line, histogram, scatter, pie, heatmap |
| Chart explanations | Beginner-friendly AI explanations beneath each chart |
| Correlation heatmap | Always generated when 2+ numeric columns are present |
| Narrative report | Full markdown story, downloadable as `.md` |
| AI chat | Ask free-form questions about your dataset |

---

## Quick Start

### 1 — Install dependencies

```bash
pip install -r requirements.txt
```

### 2 — Set your API key

Create a `.env` file in the project root:

```env
GROQ_API_KEY=gsk_your_key_here
```

Get a free key at https://console.groq.com/keys

### 3 — Launch the app

```bash
streamlit run main.py
```

Open http://localhost:8501 in your browser.

---

## Project Structure

```
bi ai/
├── main.py                       # Streamlit app (entry point)
├── config.py                     # Settings + create_grok_llm() factory
├── logger.py                     # Logging utilities
├── requirements.txt
├── .env.example
│
├── agents/
│   ├── __init__.py               # BaseAgent, AgentException
│   ├── dataframe_agent.py        # LangChain pandas agent (AI chat)
│   └── narrative_agent.py        # LangChain narrative/report agent
│
├── chains/
│   ├── __init__.py
│   ├── analysis_chain.py         # Dataset structural analysis
│   ├── insight_chain.py          # Key insight extraction
│   ├── chart_selection_chain.py  # Select best charts (max 8)
│   ├── explanation_chain.py      # Per-chart AI explanations
│   └── storytelling_chain.py     # Full narrative report
│
├── prompts/
│   ├── analysis_prompt.py
│   ├── insight_prompt.py
│   ├── chart_prompt.py
│   ├── explanation_prompt.py
│   └── storytelling_prompt.py
│
├── tools/
│   ├── data_loader.py            # LangChain BaseTool — CSV/Excel loader
│   ├── chart_generator.py        # LangChain BaseTool — plotly charts
│   └── dataset_manager.py        # Session-scoped dataset registry
│
├── tests/
│   └── test_system.py            # Unit tests (pytest, 23 tests)
│
└── data/
    └── sample_sales.csv          # Sample dataset
```

---

## Architecture

```
Upload dataset
     │
     ▼
DataAnalysisChain          ← pandas stats + LLM narrative
     │
     ▼
InsightGenerationChain     ← key patterns extracted by LLM
     │
     ▼
ChartSelectionChain        ← LLM picks best chart types (max 8)
     │
     ▼
ChartGeneratorTool         ← plotly renders interactive charts
  bar | line | histogram
  scatter | pie | heatmap
     │
     ▼
ChartExplanationChain      ← LLM explains each chart
     │
     ▼
StorytellingChain          ← LLM writes full narrative report
     │
     ▼
DataFrameAgent             ← pandas agent answers free-form questions
```

All AI calls flow through `create_grok_llm()` in `config.py`, which creates a
`langchain_openai.ChatOpenAI` pointing at `https://api.groq.com/openai/v1` with
`model="llama-3.3-70b-versatile"`.

---

## Chart Types

| Type | When used |
|---|---|
| **Bar** | Categorical vs numeric variable |
| **Line** | Time / date variable trends |
| **Histogram** | Single numeric column distribution |
| **Scatter** | Two numeric variables |
| **Pie** | Category proportions (≤ 8 categories) |
| **Heatmap** | Correlation matrix for numeric columns |

The AI selects the most appropriate charts automatically. A correlation heatmap
is always added when the dataset contains 2 or more numeric columns.

---

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `GROQ_API_KEY` | **Yes** | Groq API key (free at console.groq.com) |
| `LOG_LEVEL` | No | `DEBUG` / `INFO` (default `INFO`) |

---

## Running Tests

```bash
pytest tests/ -v
```

23 unit tests, all passing. No live API calls — LLMs are fully mocked.

---

## License

MIT — see [LICENSE](LICENSE).

│
├── tools/
│   ├── data_loader.py         # LangChain BaseTool — CSV/Excel loader
│   ├── chart_generator.py     # LangChain BaseTool — matplotlib/plotly
│   └── dataset_manager.py     # Session-scoped dataset registry
│
├── tests/
│   └── test_system.py         # Integration tests (pytest)
│
└── data/
    └── sample_sales.csv       # Sample dataset
```

---

## Architecture

```
Upload dataset
     │
     ▼
DataAnalysisChain          ← pandas stats + Grok narrative
     │
     ▼
InsightGenerationChain     ← key patterns extracted by Grok
     │
     ▼
ChartSelectionChain        ← Grok picks best 3–5 chart types
     │
     ▼
ChartGeneratorTool         ← matplotlib/plotly renders charts
     │
     ▼
ChartExplanationChain      ← Grok explains each chart
     │
     ▼
StorytellingChain          ← Grok writes full narrative report
     │
     ▼
DataFrameAgent             ← pandas agent answers free-form questions
```

All AI calls flow through `create_grok_llm()` in `config.py`, which creates a
`langchain_openai.ChatOpenAI` pointing at `https://api.x.ai/v1` with
`model="grok-2"`.

---

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `XAI_API_KEY` | **Yes** | xAI API key for Grok |
| `LOG_LEVEL` | No | `DEBUG` / `INFO` (default `INFO`) |

---

## Running Tests

```bash
pytest tests/ -v
```

---

## License

MIT — see [LICENSE](LICENSE).
