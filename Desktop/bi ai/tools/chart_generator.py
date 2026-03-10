"""
Chart Generator Tool

This module provides a LangChain tool for generating charts and visualizations.
"""

from typing import Dict, Any, Optional, List
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field
import plotly.express as px
import plotly.graph_objects as go


class ChartGeneratorInput(BaseModel):
    """Input schema for ChartGeneratorTool."""
    chart_type: str = Field(description="Type of chart: bar, line, histogram, scatter, heatmap, pie")
    title: str = Field(description="Title for the chart")
    x_variable: Optional[str] = Field(default=None, description="Variable for x-axis (not required for heatmap)")
    y_variable: Optional[str] = Field(default=None, description="Variable for y-axis (if applicable)")
    output_dir: str = Field(default="charts", description="Directory to save the chart")


class ChartGeneratorTool(BaseTool):
    """Tool for generating data visualizations."""
    
    name: str = "chart_generator"
    description: str = (
        "Generates a chart/visualization based on the specified chart type and variables. "
        "Supports bar charts, line charts, histograms, scatter plots, pie charts, and correlation heatmaps."
    )
    args_schema: type[BaseModel] = ChartGeneratorInput
    
    # Store the current dataframe
    dataframe: Optional[pd.DataFrame] = None
    
    def _run(
        self,
        chart_type: str,
        title: str,
        x_variable: Optional[str] = None,
        y_variable: Optional[str] = None,
        output_dir: str = "charts"
    ) -> Dict[str, Any]:
        """
        Generate a chart based on the specifications.
        
        Args:
            chart_type: Type of chart (bar, line, histogram, scatter)
            title: Chart title
            x_variable: X-axis variable
            y_variable: Y-axis variable (if applicable)
            output_dir: Directory to save the chart
            
        Returns:
            Dictionary containing chart metadata and file path
        """
        try:
            if self.dataframe is None:
                return {"error": "No dataset loaded. Please load a dataset first."}
            
            df = self.dataframe
            chart_type_lower = chart_type.lower()

            # Heatmap doesn't need x/y variables — handle separately
            if chart_type_lower == "heatmap":
                return self._run_heatmap(df, title, output_dir)

            # Validate variables for all other chart types
            if not x_variable:
                return {"error": "x_variable is required for this chart type"}
            if x_variable not in df.columns:
                return {"error": f"Variable '{x_variable}' not found in dataset"}
            if y_variable and y_variable not in df.columns:
                return {"error": f"Variable '{y_variable}' not found in dataset"}
            
            # Create output directory
            output_path = Path(output_dir)
            output_path.mkdir(parents=True, exist_ok=True)
            
            # Generate timestamp for unique filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # Create the chart based on type
            chart_type = chart_type_lower

            # Use Plotly for interactive charts
            fig = None

            if chart_type == "bar":
                if y_variable:
                    # Aggregated bar chart
                    agg_data = df.groupby(x_variable)[y_variable].sum().reset_index()
                    fig = px.bar(agg_data, x=x_variable, y=y_variable, title=title)
                else:
                    # Count bar chart
                    value_counts = df[x_variable].value_counts().reset_index()
                    value_counts.columns = [x_variable, 'count']
                    fig = px.bar(value_counts, x=x_variable, y='count', title=title)
            
            elif chart_type == "line":
                if y_variable:
                    fig = px.line(df, x=x_variable, y=y_variable, title=title)
                else:
                    return {"error": "Line chart requires both x and y variables"}
            
            elif chart_type == "histogram":
                fig = px.histogram(df, x=x_variable, title=title, nbins=30)
            
            elif chart_type == "scatter":
                if y_variable:
                    fig = px.scatter(df, x=x_variable, y=y_variable, title=title)
                else:
                    return {"error": "Scatter plot requires both x and y variables"}

            elif chart_type == "pie":
                if y_variable:
                    # Aggregate numeric y by categorical x
                    agg_data = df.groupby(x_variable)[y_variable].sum().reset_index()
                    fig = px.pie(agg_data, names=x_variable, values=y_variable, title=title)
                else:
                    value_counts = df[x_variable].value_counts().reset_index()
                    value_counts.columns = [x_variable, "count"]
                    fig = px.pie(value_counts, names=x_variable, values="count", title=title)

            else:
                return {"error": f"Unsupported chart type: {chart_type}. Supported: bar, line, histogram, scatter, pie, heatmap"}
            
            # Save the chart
            safe_title = "".join(c if c.isalnum() else "_" for c in title.lower())
            filename = f"{safe_title}_{timestamp}.html"
            filepath = output_path / filename
            
            fig.write_html(str(filepath))
            
            # Gather chart statistics for explanation
            chart_stats = self._gather_chart_statistics(df, x_variable, y_variable, chart_type)
            
            return {
                "success": True,
                "chart_type": chart_type,
                "title": title,
                "x_variable": x_variable,
                "y_variable": y_variable,
                "file_path": str(filepath),
                "filename": filename,
                "statistics": chart_stats,
            }
            
        except Exception as e:
            return {"error": f"Failed to generate chart: {str(e)}"}
    
    def _gather_chart_statistics(
        self,
        df: pd.DataFrame,
        x_variable: str,
        y_variable: Optional[str],
        chart_type: str
    ) -> Dict[str, Any]:
        """Gather statistics about the data in the chart."""
        stats = {}
        
        try:
            if chart_type == "histogram":
                stats["mean"] = float(df[x_variable].mean())
                stats["median"] = float(df[x_variable].median())
                stats["std"] = float(df[x_variable].std())
                stats["min"] = float(df[x_variable].min())
                stats["max"] = float(df[x_variable].max())
            
            elif chart_type in ["bar", "line", "scatter"] and y_variable:
                if df[y_variable].dtype in ['int64', 'float64']:
                    stats["y_mean"] = float(df[y_variable].mean())
                    stats["y_sum"] = float(df[y_variable].sum())
                    stats["y_min"] = float(df[y_variable].min())
                    stats["y_max"] = float(df[y_variable].max())
                
                if df[x_variable].dtype in ['int64', 'float64']:
                    stats["x_mean"] = float(df[x_variable].mean())
                    stats["x_min"] = float(df[x_variable].min())
                    stats["x_max"] = float(df[x_variable].max())
            
            return stats
            
        except Exception:
            return {}
    
    def _run_heatmap(
        self,
        df: pd.DataFrame,
        title: str,
        output_dir: str,
    ) -> Dict[str, Any]:
        """Generate a correlation heatmap for all numeric columns."""
        numeric_df = df.select_dtypes(include="number")
        if numeric_df.shape[1] < 2:
            return {"error": "Heatmap requires at least 2 numeric columns"}

        corr = numeric_df.corr()
        fig = px.imshow(
            corr,
            text_auto=".2f",
            title=title,
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            aspect="auto",
        )
        fig.update_layout(coloraxis_colorbar=dict(title="Correlation"))

        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"correlation_heatmap_{timestamp}.html"
        filepath = output_path / filename
        fig.write_html(str(filepath))

        # Compute top correlated pairs
        import numpy as np
        pairs = corr.where(~np.eye(len(corr), dtype=bool))
        top_pair = pairs.abs().stack().idxmax()
        top_val = float(corr.loc[top_pair])

        return {
            "success": True,
            "chart_type": "heatmap",
            "title": title,
            "x_variable": "numeric_columns",
            "y_variable": None,
            "file_path": str(filepath),
            "filename": filename,
            "statistics": {
                "num_variables": int(numeric_df.shape[1]),
                "strongest_pair": f"{top_pair[0]} vs {top_pair[1]}",
                "strongest_correlation": round(top_val, 3),
            },
        }

    async def _arun(
        self,
        chart_type: str,
        title: str,
        x_variable: Optional[str] = None,
        y_variable: Optional[str] = None,
        output_dir: str = "charts"
    ) -> Dict[str, Any]:
        """Async version (not implemented, calls sync version)."""
        return self._run(chart_type, title, x_variable, y_variable, output_dir)


def generate_chart(
    dataframe: pd.DataFrame,
    chart_type: str,
    title: str,
    x_variable: str,
    y_variable: Optional[str] = None,
    output_dir: str = "charts"
) -> Dict[str, Any]:
    """
    Convenience function to generate a chart.
    
    Args:
        dataframe: The pandas DataFrame to visualize
        chart_type: Type of chart (bar, line, histogram, scatter)
        title: Chart title
        x_variable: X-axis variable
        y_variable: Y-axis variable (if applicable)
        output_dir: Directory to save the chart
        
    Returns:
        Dictionary containing chart metadata and file path
    """
    tool = ChartGeneratorTool()
    tool.dataframe = dataframe
    return tool._run(chart_type, title, x_variable, y_variable, output_dir)
