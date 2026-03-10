"""
DataFrame Agent — agents/dataframe_agent.py

LangChain pandas DataFrame agent that lets users ask natural language
questions about a loaded dataset, powered by Grok (xAI) as the LLM.

Key constraints (per project spec):
  • Maximum 1 chart per question
  • Each dataset load resets all state (session isolation)
  • Charts are generated only when the user explicitly requests one

Usage::

    from config import create_grok_llm
    from agents.dataframe_agent import DataFrameAgent

    llm   = create_grok_llm()
    agent = DataFrameAgent(llm)
    agent.load_dataframe(df, session_id="abc123")

    result = agent.ask("Which region has the highest sales?")
    # result["answer"] → str
    # result["chart_path"] → str | None  (only when user asked for a chart)
"""

from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional

import matplotlib
matplotlib.use("Agg")           # non-interactive backend — set before pyplot
import matplotlib.pyplot as plt  # noqa: E402 — must follow matplotlib.use()
import pandas as pd

from langchain_openai import ChatOpenAI
try:
    from langchain_experimental.agents import create_pandas_dataframe_agent
    _PANDAS_AGENT_AVAILABLE = True
except Exception:
    _PANDAS_AGENT_AVAILABLE = False
    create_pandas_dataframe_agent = None  # type: ignore[assignment]

from config import Config

# Keywords that signal the user wants a visual output
_VISUAL_KEYWORDS: tuple = (
    "chart",
    "plot",
    "graph",
    "visual",
    "histogram",
    "bar chart",
    "line chart",
    "show me",
    "display",
    "draw",
    "visualize",
    "visualise",
)


class DataFrameAgent:
    """
    Conversational agent for querying and exploring a pandas DataFrame.

    Built on top of LangChain's ``create_pandas_dataframe_agent`` with Grok
    as the inference engine.

    Constraints enforced here:
    - **1 chart maximum per question** (chart generation is opt-in, triggered
      only by explicit visualization keywords in the user's question).
    - **Session isolation**: calling ``load_dataframe`` resets the internal
      agent so that previous dataset context cannot bleed into the new session.
    """

    def __init__(self, llm: ChatOpenAI) -> None:
        """
        Args:
            llm: ChatOpenAI instance configured for Grok.
                 Use ``config.create_grok_llm()`` to create one.
        """
        self.llm = llm
        self.df: Optional[pd.DataFrame] = None
        self._agent = None
        self._session_id: str = ""
        self._chart_dir: Path = Config.CHARTS_DIR
        self._chart_dir.mkdir(parents=True, exist_ok=True)

    # ── Dataset loading ────────────────────────────────────────────────────

    def load_dataframe(self, df: pd.DataFrame, session_id: str = "") -> None:
        """
        Load a new DataFrame and (re-)initialise the LangChain agent.

        Calling this method discards any previous DataFrame and agent state,
        ensuring that the agent only has access to the current dataset.

        Args:
            df:         The pandas DataFrame the agent should analyse.
            session_id: Optional unique identifier used to scope chart file
                        names for this session.  Defaults to a timestamp.
        """
        self.df = df.copy()
        self._session_id = session_id or datetime.now().strftime("%Y%m%d_%H%M%S")

        if not _PANDAS_AGENT_AVAILABLE:
            # langchain_experimental.agents couldn't be loaded (Python 3.14+
            # incompatibility with spacy/pydantic v1). Chat answers will fall
            # back to direct LLM calls in ask().
            self._agent = None
            return

        # Build the LangChain pandas agent
        self._agent = create_pandas_dataframe_agent(
            llm=self.llm,
            df=self.df,
            agent_type="tool-calling",
            verbose=False,
            allow_dangerous_code=True,
            max_iterations=15,
            handle_parsing_errors=True,
            prefix=(
                "You are an expert data analyst. "
                "Answer all questions accurately using only the provided dataset. "
                "Always reference actual column names and real data values in your answers. "
                "Do NOT generate a chart unless the user explicitly asks for a visualisation. "
                "When you do generate a chart, produce exactly one chart, "
                "save it to the path provided in the user instruction, "
                "and call plt.close() immediately after saving."
            ),
        )

    # ── Question answering ─────────────────────────────────────────────────

    def ask(self, question: str) -> Dict[str, Any]:
        """
        Answer a natural language question about the loaded dataset.

        If the question contains visualisation keywords (e.g. "chart", "plot"),
        the agent is instructed to save exactly one chart to disk and the path
        is included in the returned dict.

        Args:
            question: The user's natural language question.

        Returns:
            On success::

                {
                    "success":    True,
                    "question":   str,
                    "answer":     str,
                    "chart_path": str | None,  # path to saved chart, if any
                }

            On failure::

                {
                    "success": False,
                    "question": str,
                    "error":   str,
                }
        """
        if not self.is_ready():
            return {
                "success": False,
                "error": "No dataset loaded. Please upload a dataset first.",
                "question": question,
            }

        wants_chart = self._wants_visualization(question)

        if wants_chart:
            # Build a unique chart file path scoped to this session
            chart_path = (
                self._chart_dir
                / f"chat_{self._session_id}_{datetime.now().strftime('%H%M%S')}.png"
            )
            instruction = (
                f" Save the chart to '{chart_path}' using plt.savefig(). "
                "Call plt.close() immediately after saving. "
                "Generate exactly one chart and nothing else."
            )
            full_question = question + instruction
        else:
            full_question = question + "  Respond with text only; do not generate any charts."
            chart_path = None

        try:
            if self._agent is None:
                # Fallback: direct LLM answer without pandas agent
                from langchain_core.messages import HumanMessage, SystemMessage
                sample = self.df.head(20).to_string() if self.df is not None else ""
                msgs = [
                    SystemMessage(content="You are an expert data analyst."),
                    HumanMessage(content=f"Dataset sample:\n{sample}\n\nQuestion: {question}"),
                ]
                response = self.llm.invoke(msgs)
                return {"success": True, "question": question, "answer": response.content, "chart_path": None}

            response = self._agent.invoke({"input": full_question})["output"]
            result: Dict[str, Any] = {
                "success":  True,
                "question": question,
                "answer":   str(response),
            }
            # Only include chart_path when the file was actually written
            if wants_chart and chart_path and Path(chart_path).exists():
                result["chart_path"] = str(chart_path)
            return result

        except Exception as exc:
            return {
                "success":  False,
                "question": question,
                "error":    str(exc),
            }

    # ── Helpers ────────────────────────────────────────────────────────────

    def is_ready(self) -> bool:
        """Return True when a DataFrame has been loaded into the agent."""
        return self.df is not None

    def _wants_visualization(self, question: str) -> bool:
        """
        Detect whether the user is requesting a chart / visualisation.

        Returns True when any keyword from ``_VISUAL_KEYWORDS`` appears in
        the lower-cased question.
        """
        q_lower = question.lower()
        return any(kw in q_lower for kw in _VISUAL_KEYWORDS)


def create_dataframe_agent(llm: ChatOpenAI) -> DataFrameAgent:
    """Factory function — returns a ready-to-use DataFrameAgent."""
    return DataFrameAgent(llm)
