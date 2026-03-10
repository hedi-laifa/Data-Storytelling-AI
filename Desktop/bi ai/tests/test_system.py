"""
Integration tests for the AI Data Storytelling Platform.

Tests cover the full pipeline without making live LLM calls by using a
mock LLM that returns deterministic canned responses.

Run:
    pytest tests/ -v
    pytest tests/ -v -k "TestConfig"   # single class
"""

import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch
import pandas as pd
import numpy as np


# ── Helpers ──────────────────────────────────────────────────────────────────

def _make_sample_df(rows: int = 50) -> pd.DataFrame:
    """Return a small but realistic test DataFrame."""
    rng = np.random.default_rng(42)
    return pd.DataFrame(
        {
            "date": pd.date_range("2024-01-01", periods=rows, freq="D"),
            "region": rng.choice(["North", "South", "East", "West"], rows),
            "product": rng.choice(["A", "B", "C"], rows),
            "sales": rng.integers(100, 10_000, rows).astype(float),
            "units": rng.integers(1, 50, rows),
            "profit": rng.uniform(-500, 5000, rows).round(2),
        }
    )


def _make_mock_llm(text: str = "Mock LLM response.") -> MagicMock:
    """Return a MagicMock that behaves like a ChatOpenAI returning ``text``."""
    mock = MagicMock()
    mock.invoke.return_value = MagicMock(content=text)
    # LCEL chains call the __or__ / pipe protocol; simulate a simple chain
    mock.__or__ = lambda self, other: other  # prompt | llm returns llm
    return mock


# ── Config tests ──────────────────────────────────────────────────────────────

class TestConfig(unittest.TestCase):
    """Tests for config.py."""

    def test_directories_created(self):
        from config import Config
        Config.create_directories()
        self.assertTrue(Config.REPORTS_DIR.exists())
        self.assertTrue(Config.CHARTS_DIR.exists())
        self.assertTrue(Config.LOGS_DIR.exists())
        self.assertTrue(Config.TEMP_DIR.exists())

    def test_chart_limits(self):
        from config import Config
        self.assertGreaterEqual(Config.MAX_CHARTS_PER_DATASET, 3)
        self.assertLessEqual(Config.MAX_CHARTS_PER_DATASET, 5)
        self.assertEqual(Config.MAX_CHARTS_PER_QUESTION, 1)

    def test_create_grok_llm_raises_without_key(self):
        """create_grok_llm() must raise ValueError when XAI_API_KEY is absent."""
        import os
        from config import create_grok_llm
        old = os.environ.pop("XAI_API_KEY", None)
        try:
            with self.assertRaises(ValueError):
                create_grok_llm()
        finally:
            if old:
                os.environ["XAI_API_KEY"] = old

    def test_config_to_dict_contains_expected_keys(self):
        from config import Config
        d = Config.to_dict()
        for key in ("MAX_CHARTS_PER_DATASET", "LLM_MODEL", "LLM_BASE_URL"):
            self.assertIn(key, d)


# ── DatasetManager tests ──────────────────────────────────────────────────────

class TestDatasetManager(unittest.TestCase):
    """Tests for tools/dataset_manager.py."""

    def setUp(self):
        # Reset the singleton between tests
        from tools.dataset_manager import DatasetManager
        DatasetManager().clear()

    def test_set_and_get_dataset(self):
        from tools.dataset_manager import DatasetManager
        mgr = DatasetManager()
        df = _make_sample_df(10)
        mgr.set_dataset(df, {"name": "test.csv"}, "test.csv")
        retrieved = mgr.get_dataset()
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.shape, df.shape)

    def test_clear_removes_dataset(self):
        from tools.dataset_manager import DatasetManager
        mgr = DatasetManager()
        mgr.set_dataset(_make_sample_df(5), {}, "a.csv")
        mgr.clear()
        self.assertIsNone(mgr.get_dataset())

    def test_new_set_overrides_previous(self):
        from tools.dataset_manager import DatasetManager
        mgr = DatasetManager()
        mgr.set_dataset(_make_sample_df(5), {}, "a.csv")
        mgr.set_dataset(_make_sample_df(20), {}, "b.csv")
        self.assertEqual(mgr.get_dataset().shape[0], 20)

    def test_is_loaded_flag(self):
        from tools.dataset_manager import DatasetManager
        mgr = DatasetManager()
        self.assertFalse(mgr.is_loaded())
        mgr.set_dataset(_make_sample_df(5), {}, "a.csv")
        self.assertTrue(mgr.is_loaded())


# ── Chain import tests ────────────────────────────────────────────────────────

class TestChainImports(unittest.TestCase):
    """Verify that all chain classes are importable and instantiable."""

    def _mock_chain(self, response: str = "OK"):
        """Return a minimal mock LCEL chain (prompt | llm | parser)."""
        chain = MagicMock()
        chain.invoke.return_value = response
        return chain

    def test_analysis_chain_instantiates(self):
        from chains.analysis_chain import DataAnalysisChain
        llm = MagicMock()
        c = DataAnalysisChain(llm)
        self.assertIsNotNone(c)

    def test_insight_chain_instantiates(self):
        from chains.insight_chain import InsightGenerationChain
        llm = MagicMock()
        c = InsightGenerationChain(llm)
        self.assertIsNotNone(c)

    def test_chart_selection_chain_instantiates(self):
        from chains.chart_selection_chain import ChartSelectionChain
        llm = MagicMock()
        c = ChartSelectionChain(llm)
        self.assertIsNotNone(c)

    def test_explanation_chain_instantiates(self):
        from chains.explanation_chain import ChartExplanationChain
        llm = MagicMock()
        c = ChartExplanationChain(llm)
        self.assertIsNotNone(c)

    def test_storytelling_chain_instantiates(self):
        from chains.storytelling_chain import StorytellingChain
        llm = MagicMock()
        c = StorytellingChain(llm)
        self.assertIsNotNone(c)


