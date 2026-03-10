"""
AI Data Storytelling Platform — main.py
Streamlit web application powered by LangChain + Grok (xAI).

Workflow
--------
1. Upload a CSV or Excel dataset.
2. View the dataset summary (rows, columns, dtypes, missing values).
3. Run the full AI analysis pipeline:
   a. DataAnalysisChain      — structural + statistical analysis
   b. InsightGenerationChain — key insight extraction
   c. ChartSelectionChain    — selects ≤5 most impactful charts
   d. ChartGeneratorTool     — renders the charts
   e. ChartExplanationChain  — beginner-friendly chart explanations
   f. StorytellingChain      — full narrative report
4. Explore results in tabs.
5. Ask free-form questions via AI Chat (DataFrameAgent, max 1 chart/question).

Run
---
    streamlit run main.py

Environment
-----------
    XAI_API_KEY=<your-xai-key>   # required — set in .env or shell
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import List

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

# ── Project imports ──────────────────────────────────────────────────────────
from config import Config, create_grok_llm
from tools.dataset_manager import DatasetManager
from tools.chart_generator import ChartGeneratorTool
from chains.analysis_chain import DataAnalysisChain
from chains.insight_chain import InsightGenerationChain
from chains.chart_selection_chain import ChartSelectionChain
from chains.explanation_chain import ChartExplanationChain
from chains.storytelling_chain import StorytellingChain
from agents.dataframe_agent import DataFrameAgent

load_dotenv()

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Data Storytelling — Grok",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """<style>
    .main-title   { font-size:2.6rem;font-weight:800;color:#1f77b4;text-align:center; }
    .sub-title    { font-size:1.1rem;color:#666;text-align:center;margin-bottom:1.5rem; }
    .insight-card { background:#f6fff6;border-left:4px solid #28a745;
                    padding:.8rem 1rem;border-radius:.4rem;margin:.4rem 0; }
    </style>""",
    unsafe_allow_html=True,
)


# ╔══════════════════════════════════════════════════════════════════════════════
# ║  Session & helpers
# ╚══════════════════════════════════════════════════════════════════════════════

def _init_session() -> None:
    defaults = {
        "df": None, "dataset_name": None, "session_id": None,
        "analysis": None, "insights": None,
        "charts": [], "explanations": [], "narrative": None,
        "chat_history": [], "llm": None, "chat_agent": None,
        "dataset_mgr": DatasetManager(),
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def _reset_session() -> None:
    for k in ["df","dataset_name","session_id","analysis","insights","narrative","chat_agent"]:
        st.session_state[k] = None
    for k in ["charts","explanations","chat_history"]:
        st.session_state[k] = []
    st.session_state["dataset_mgr"].clear()


def _get_llm():
    if st.session_state["llm"] is None:
        st.session_state["llm"] = create_grok_llm()
    return st.session_state["llm"]


def _load_file(uploaded_file) -> pd.DataFrame:
    name = uploaded_file.name.lower()
    if name.endswith(".csv"):
        return pd.read_csv(uploaded_file)
    if name.endswith((".xlsx", ".xls")):
        return pd.read_excel(uploaded_file)
    raise ValueError(f"Unsupported format: {uploaded_file.name}")


def _dataset_summary(df: pd.DataFrame) -> dict:
    return {
        "rows": df.shape[0],
        "columns": df.shape[1],
        "numeric_cols": df.select_dtypes(include="number").columns.tolist(),
        "categorical_cols": df.select_dtypes(include="object").columns.tolist(),
        "missing_total": int(df.isna().sum().sum()),
        "dtypes": df.dtypes.astype(str).to_dict(),
    }


# ╔══════════════════════════════════════════════════════════════════════════════
# ║  Pipeline
# ╚══════════════════════════════════════════════════════════════════════════════

def _run_pipeline(df: pd.DataFrame, dataset_name: str, session_id: str) -> None:
    """Execute the 5-step LangChain + Grok analysis pipeline."""
    llm = _get_llm()
    charts_dir = str(Config.CHARTS_DIR / f"session_{session_id}")
    status = st.status("Running AI analysis pipeline…", expanded=True)

    # Step 1 — dataset analysis
    status.write("**Step 1/5** — Analysing dataset structure with Grok…")
    analysis = DataAnalysisChain(llm).analyze(df, dataset_name)
    st.session_state["analysis"] = analysis
    if not analysis.get("success"):
        status.update(label=f"Analysis failed: {analysis.get('error')}", state="error")
        return

    # Step 2 — insight generation
    status.write("**Step 2/5** — Generating key insights…")
    insights = InsightGenerationChain(llm).generate_insights(analysis)
    st.session_state["insights"] = insights

    # Step 3 — chart selection + generation (max 5)
    status.write("**Step 3/5** — Selecting and rendering charts (max 5)…")
    metadata = {
        "file_name": dataset_name,
        "num_rows": df.shape[0],
        "num_columns": df.shape[1],
        "numeric_columns": df.select_dtypes(include="number").columns.tolist(),
        "categorical_columns": df.select_dtypes(include="object").columns.tolist(),
        "columns": df.columns.tolist(),
    }
    selection = ChartSelectionChain(llm).select_charts(analysis, insights, metadata)
    chart_tool = ChartGeneratorTool()
    chart_tool.dataframe = df
    generated: List[dict] = []
    if selection.get("success") and selection.get("charts"):
        for spec in selection["charts"][: Config.MAX_CHARTS_PER_DATASET]:
            res = chart_tool._run(
                chart_type=spec.get("chart_type", "bar"),
                title=spec.get("title", "Chart"),
                x_variable=spec.get("x_variable", df.columns[0]),
                y_variable=spec.get("y_variable"),
                output_dir=charts_dir,
            )
            if res.get("success"):
                generated.append(res)

    # Always add a correlation heatmap if dataset has numeric columns
    if df.select_dtypes(include="number").shape[1] >= 2:
        heatmap_res = chart_tool._run(
            chart_type="heatmap",
            title="Correlation Heatmap",
            output_dir=charts_dir,
        )
        if heatmap_res.get("success"):
            generated.append(heatmap_res)

    st.session_state["charts"] = generated

    # Step 4 — chart explanations
    status.write("**Step 4/5** — Explaining charts…")
    expl_chain = ChartExplanationChain(llm)
    ctx = analysis.get("analysis", "")
    explanations = [expl_chain.explain_chart(c, ctx) for c in generated]
    st.session_state["explanations"] = explanations

    # Step 5 — narrative report
    status.write("**Step 5/5** — Writing narrative report…")
    narrative = StorytellingChain(llm).create_narrative(
        dataset_metadata=metadata,
        analysis_result=analysis,
        insights_result=insights,
        chart_results=generated,
        explanations=explanations,
    )
    st.session_state["narrative"] = narrative

    # Initialise chat agent
    agent = DataFrameAgent(llm)
    agent.load_dataframe(df, session_id)
    st.session_state["chat_agent"] = agent

    status.update(label="✅ Analysis complete!", state="complete", expanded=False)
    st.success("Analysis complete — explore the tabs below.")


# ╔══════════════════════════════════════════════════════════════════════════════
# ║  Tab renderers
# ╚══════════════════════════════════════════════════════════════════════════════

def _tab_summary(df: pd.DataFrame) -> None:
    s = _dataset_summary(df)
    st.subheader("Dataset Overview")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Rows", f"{s['rows']:,}")
    c2.metric("Columns", s["columns"])
    c3.metric("Missing Values", f"{s['missing_total']:,}")
    c4.metric("Numeric Cols", len(s["numeric_cols"]))
    st.markdown("#### Column Types")
    st.dataframe(
        pd.DataFrame({"Column": list(s["dtypes"]), "Type": list(s["dtypes"].values())}),
        use_container_width=True, hide_index=True,
    )
    st.markdown("#### Sample Data")
    st.dataframe(df.head(10), use_container_width=True)
    st.markdown("#### Descriptive Statistics")
    st.dataframe(df.describe(include="all").round(3), use_container_width=True)


def _tab_analysis() -> None:
    analysis = st.session_state.get("analysis")
    insights = st.session_state.get("insights")
    if analysis is None:
        st.info("Click **🚀 Run Full Analysis** in the sidebar to start.")
        return
    st.subheader("AI Dataset Analysis")
    if analysis.get("success"):
        with st.expander("Full Analysis Report", expanded=True):
            st.markdown(analysis["analysis"])
    else:
        st.error(f"Analysis error: {analysis.get('error')}")
    if insights and insights.get("insights"):
        st.subheader("Key Insights")
        st.markdown(
            f'<div class="insight-card">{insights["insights"]}</div>',
            unsafe_allow_html=True,
        )


def _tab_charts() -> None:
    charts = st.session_state.get("charts", [])
    explanations = st.session_state.get("explanations", [])
    if not charts:
        st.info("Run the analysis pipeline first." if st.session_state.get("analysis") is None
                else "No charts were generated for this dataset.")
        return
    st.subheader(f"Charts — {len(charts)} generated  (max {Config.MAX_CHARTS_PER_DATASET})")
    for i, chart in enumerate(charts):
        title = chart.get("title", f"Chart {i + 1}")
        chart_type = chart.get("chart_type", "").capitalize()
        st.markdown(f"#### {title}")
        displayed = False
        for candidate in [chart.get("html_path",""), chart.get("file_path","")]:
            if candidate and Path(candidate).exists() and candidate.endswith(".html"):
                with open(candidate, "r", encoding="utf-8") as fh:
                    st.components.v1.html(fh.read(), height=480, scrolling=True)
                displayed = True
                break
        if not displayed:
            for candidate in [chart.get("png_path",""), chart.get("file_path","")]:
                if candidate and Path(candidate).exists():
                    st.image(candidate, use_column_width=True)
                    displayed = True
                    break
        if not displayed:
            st.warning(f"Chart file not found: **{title}**")
        if i < len(explanations) and explanations[i].get("explanation"):
            st.info(explanations[i]["explanation"])
        st.divider()


def _tab_chat(df: pd.DataFrame) -> None:
    st.subheader("AI Chat — Ask Anything About Your Data")
    st.caption(
        f"Powered by Grok · max **{Config.MAX_CHARTS_PER_QUESTION} chart** per question · "
        "Only the active dataset is used."
    )
    if st.session_state.get("chat_agent") is None:
        if st.button("🤖 Initialise Chat Agent"):
            llm = _get_llm()
            agent = DataFrameAgent(llm)
            agent.load_dataframe(df, st.session_state.get("session_id",""))
            st.session_state["chat_agent"] = agent
            st.success("Chat agent ready!")
            st.rerun()
        st.info("Initialised automatically after **Run Full Analysis**, or click above.")
        return
    with st.expander("💡 Example Questions", expanded=False):
        st.markdown("""
- Which region has the highest sales?
- What is the average profit margin?
- Show the distribution of order quantities *(generates a chart)*
- What are the top 5 products by revenue?
- Show sales trend over time *(generates a chart)*
        """)
    for msg in st.session_state["chat_history"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("chart_path") and Path(msg["chart_path"]).exists():
                st.image(msg["chart_path"], use_column_width=True)
    if prompt := st.chat_input("Ask a question about your data…"):
        st.session_state["chat_history"].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("Analysing…"):
                result = st.session_state["chat_agent"].ask(prompt)
            if result.get("success"):
                st.markdown(result["answer"])
                rec = {"role": "assistant", "content": result["answer"]}
                if result.get("chart_path") and Path(result["chart_path"]).exists():
                    st.image(result["chart_path"], use_column_width=True)
                    rec["chart_path"] = result["chart_path"]
                st.session_state["chat_history"].append(rec)
            else:
                err = f"⚠️ {result.get('error','Unknown error')}"
                st.error(err)
                st.session_state["chat_history"].append({"role":"assistant","content":err})


def _tab_narrative() -> None:
    narrative = st.session_state.get("narrative")
    if narrative is None:
        st.info("Run the full analysis to generate the narrative report.")
        return
    st.subheader("Narrative Report")
    report = narrative.get("report") or narrative.get("narrative","")
    if report:
        st.markdown(report)
        st.download_button(
            label="📥 Download Report (.md)",
            data=report,
            file_name=f"report_{st.session_state.get('dataset_name','data')}.md",
            mime="text/markdown",
        )
    else:
        st.error(f"Report generation failed: {narrative.get('error','Unknown error')}")


# ╔══════════════════════════════════════════════════════════════════════════════
# ║  Entry point
# ╚══════════════════════════════════════════════════════════════════════════════

def main() -> None:
    _init_session()

    st.markdown('<div class="main-title">📊 AI Data Storytelling Platform</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Upload a dataset · AI insights, charts & narrative · '
                'Powered by <b>Grok (xAI)</b> via LangChain</div>',
                unsafe_allow_html=True)
    st.divider()

    # ── Sidebar ───────────────────────────────────────────────────────────────
    run_pipeline = False
    with st.sidebar:
        st.markdown("## 📁 Dataset Upload")
        uploaded = st.file_uploader(
            "Upload CSV or Excel",
            type=["csv","xlsx","xls"],
            help="Each upload clears the previous session.",
        )
        if uploaded:
            if st.session_state.get("dataset_name") != uploaded.name:
                _reset_session()
                try:
                    df = _load_file(uploaded)
                    st.session_state["df"] = df
                    st.session_state["dataset_name"] = uploaded.name
                    st.session_state["session_id"] = datetime.now().strftime("%Y%m%d_%H%M%S")
                    st.success(f"✅ Loaded **{uploaded.name}**")
                    st.info(f"Rows: {df.shape[0]:,}  |  Columns: {df.shape[1]}")
                except Exception as exc:
                    st.error(f"Failed to load: {exc}")

        if st.session_state["df"] is not None:
            st.divider()
            run_pipeline = st.button("🚀 Run Full Analysis", type="primary",
                                    use_container_width=True)
            st.divider()
            st.markdown("## ℹ️ Active Dataset")
            _df = st.session_state["df"]
            st.write(f"**File:** {st.session_state['dataset_name']}")
            st.write(f"**Rows:** {_df.shape[0]:,}  |  **Cols:** {_df.shape[1]}")
        else:
            st.info("⬆️ Upload a dataset to begin.")

    # ── No dataset ────────────────────────────────────────────────────────────
    if st.session_state["df"] is None:
        _, col, _ = st.columns([1,2,1])
        with col:
            st.markdown("""
### Getting Started
1. **Upload** a CSV or Excel file using the sidebar.
2. Click **🚀 Run Full Analysis**.
3. Explore results across five tabs.
4. Use **AI Chat** to ask free-form questions.

---
**Setup:** add `XAI_API_KEY=xai-...` to a `.env` file.
            """)
        return

    df = st.session_state["df"]

    if run_pipeline:
        _run_pipeline(df, st.session_state["dataset_name"], st.session_state["session_id"])

    t1,t2,t3,t4,t5 = st.tabs([
        "📋 Dataset Summary",
        "🔍 Analysis & Insights",
        "📊 Charts",
        "💬 AI Chat",
        "📖 Narrative Report",
    ])
    with t1: _tab_summary(df)
    with t2: _tab_analysis()
    with t3: _tab_charts()
    with t4: _tab_chat(df)
    with t5: _tab_narrative()


if __name__ == "__main__":
    main()
