# AI Data Storytelling Platform

> **LangChain + Grok (xAI) · Streamlit · Python 3.10+**

An end-to-end AI data storytelling application that turns raw CSV / Excel files
into insights, charts, and narratives powered by the Grok-2 LLM via xAI.

---

## Features

| Feature | Description |
|---|---|
| Dataset upload | CSV and Excel (.xlsx / .xls) |
| AI analysis | Structural + statistical analysis via Grok |
| Insight extraction | Key patterns and anomalies |
| Chart generation | Up to 5 charts (bar, line, histogram, scatter) |
| Chart explanations | Beginner-friendly AI explanations per chart |
| Narrative report | Full markdown story downloadable as .md |
| AI chat | Ask free-form questions about the dataset |

---

## Quick Start

### 1 — Install dependencies

```bash
pip install -r requirements.txt
```

### 2 — Set your API key

Create a `.env` file in the project root:

```env
XAI_API_KEY=xai-your-key-here
```

Get your key at https://console.x.ai/

### 3 — Launch the app

```bash
streamlit run main.py
```

Open http://localhost:8501 in your browser.

---

## Project Structure

```
bi ai/
├── main.py                    # Streamlit app (entry point)
├── config.py                  # Settings + create_grok_llm() factory
├── logger.py                  # Logging utilities
├── requirements.txt
├── .env.example
│
├── agents/
│   ├── __init__.py            # BaseAgent, AgentException
│   ├── dataframe_agent.py     # LangChain pandas agent (AI chat)
│   └── narrative_agent.py     # LangChain narrative/report agent
│
├── chains/
│   ├── __init__.py
│   ├── analysis_chain.py      # Dataset structural analysis
│   ├── insight_chain.py       # Key insight extraction
│   ├── chart_selection_chain.py  # Select best charts (max 5)
│   ├── explanation_chain.py   # Per-chart AI explanations
│   └── storytelling_chain.py  # Full narrative report
│
├── prompts/
│   ├── analysis_prompt.py
│   ├── insight_prompt.py
│   ├── chart_prompt.py
│   ├── explanation_prompt.py
│   └── storytelling_prompt.py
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
