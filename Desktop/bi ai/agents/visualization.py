"""
Visualization Agent - Generates charts and visualizations.

This agent creates visualizations based on statistical insights
and dataset characteristics.
"""

from typing import List, Tuple
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from datetime import datetime

from agents import BaseAgent, AgentException
from models import StatisticalInsight, ChartSpecification, GeneratedChart
from config import Config


class VisualizationAgent(BaseAgent[
    Tuple[pd.DataFrame, List[StatisticalInsight]], 
    List[GeneratedChart]
]):
    """
    Agent responsible for generating visualizations from data and insights.
    """
    
    def __init__(self):
        super().__init__(name="VisualizationAgent")
        self._setup_plotting_style()
    
    def _setup_plotting_style(self) -> None:
        """Configure matplotlib and seaborn styles."""
        try:
            plt.style.use(Config.CHART_STYLE)
        except:
            plt.style.use('default')
        
        sns.set_palette(Config.COLOR_PALETTE)
    
    def execute(
        self, 
        input_data: Tuple[pd.DataFrame, List[StatisticalInsight]]
    ) -> List[GeneratedChart]:
        """
        Generate visualizations from data and insights.
        
        Args:
            input_data: Tuple of (DataFrame, list of insights)
        
        Returns:
            List of generated charts
        
        Raises:
            AgentException: If visualization fails
        """
        try:
            self.validate_input(input_data)
            df, insights = input_data
            
            self.logger.info(f"Generating visualizations for {len(insights)} insights")
            
            # Create chart specifications
            chart_specs = self._create_chart_specifications(df, insights)
            
            # Generate charts
            generated_charts = []
            for spec in chart_specs:
                try:
                    chart = self._generate_chart(spec)
                    generated_charts.append(chart)
                    self.logger.info(f"Generated chart: {spec.chart_id}")
                except Exception as e:
                    self.logger.warning(f"Failed to generate chart {spec.chart_id}: {e}")
            
            self.logger.info(f"Successfully generated {len(generated_charts)} charts")
            return generated_charts
            
        except Exception as e:
            raise AgentException(self.name, f"Failed to generate visualizations: {str(e)}", e)
    
    def _create_chart_specifications(
        self, 
        df: pd.DataFrame, 
        insights: List[StatisticalInsight]
    ) -> List[ChartSpecification]:
        """Create chart specifications from insights."""
        specs = []
        
        # Get numeric and categorical columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
        
        # Counter for chart IDs
        chart_counter = 1
        
        # Correlation heatmap if we have multiple numeric columns
        if len(numeric_cols) >= 2:
            specs.append(ChartSpecification(
                chart_id=f"chart_{chart_counter:03d}_correlation_heatmap",
                chart_type="heatmap",
                title="Correlation Heatmap",
                variables=numeric_cols[:10],  # Limit to 10 for readability
                data=df[numeric_cols[:10]],
                parameters={"annot": True, "fmt": ".2f", "cmap": "coolwarm"}
            ))
            chart_counter += 1
        
        # Create charts for specific insights
        for insight in insights[:10]:  # Limit to top 10 insights
            if insight.insight_type == "distribution":
                specs.append(self._create_distribution_spec(
                    df, insight, f"chart_{chart_counter:03d}"
                ))
                chart_counter += 1
                
            elif insight.insight_type == "correlation" and len(insight.variables) == 2:
                specs.append(self._create_scatter_spec(
                    df, insight, f"chart_{chart_counter:03d}"
                ))
                chart_counter += 1
                
            elif insight.insight_type == "outlier":
                specs.append(self._create_box_spec(
                    df, insight, f"chart_{chart_counter:03d}"
                ))
                chart_counter += 1
                
            elif insight.insight_type == "categorical":
                specs.append(self._create_bar_spec(
                    df, insight, f"chart_{chart_counter:03d}"
                ))
                chart_counter += 1
        
        return specs[:8]  # Limit total charts
    
    def _create_distribution_spec(
        self, 
        df: pd.DataFrame, 
        insight: StatisticalInsight,
        chart_id: str
    ) -> ChartSpecification:
        """Create specification for distribution chart."""
        var = insight.variables[0]
        return ChartSpecification(
            chart_id=f"{chart_id}_distribution_{var}",
            chart_type="histogram",
            title=f"Distribution of {var}",
            variables=[var],
            data=df[[var]],
            parameters={"bins": 30, "kde": True}
        )
    
    def _create_scatter_spec(
        self, 
        df: pd.DataFrame, 
        insight: StatisticalInsight,
        chart_id: str
    ) -> ChartSpecification:
        """Create specification for scatter plot."""
        var1, var2 = insight.variables
        return ChartSpecification(
            chart_id=f"{chart_id}_scatter_{var1}_vs_{var2}",
            chart_type="scatter",
            title=f"{var1} vs {var2}",
            variables=[var1, var2],
            data=df[[var1, var2]],
            parameters={"alpha": 0.6, "s": 50}
        )
    
    def _create_box_spec(
        self, 
        df: pd.DataFrame, 
        insight: StatisticalInsight,
        chart_id: str
    ) -> ChartSpecification:
        """Create specification for box plot."""
        var = insight.variables[0]
        return ChartSpecification(
            chart_id=f"{chart_id}_boxplot_{var}",
            chart_type="boxplot",
            title=f"Box Plot: {var}",
            variables=[var],
            data=df[[var]],
            parameters={}
        )
    
    def _create_bar_spec(
        self, 
        df: pd.DataFrame, 
        insight: StatisticalInsight,
        chart_id: str
    ) -> ChartSpecification:
        """Create specification for bar chart."""
        var = insight.variables[0]
        return ChartSpecification(
            chart_id=f"{chart_id}_bar_{var}",
            chart_type="barplot",
            title=f"Top Values: {var}",
            variables=[var],
            data=df[[var]],
            parameters={"top_n": 10}
        )
    
    def _generate_chart(self, spec: ChartSpecification) -> GeneratedChart:
        """Generate a chart from specification."""
        fig, ax = plt.subplots(figsize=Config.FIGURE_SIZE)
        
        # Generate based on chart type
        if spec.chart_type == "histogram":
            self._plot_histogram(spec, ax)
        elif spec.chart_type == "scatter":
            self._plot_scatter(spec, ax)
        elif spec.chart_type == "heatmap":
            self._plot_heatmap(spec, ax)
        elif spec.chart_type == "boxplot":
            self._plot_boxplot(spec, ax)
        elif spec.chart_type == "barplot":
            self._plot_barplot(spec, ax)
        else:
            raise ValueError(f"Unsupported chart type: {spec.chart_type}")
        
        ax.set_title(spec.title, fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        # Save chart
        file_path = Config.CHARTS_DIR / f"{spec.chart_id}.png"
        plt.savefig(file_path, dpi=Config.DPI, bbox_inches='tight')
        plt.close(fig)
        
        # Create description
        description = self._generate_chart_description(spec)
        
        return GeneratedChart(
            specification=spec,
            file_path=file_path,
            description=description
        )
    
    def _plot_histogram(self, spec: ChartSpecification, ax) -> None:
        """Plot histogram with KDE."""
        var = spec.variables[0]
        data = spec.data[var].dropna()
        
        sns.histplot(
            data=data,
            bins=spec.parameters.get("bins", 30),
            kde=spec.parameters.get("kde", True),
            ax=ax
        )
        ax.set_xlabel(var)
        ax.set_ylabel("Frequency")
    
    def _plot_scatter(self, spec: ChartSpecification, ax) -> None:
        """Plot scatter plot."""
        var1, var2 = spec.variables
        data = spec.data[[var1, var2]].dropna()
        
        ax.scatter(
            data[var1],
            data[var2],
            alpha=spec.parameters.get("alpha", 0.6),
            s=spec.parameters.get("s", 50)
        )
        
        # Add trend line
        z = np.polyfit(data[var1], data[var2], 1)
        p = np.poly1d(z)
        ax.plot(data[var1].sort_values(), p(data[var1].sort_values()), 
                "r--", alpha=0.8, linewidth=2, label='Trend')
        
        ax.set_xlabel(var1)
        ax.set_ylabel(var2)
        ax.legend()
    
    def _plot_heatmap(self, spec: ChartSpecification, ax) -> None:
        """Plot correlation heatmap."""
        corr_matrix = spec.data.corr()
        
        sns.heatmap(
            corr_matrix,
            annot=spec.parameters.get("annot", True),
            fmt=spec.parameters.get("fmt", ".2f"),
            cmap=spec.parameters.get("cmap", "coolwarm"),
            center=0,
            ax=ax,
            square=True,
            linewidths=0.5
        )
    
    def _plot_boxplot(self, spec: ChartSpecification, ax) -> None:
        """Plot box plot."""
        var = spec.variables[0]
        data = spec.data[var].dropna()
        
        sns.boxplot(y=data, ax=ax)
        ax.set_ylabel(var)
    
    def _plot_barplot(self, spec: ChartSpecification, ax) -> None:
        """Plot bar chart of top values."""
        var = spec.variables[0]
        top_n = spec.parameters.get("top_n", 10)
        
        value_counts = spec.data[var].value_counts().head(top_n)
        
        ax.barh(range(len(value_counts)), value_counts.values)
        ax.set_yticks(range(len(value_counts)))
        ax.set_yticklabels(value_counts.index)
        ax.set_xlabel("Count")
        ax.invert_yaxis()
    
    def _generate_chart_description(self, spec: ChartSpecification) -> str:
        """Generate a description for the chart."""
        descriptions = {
            "histogram": f"Distribution plot showing the frequency of {spec.variables[0]} values.",
            "scatter": f"Scatter plot revealing the relationship between {spec.variables[0]} and {spec.variables[1]}.",
            "heatmap": "Correlation heatmap showing relationships between numeric variables.",
            "boxplot": f"Box plot displaying the distribution and outliers of {spec.variables[0]}.",
            "barplot": f"Bar chart showing the most frequent values of {spec.variables[0]}."
        }
        
        return descriptions.get(spec.chart_type, f"Visualization: {spec.title}")
