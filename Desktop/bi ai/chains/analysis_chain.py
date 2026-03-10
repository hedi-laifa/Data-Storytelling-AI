"""
Analysis Chain — chains/analysis_chain.py

LangChain chain that takes a raw pandas DataFrame and uses Grok (xAI) to
produce a structured natural-language analysis of the dataset.

This is the primary entry point for the AI analysis pipeline:

    llm    = create_grok_llm()
    chain  = DataAnalysisChain(llm)
    result = chain.analyze(df, dataset_name="sales_data.csv")

The returned dict is consumed by downstream chains (InsightGenerationChain,
ChartSelectionChain, StorytellingChain).
"""

from typing import Dict, Any

import pandas as pd
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI

from prompts.analysis_prompt import create_analysis_prompt


class DataAnalysisChain:
    """
    LangChain chain for AI-powered analysis of a pandas DataFrame.

    Computes descriptive statistics locally (pandas), then sends a
    structured prompt to Grok to generate a human-readable narrative
    assessment of the dataset.
    """

    def __init__(self, llm: ChatOpenAI) -> None:
        """
        Args:
            llm: A ChatOpenAI instance pointed at the xAI Grok endpoint.
                 Create one with config.create_grok_llm().
        """
        self.llm = llm
        self.prompt = create_analysis_prompt()
        self.chain = self.prompt | self.llm | StrOutputParser()

    # ── Public API ─────────────────────────────────────────────────────────

    def analyze(self, df: pd.DataFrame, dataset_name: str = "Dataset") -> Dict[str, Any]:
        """
        Analyse a DataFrame and return a structured result dict.

        Args:
            df:           The pandas DataFrame to analyse.
            dataset_name: Human-readable name shown in the AI prompt.

        Returns:
            On success::

                {
                    "success":    True,
                    "analysis":   str,    # Grok-generated narrative
                    "statistics": dict,   # numeric summaries + correlations
                    "num_rows":   int,
                    "num_columns":int,
                }

            On failure::

                {"success": False, "error": str}
        """
        try:
            stats = self._compute_statistics(df)

            analysis_text = self.chain.invoke({
                "dataset_name": dataset_name,
                "num_rows": df.shape[0],
                "num_columns": df.shape[1],
                "columns_info": self._format_columns_info(df),
                "statistics": self._format_statistics(stats),
                "missing_values": self._format_missing_values(df),
                "sample_data": df.head(5).to_string(),
            })

            return {
                "success": True,
                "analysis": analysis_text,
                "statistics": stats,
                "num_rows": df.shape[0],
                "num_columns": df.shape[1],
            }

        except Exception as exc:
            return {"success": False, "error": str(exc)}

    # ── Private helpers ────────────────────────────────────────────────────

    def _compute_statistics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Compute numeric summaries and pairwise correlations."""
        numeric_cols = df.select_dtypes(include="number").columns.tolist()
        categorical_cols = df.select_dtypes(include="object").columns.tolist()

        stats: Dict[str, Any] = {
            "numeric_columns": numeric_cols,
            "categorical_columns": categorical_cols,
            "numeric_summary": {},
            "correlations": [],
        }

        # Per-column descriptive stats
        for col in numeric_cols:
            desc = df[col].describe()
            stats["numeric_summary"][col] = {
                "mean":   round(float(desc["mean"]), 4),
                "std":    round(float(desc["std"]),  4),
                "min":    round(float(desc["min"]),  4),
                "max":    round(float(desc["max"]),  4),
                "median": round(float(df[col].median()), 4),
            }

        # Pairwise correlations (only pairs with |r| ≥ 0.3)
        if len(numeric_cols) >= 2:
            corr_matrix = df[numeric_cols].corr()
            for i, c1 in enumerate(numeric_cols):
                for c2 in numeric_cols[i + 1:]:
                    val = corr_matrix.loc[c1, c2]
                    if abs(val) >= 0.3:
                        stats["correlations"].append(
                            {
                                "variable1":   c1,
                                "variable2":   c2,
                                "correlation": round(float(val), 4),
                            }
                        )
            stats["correlations"].sort(
                key=lambda x: abs(x["correlation"]), reverse=True
            )

        return stats

    def _format_columns_info(self, df: pd.DataFrame) -> str:
        lines = []
        for col in df.columns:
            missing = int(df[col].isna().sum())
            pct = 100.0 * missing / len(df) if len(df) else 0.0
            lines.append(f"- {col}: {df[col].dtype}  (missing: {missing} / {pct:.1f}%)")
        return "\n".join(lines)

    def _format_statistics(self, stats: Dict[str, Any]) -> str:
        if not stats["numeric_summary"]:
            return "No numeric columns found."
        lines = []
        for col, s in stats["numeric_summary"].items():
            lines.append(
                f"{col}: mean={s['mean']}, std={s['std']}, "
                f"min={s['min']}, max={s['max']}, median={s['median']}"
            )
        return "\n".join(lines)

    def _format_missing_values(self, df: pd.DataFrame) -> str:
        missing = df.isna().sum()
        missing = missing[missing > 0]
        if missing.empty:
            return "No missing values."
        return "\n".join(
            f"- {col}: {val} missing ({100 * val / len(df):.1f}%)"
            for col, val in missing.items()
        )


def create_analysis_chain(llm: ChatOpenAI) -> DataAnalysisChain:
    """Factory function — returns a ready-to-use DataAnalysisChain."""
    return DataAnalysisChain(llm)
