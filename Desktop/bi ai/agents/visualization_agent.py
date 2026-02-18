"""
Visualization Agent - Automatically generates charts and visualizations.

This agent is responsible for:
- Automatically selecting appropriate chart types
- Generating line plots for time series
- Creating bar charts for categorical data
- Producing histograms for distributions
- Building box plots for outlier visualization
- Creating heatmaps for correlation matrices
- Saving figures to reports/figures/
- Returning file paths for generated visualizations
"""

from typing import Dict, List, Tuple, Any, Optional, Union
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime
import warnings

# Matplotlib imports
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.figure import Figure
import seaborn as sns

# Plotly imports
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

from agents import BaseAgent, AgentException
from config import Config


class VisualizationAgent(BaseAgent[Dict[str, Any], List[Path]]):
    """
    Agent responsible for generating data visualizations.
    
    This agent analyzes data and insights to automatically create
    appropriate visualizations including:
    - Line plots for time series
    - Bar charts for categorical comparisons
    - Histograms for distribution analysis
    - Box plots for outlier detection
    - Heatmaps for correlation visualization
    """
    
    def __init__(
        self,
        output_dir: Optional[Path] = None,
        style: str = 'seaborn-v0_8',
        color_palette: str = 'viridis',
        fig_size: Tuple[int, int] = (12, 8),
        dpi: int = 300,
        interactive: bool = True
    ):
        """
        Initialize the VisualizationAgent.
        
        Args:
            output_dir: Directory to save figures (default: reports/figures/)
            style: Matplotlib style (default: 'seaborn-v0_8')
            color_palette: Seaborn color palette (default: 'viridis')
            fig_size: Figure size in inches (width, height)
            dpi: Resolution for saved figures
            interactive: Generate interactive Plotly charts in addition to static
        """
        super().__init__(name="VisualizationAgent")
        
        self.output_dir = output_dir or Config.CHARTS_DIR
        self.style = style
        self.color_palette = color_palette
        self.fig_size = fig_size
        self.dpi = dpi
        self.interactive = interactive
        
        # Ensure output directory exists
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Set matplotlib style
        try:
            plt.style.use(style)
        except:
            self.logger.warning(f"Style '{style}' not found, using default")
            plt.style.use('default')
        
        # Set seaborn palette
        sns.set_palette(color_palette)
        
        self.logger.info(f"Configuration: output_dir={self.output_dir}, "
                        f"style={style}, dpi={dpi}, interactive={interactive}")
    
    def execute(self, input_data: Dict[str, Any]) -> List[Path]:
        """
        Execute the visualization generation pipeline.
        
        Args:
            input_data: Dictionary containing:
                - 'dataframe': pd.DataFrame with the data
                - 'insights': Optional insights from InsightAgent
                - 'metadata': Optional dataset metadata
        
        Returns:
            List of file paths to generated visualizations
        
        Raises:
            AgentException: If visualization generation fails
        """
        try:
            self.validate_input(input_data)
            
            if 'dataframe' not in input_data:
                raise ValueError("Input must contain 'dataframe' key")
            
            df = input_data['dataframe']
            insights = input_data.get('insights', {})
            metadata = input_data.get('metadata', {})
            
            if df.empty:
                raise ValueError("DataFrame is empty")
            
            self.logger.info(f"Generating visualizations for dataset: {df.shape}")
            
            generated_files = []
            
            # Get column types
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
            datetime_cols = df.select_dtypes(include=['datetime64']).columns.tolist()
            
            self.logger.info(f"Columns: {len(numeric_cols)} numeric, "
                           f"{len(categorical_cols)} categorical, "
                           f"{len(datetime_cols)} datetime")
            
            # 1. Generate correlation heatmap (if enough numeric columns)
            if len(numeric_cols) >= 2:
                self.logger.info("[1/5] Generating correlation heatmap...")
                heatmap_files = self._generate_correlation_heatmap(df, numeric_cols, insights)
                generated_files.extend(heatmap_files)
            
            # 2. Generate distribution histograms
            if numeric_cols:
                self.logger.info("[2/5] Generating distribution histograms...")
                hist_files = self._generate_histograms(df, numeric_cols)
                generated_files.extend(hist_files)
            
            # 3. Generate box plots for outlier visualization
            if numeric_cols:
                self.logger.info("[3/5] Generating box plots...")
                box_files = self._generate_box_plots(df, numeric_cols, insights)
                generated_files.extend(box_files)
            
            # 4. Generate categorical bar charts
            if categorical_cols:
                self.logger.info("[4/5] Generating categorical bar charts...")
                bar_files = self._generate_bar_charts(df, categorical_cols)
                generated_files.extend(bar_files)
            
            # 5. Generate time series line plots
            if datetime_cols or self._has_time_series_pattern(df):
                self.logger.info("[5/5] Generating time series plots...")
                line_files = self._generate_time_series_plots(df, numeric_cols, datetime_cols)
                generated_files.extend(line_files)
            
            self.logger.info(f"Generated {len(generated_files)} visualizations")
            
            return generated_files
            
        except Exception as e:
            raise AgentException(self.name, f"Visualization generation failed: {str(e)}", e)
    
    def _generate_correlation_heatmap(
        self,
        df: pd.DataFrame,
        numeric_cols: List[str],
        insights: Dict[str, Any]
    ) -> List[Path]:
        """
        Generate correlation heatmap.
        
        Args:
            df: DataFrame with data
            numeric_cols: List of numeric column names
            insights: Insights dictionary (may contain correlation data)
        
        Returns:
            List of file paths to generated heatmaps
        """
        files = []
        
        # Limit columns for readability
        cols_to_plot = numeric_cols[:20]
        corr_matrix = df[cols_to_plot].corr()
        
        # Static matplotlib version
        fig, ax = plt.subplots(figsize=self.fig_size)
        
        # Create heatmap
        sns.heatmap(
            corr_matrix,
            annot=len(cols_to_plot) <= 10,  # Annotate if <= 10 variables
            fmt='.2f',
            cmap='coolwarm',
            center=0,
            vmin=-1,
            vmax=1,
            square=True,
            linewidths=0.5,
            cbar_kws={'label': 'Correlation Coefficient'},
            ax=ax
        )
        
        ax.set_title('Correlation Heatmap', fontsize=16, fontweight='bold', pad=20)
        plt.xticks(rotation=45, ha='right')
        plt.yticks(rotation=0)
        plt.tight_layout()
        
        # Save static version
        static_path = self.output_dir / f"correlation_heatmap_{self._timestamp()}.png"
        plt.savefig(static_path, dpi=self.dpi, bbox_inches='tight')
        plt.close()
        files.append(static_path)
        
        # Interactive plotly version
        if self.interactive:
            fig_plotly = go.Figure(data=go.Heatmap(
                z=corr_matrix.values,
                x=corr_matrix.columns,
                y=corr_matrix.columns,
                colorscale='RdBu',
                zmid=0,
                text=corr_matrix.values,
                texttemplate='%{text:.2f}',
                textfont={"size": 10},
                colorbar=dict(title="Correlation")
            ))
            
            fig_plotly.update_layout(
                title='Interactive Correlation Heatmap',
                xaxis_title='Variables',
                yaxis_title='Variables',
                width=800,
                height=800
            )
            
            interactive_path = self.output_dir / f"correlation_heatmap_interactive_{self._timestamp()}.html"
            fig_plotly.write_html(str(interactive_path))
            files.append(interactive_path)
        
        return files
    
    def _generate_histograms(
        self,
        df: pd.DataFrame,
        numeric_cols: List[str]
    ) -> List[Path]:
        """
        Generate distribution histograms for numeric columns.
        
        Args:
            df: DataFrame with data
            numeric_cols: List of numeric column names
        
        Returns:
            List of file paths to generated histograms
        """
        files = []
        
        # Multi-panel histogram (top 9 variables)
        cols_to_plot = numeric_cols[:9]
        n_cols = min(3, len(cols_to_plot))
        n_rows = int(np.ceil(len(cols_to_plot) / n_cols))
        
        fig, axes = plt.subplots(n_rows, n_cols, figsize=(15, 5 * n_rows))
        if n_rows == 1 and n_cols == 1:
            axes = np.array([axes])
        axes = axes.flatten() if n_rows > 1 or n_cols > 1 else [axes]
        
        for idx, col in enumerate(cols_to_plot):
            ax = axes[idx]
            data = df[col].dropna()
            
            # Plot histogram with KDE
            ax.hist(data, bins=30, alpha=0.7, color='steelblue', edgecolor='black')
            
            # Add KDE if enough data
            if len(data) > 5:
                from scipy import stats as scipy_stats
                kde = scipy_stats.gaussian_kde(data)
                x_range = np.linspace(data.min(), data.max(), 100)
                ax2 = ax.twinx()
                ax2.plot(x_range, kde(x_range), 'r-', linewidth=2, label='KDE')
                ax2.set_ylabel('Density', color='r')
                ax2.tick_params(axis='y', labelcolor='r')
            
            # Add statistics
            mean_val = data.mean()
            median_val = data.median()
            ax.axvline(mean_val, color='red', linestyle='--', linewidth=2, label=f'Mean: {mean_val:.2f}')
            ax.axvline(median_val, color='green', linestyle='--', linewidth=2, label=f'Median: {median_val:.2f}')
            
            ax.set_title(f'Distribution of {col}', fontsize=12, fontweight='bold')
            ax.set_xlabel(col)
            ax.set_ylabel('Frequency')
            ax.legend(loc='upper right', fontsize=8)
            ax.grid(True, alpha=0.3)
        
        # Hide unused subplots
        for idx in range(len(cols_to_plot), len(axes)):
            axes[idx].set_visible(False)
        
        plt.suptitle('Distribution Analysis', fontsize=16, fontweight='bold', y=1.00)
        plt.tight_layout()
        
        # Save
        hist_path = self.output_dir / f"distributions_{self._timestamp()}.png"
        plt.savefig(hist_path, dpi=self.dpi, bbox_inches='tight')
        plt.close()
        files.append(hist_path)
        
        # Interactive version (first 6 variables)
        if self.interactive and len(numeric_cols) > 0:
            cols_interactive = numeric_cols[:6]
            n_rows_interactive = int(np.ceil(len(cols_interactive) / 2))
            
            fig_plotly = make_subplots(
                rows=n_rows_interactive,
                cols=2,
                subplot_titles=[f'Distribution of {col}' for col in cols_interactive]
            )
            
            for idx, col in enumerate(cols_interactive):
                row = idx // 2 + 1
                col_idx = idx % 2 + 1
                
                data = df[col].dropna()
                
                fig_plotly.add_trace(
                    go.Histogram(x=data, name=col, nbinsx=30, marker_color='steelblue'),
                    row=row,
                    col=col_idx
                )
            
            fig_plotly.update_layout(
                title='Interactive Distribution Analysis',
                showlegend=False,
                height=400 * n_rows_interactive
            )
            
            interactive_path = self.output_dir / f"distributions_interactive_{self._timestamp()}.html"
            fig_plotly.write_html(str(interactive_path))
            files.append(interactive_path)
        
        return files
    
    def _generate_box_plots(
        self,
        df: pd.DataFrame,
        numeric_cols: List[str],
        insights: Dict[str, Any]
    ) -> List[Path]:
        """
        Generate box plots for outlier visualization.
        
        Args:
            df: DataFrame with data
            numeric_cols: List of numeric column names
            insights: Insights dictionary (may contain outlier data)
        
        Returns:
            List of file paths to generated box plots
        """
        files = []
        
        # Multi-panel box plot
        cols_to_plot = numeric_cols[:12]
        n_cols = min(4, len(cols_to_plot))
        n_rows = int(np.ceil(len(cols_to_plot) / n_cols))
        
        fig, axes = plt.subplots(n_rows, n_cols, figsize=(15, 4 * n_rows))
        if n_rows == 1 and n_cols == 1:
            axes = np.array([axes])
        axes = axes.flatten() if n_rows > 1 or n_cols > 1 else [axes]
        
        for idx, col in enumerate(cols_to_plot):
            ax = axes[idx]
            data = df[col].dropna()
            
            # Create box plot
            bp = ax.boxplot(
                [data],
                vert=True,
                patch_artist=True,
                labels=[col],
                widths=0.6
            )
            
            # Customize appearance
            for patch in bp['boxes']:
                patch.set_facecolor('lightblue')
                patch.set_alpha(0.7)
            
            for whisker in bp['whiskers']:
                whisker.set(color='black', linewidth=1.5)
            
            for cap in bp['caps']:
                cap.set(color='black', linewidth=1.5)
            
            for median in bp['medians']:
                median.set(color='red', linewidth=2)
            
            # Add statistics
            q1 = data.quantile(0.25)
            q3 = data.quantile(0.75)
            iqr = q3 - q1
            
            ax.set_title(f'{col}\nIQR: {iqr:.2f}', fontsize=10, fontweight='bold')
            ax.set_ylabel('Value')
            ax.grid(True, alpha=0.3, axis='y')
        
        # Hide unused subplots
        for idx in range(len(cols_to_plot), len(axes)):
            axes[idx].set_visible(False)
        
        plt.suptitle('Box Plots - Outlier Detection', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        # Save
        box_path = self.output_dir / f"boxplots_{self._timestamp()}.png"
        plt.savefig(box_path, dpi=self.dpi, bbox_inches='tight')
        plt.close()
        files.append(box_path)
        
        # Interactive version
        if self.interactive:
            cols_interactive = numeric_cols[:8]
            
            fig_plotly = go.Figure()
            
            for col in cols_interactive:
                data = df[col].dropna()
                fig_plotly.add_trace(go.Box(
                    y=data,
                    name=col,
                    boxmean='sd',
                    marker_color='lightblue'
                ))
            
            fig_plotly.update_layout(
                title='Interactive Box Plots - Outlier Detection',
                yaxis_title='Value',
                showlegend=True,
                height=600
            )
            
            interactive_path = self.output_dir / f"boxplots_interactive_{self._timestamp()}.html"
            fig_plotly.write_html(str(interactive_path))
            files.append(interactive_path)
        
        return files
    
    def _generate_bar_charts(
        self,
        df: pd.DataFrame,
        categorical_cols: List[str]
    ) -> List[Path]:
        """
        Generate bar charts for categorical data.
        
        Args:
            df: DataFrame with data
            categorical_cols: List of categorical column names
        
        Returns:
            List of file paths to generated bar charts
        """
        files = []
        
        # Multi-panel bar chart (top 6 variables)
        cols_to_plot = categorical_cols[:6]
        n_cols = min(3, len(cols_to_plot))
        n_rows = int(np.ceil(len(cols_to_plot) / n_cols))
        
        fig, axes = plt.subplots(n_rows, n_cols, figsize=(15, 5 * n_rows))
        if n_rows == 1 and n_cols == 1:
            axes = np.array([axes])
        axes = axes.flatten() if n_rows > 1 or n_cols > 1 else [axes]
        
        for idx, col in enumerate(cols_to_plot):
            ax = axes[idx]
            
            # Get value counts (top 15 categories)
            value_counts = df[col].value_counts().head(15)
            
            # Create bar chart
            colors = plt.cm.viridis(np.linspace(0, 1, len(value_counts)))
            bars = ax.bar(range(len(value_counts)), value_counts.values, color=colors, edgecolor='black')
            
            # Customize
            ax.set_xticks(range(len(value_counts)))
            ax.set_xticklabels(value_counts.index, rotation=45, ha='right')
            ax.set_title(f'Distribution of {col}', fontsize=12, fontweight='bold')
            ax.set_xlabel(col)
            ax.set_ylabel('Frequency')
            ax.grid(True, alpha=0.3, axis='y')
            
            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{int(height)}',
                       ha='center', va='bottom', fontsize=8)
        
        # Hide unused subplots
        for idx in range(len(cols_to_plot), len(axes)):
            axes[idx].set_visible(False)
        
        plt.suptitle('Categorical Variable Analysis', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        # Save
        bar_path = self.output_dir / f"bar_charts_{self._timestamp()}.png"
        plt.savefig(bar_path, dpi=self.dpi, bbox_inches='tight')
        plt.close()
        files.append(bar_path)
        
        # Interactive version
        if self.interactive and len(categorical_cols) > 0:
            col = categorical_cols[0]  # First categorical variable
            value_counts = df[col].value_counts().head(20)
            
            fig_plotly = go.Figure(data=[
                go.Bar(
                    x=value_counts.index,
                    y=value_counts.values,
                    marker_color='steelblue',
                    text=value_counts.values,
                    textposition='auto'
                )
            ])
            
            fig_plotly.update_layout(
                title=f'Interactive Bar Chart - {col}',
                xaxis_title=col,
                yaxis_title='Frequency',
                height=600
            )
            
            interactive_path = self.output_dir / f"bar_chart_interactive_{self._timestamp()}.html"
            fig_plotly.write_html(str(interactive_path))
            files.append(interactive_path)
        
        return files
    
    def _generate_time_series_plots(
        self,
        df: pd.DataFrame,
        numeric_cols: List[str],
        datetime_cols: List[str]
    ) -> List[Path]:
        """
        Generate time series line plots.
        
        Args:
            df: DataFrame with data
            numeric_cols: List of numeric column names
            datetime_cols: List of datetime column names
        
        Returns:
            List of file paths to generated time series plots
        """
        files = []
        
        # Determine time column
        time_col = None
        if datetime_cols:
            time_col = datetime_cols[0]
        else:
            # Check for time-like columns
            for col in df.columns:
                if any(keyword in col.lower() for keyword in ['date', 'time', 'year', 'month']):
                    try:
                        df[col] = pd.to_datetime(df[col])
                        time_col = col
                        break
                    except:
                        pass
        
        # Use index if no time column found
        if time_col is None and len(df) > 2:
            x_values = df.index
            x_label = 'Index'
        elif time_col:
            x_values = df[time_col]
            x_label = time_col
        else:
            return files  # No time series to plot
        
        # Plot top numeric variables
        cols_to_plot = numeric_cols[:6]
        
        if len(cols_to_plot) == 0:
            return files
        
        # Multi-panel line plot
        n_cols = min(2, len(cols_to_plot))
        n_rows = int(np.ceil(len(cols_to_plot) / n_cols))
        
        fig, axes = plt.subplots(n_rows, n_cols, figsize=(15, 4 * n_rows))
        if n_rows == 1 and n_cols == 1:
            axes = np.array([axes])
        axes = axes.flatten() if n_rows > 1 or n_cols > 1 else [axes]
        
        for idx, col in enumerate(cols_to_plot):
            ax = axes[idx]
            
            # Plot line
            ax.plot(x_values, df[col], linewidth=2, color='steelblue', alpha=0.8)
            
            # Add rolling average if enough data
            if len(df) > 10:
                window = min(10, len(df) // 5)
                rolling_avg = df[col].rolling(window=window, center=True).mean()
                ax.plot(x_values, rolling_avg, linewidth=2, color='red', 
                       linestyle='--', label=f'{window}-point MA', alpha=0.7)
                ax.legend()
            
            ax.set_title(f'Time Series - {col}', fontsize=12, fontweight='bold')
            ax.set_xlabel(x_label)
            ax.set_ylabel(col)
            ax.grid(True, alpha=0.3)
            
            # Format x-axis if datetime
            if time_col and pd.api.types.is_datetime64_any_dtype(df[time_col]):
                ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
                plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        # Hide unused subplots
        for idx in range(len(cols_to_plot), len(axes)):
            axes[idx].set_visible(False)
        
        plt.suptitle('Time Series Analysis', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        # Save
        line_path = self.output_dir / f"time_series_{self._timestamp()}.png"
        plt.savefig(line_path, dpi=self.dpi, bbox_inches='tight')
        plt.close()
        files.append(line_path)
        
        # Interactive version
        if self.interactive:
            fig_plotly = go.Figure()
            
            for col in cols_to_plot[:4]:  # Top 4 for clarity
                fig_plotly.add_trace(go.Scatter(
                    x=x_values,
                    y=df[col],
                    mode='lines',
                    name=col,
                    line=dict(width=2)
                ))
            
            fig_plotly.update_layout(
                title='Interactive Time Series Analysis',
                xaxis_title=x_label,
                yaxis_title='Value',
                height=600,
                hovermode='x unified'
            )
            
            interactive_path = self.output_dir / f"time_series_interactive_{self._timestamp()}.html"
            fig_plotly.write_html(str(interactive_path))
            files.append(interactive_path)
        
        return files
    
    def _has_time_series_pattern(self, df: pd.DataFrame) -> bool:
        """Check if DataFrame has time series pattern."""
        # Check for time-related column names
        time_keywords = ['date', 'time', 'year', 'month', 'day', 'timestamp']
        for col in df.columns:
            if any(keyword in col.lower() for keyword in time_keywords):
                return True
        
        # Check if index looks like time series
        if isinstance(df.index, pd.DatetimeIndex):
            return True
        
        # Check if data is sequential (index-based time series)
        if len(df) > 10 and isinstance(df.index, pd.RangeIndex):
            return True
        
        return False
    
    def _timestamp(self) -> str:
        """Generate timestamp for file naming."""
        return datetime.now().strftime('%Y%m%d_%H%M%S')