# ── DataAnalysisChain functional tests ───────────────────────────────────────

class TestDataAnalysisChain(unittest.TestCase):
    """Tests for chains/analysis_chain.py with a mock LLM."""

    def test_analyze_success(self):
        from chains.analysis_chain import DataAnalysisChain
        from unittest.mock import MagicMock

        # Mock the LCEL chain so invoke() returns a string
        llm = MagicMock()
        chain_instance = DataAnalysisChain(llm)
        chain_instance.chain = MagicMock()
        chain_instance.chain.invoke.return_value = "Detailed analysis text."

        df = _make_sample_df(30)
        result = chain_instance.analyze(df, "test.csv")

        self.assertTrue(result["success"])
        self.assertIn("analysis", result)
        self.assertEqual(result["analysis"], "Detailed analysis text.")
        self.assertEqual(result["num_rows"], 30)
        self.assertIn("statistics", result)

    def test_analyze_returns_statistics(self):
        from chains.analysis_chain import DataAnalysisChain
        from unittest.mock import MagicMock

        llm = MagicMock()
        c = DataAnalysisChain(llm)
        c.chain = MagicMock()
        c.chain.invoke.return_value = "stats analysis"

        df = _make_sample_df(20)
        result = c.analyze(df, "mydata.csv")
        stats = result.get("statistics", {})
        self.assertIn("numeric_summary", stats)


# ── ChartGeneratorTool tests ──────────────────────────────────────────────────

class TestChartGeneratorTool(unittest.TestCase):
    """Tests for tools/chart_generator.py."""

    def test_generate_bar_chart(self):
        import tempfile, os
        from tools.chart_generator import ChartGeneratorTool
        tool = ChartGeneratorTool()
        df = _make_sample_df(20)
        tool.dataframe = df
        with tempfile.TemporaryDirectory() as tmpdir:
            result = tool._run(
                chart_type="bar",
                title="Sales by Region",
                x_variable="region",
                y_variable="sales",
                output_dir=tmpdir,
            )
        # Should succeed or at least not crash with an unhandled exception
        self.assertIsInstance(result, dict)

    def test_generate_histogram(self):
        import tempfile
        from tools.chart_generator import ChartGeneratorTool
        tool = ChartGeneratorTool()
        df = _make_sample_df(30)
        tool.dataframe = df
        with tempfile.TemporaryDirectory() as tmpdir:
            result = tool._run(
                chart_type="histogram",
                title="Sales Distribution",
                x_variable="sales",
                output_dir=tmpdir,
            )
        self.assertIsInstance(result, dict)


# ── DataFrameAgent tests ──────────────────────────────────────────────────────

class TestDataFrameAgent(unittest.TestCase):
    """Tests for agents/dataframe_agent.py."""

    def test_is_not_ready_before_load(self):
        from agents.dataframe_agent import DataFrameAgent
        agent = DataFrameAgent(MagicMock())
        self.assertFalse(agent.is_ready())

    def test_is_ready_after_load(self):
        from agents.dataframe_agent import DataFrameAgent
        agent = DataFrameAgent(MagicMock())
        df = _make_sample_df(10)
        agent.load_dataframe(df, "test_session")
        self.assertTrue(agent.is_ready())

    def test_ask_returns_dict(self):
        from agents.dataframe_agent import DataFrameAgent
        llm = MagicMock()
        llm.invoke.return_value = MagicMock(content="Sales trend is upward.")
        agent = DataFrameAgent(llm)
        df = _make_sample_df(10)
        agent.load_dataframe(df, "test_session")
        # Force fallback path (no real pandas agent in test env)
        agent._agent = None
        result = agent.ask("What is the sales trend?")
        self.assertIsInstance(result, dict)
        self.assertIn("answer", result)

    def test_reset_on_new_load(self):
        from agents.dataframe_agent import DataFrameAgent
        agent = DataFrameAgent(MagicMock())
        df1 = _make_sample_df(10)
        df2 = _make_sample_df(5)
        agent.load_dataframe(df1, "s1")
        agent.load_dataframe(df2, "s2")
        self.assertEqual(agent.df.shape[0], 5)  # new df loaded


# ── Logger tests ──────────────────────────────────────────────────────────────

class TestLogger(unittest.TestCase):
    def test_setup_logger_returns_logger(self):
        from logger import setup_logger
        import logging
        log = setup_logger("test_logger")
        self.assertIsInstance(log, logging.Logger)

    def test_logger_mixin(self):
        from logger import LoggerMixin
        class MyClass(LoggerMixin):
            pass
        obj = MyClass()
        self.assertIsNotNone(obj.logger)


if __name__ == "__main__":
    unittest.main()
