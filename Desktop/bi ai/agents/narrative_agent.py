"""
Narrative Agent - Generates data storytelling reports using AI.

This agent is responsible for:
- Loading OpenAI API key from .env
- Building prompts for data storytelling
- Converting insights into natural language explanations
- Interpreting charts and visualizations
- Generating structured reports with multiple sections
- Exporting to Markdown and PDF formats
"""

from typing import Dict, List, Tuple, Any, Optional
from pathlib import Path
import pandas as pd
import os
from datetime import datetime
import time
import json

# Environment variables
from dotenv import load_dotenv

# LangChain + Grok (xAI) — replaces direct OpenAI SDK usage
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

# PDF generation
try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image
    from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT, TA_CENTER
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

from agents import BaseAgent, AgentException
from config import Config


class NarrativeAgent(BaseAgent[Dict[str, Any], Dict[str, Path]]):
    """
    Agent responsible for generating data storytelling narratives.
    
    This agent uses AI to convert statistical insights and visualizations
    into human-readable narratives and comprehensive reports.
    """
    
    # Prompt templates
    INTRODUCTION_TEMPLATE = """
You are a data storytelling expert. Generate an engaging introduction for a data analysis report.

Dataset Information:
- Name: {dataset_name}
- Rows: {rows:,}
- Columns: {columns}
- Date Range: {date_range}

Quality Metrics:
- Completeness: {completeness}
- Quality Score: {quality_score}

Write a 2-3 paragraph introduction that:
1. Introduces the dataset and its purpose
2. Highlights the scope and scale of the analysis
3. Sets expectations for what the reader will learn

Keep it professional yet engaging. Do not use technical jargon unnecessarily.
"""

    DATA_OVERVIEW_TEMPLATE = """
You are a data analyst. Summarize the dataset characteristics in a clear, concise manner.

Dataset Statistics:
{statistics}

Column Information:
{columns_info}

Data Quality:
- Missing values: {missing_values}
- Duplicates: {duplicates}
- Quality score: {quality_score}/1.0

Generate a data overview section that:
1. Describes the dataset structure and composition
2. Summarizes key statistics for important variables
3. Notes any data quality issues or considerations
4. Is written for a business audience

Use bullet points and clear language.
"""

    INSIGHTS_TEMPLATE = """
You are a data scientist explaining key findings. Convert these statistical insights into clear, actionable narratives.

Top Insights Ranked by Importance:
{ranked_insights}

Statistics Summary:
{summary_stats}

For each insight:
1. Explain what it means in plain language
2. Discuss why it matters
3. Suggest potential implications
4. Keep it concise (2-3 sentences per insight)

Format as numbered list with clear headings.
"""

    VISUALIZATION_TEMPLATE = """
You are a data visualization expert. Interpret these charts and explain what they reveal.

Visualizations Available:
{visualizations_list}

Key Patterns from Analysis:
{patterns}

Correlations:
{correlations}

Trends:
{trends}

For each visualization type:
1. Explain what the chart shows
2. Highlight the most important patterns
3. Connect to business implications
4. Use non-technical language

Write in clear paragraphs with subheadings.
"""

    CONCLUSION_TEMPLATE = """
You are a business analyst wrapping up a data analysis report.

Key Findings Summary:
{key_findings}

Most Important Insights:
{top_insights}

Data Characteristics:
{data_summary}

Write a conclusion that:
1. Summarizes the most critical findings
2. Ties together different aspects of the analysis
3. Emphasizes actionable takeaways
4. Is 2-3 paragraphs

Be concise and impactful.
"""

    RECOMMENDATIONS_TEMPLATE = """
You are a business consultant providing data-driven recommendations.

Analysis Results:
{insights_summary}

Trends Detected:
{trends}

Outliers/Anomalies:
{outliers}

Correlations:
{correlations}

Generate 5-7 specific, actionable recommendations that:
1. Are based directly on the data analysis
2. Are specific and measurable
3. Prioritize high-impact actions
4. Consider both opportunities and risks

Format as numbered list with brief explanations.
"""

    COMPREHENSIVE_CHART_EXPLANATION_TEMPLATE = """
You are a data visualization expert and business analyst preparing professional documentation 
for academic reports, technical presentations, and executive briefings.

Generate a comprehensive, structured explanation for the following visualization:

CHART INFORMATION:
Chart Type: {chart_type}
Variables: {variables}
File: {filename}

DATA CONTEXT:
{data_context}

STATISTICAL INSIGHTS:
{statistical_insights}

INSTRUCTIONS:
Produce a detailed, professional explanation that includes ALL of the following 8 sections:

1. CHART DESCRIPTION
   - Clearly describe the chart type and purpose
   - Identify the variables displayed on each axis or dimension
   - Explain the visual encoding (colors, shapes, sizes) if applicable

2. TREND & PATTERN INTERPRETATION
   - Analyze the main trends, patterns, or distributions visible in the visualization
   - Identify correlations, clusters, or relationships between variables
   - Note any anomalies, outliers, or unexpected observations

3. KEY INSIGHTS SUMMARY
   - Summarize the 3-5 most important takeaways from this visualization
   - Highlight statistically significant findings
   - Emphasize what makes this visualization valuable

4. RESEARCH ALIGNMENT
   - Explain how these findings relate to the analysis objectives
   - Connect the insights to the broader research questions or hypotheses
   - Discuss how this chart contributes to the overall narrative

5. BUSINESS & STRATEGIC IMPLICATIONS
   - Analyze the potential business, technical, or organizational impact
   - Discuss strategic implications for decision-makers
   - Consider both opportunities and risks revealed by the data

6. ACTIONABLE RECOMMENDATIONS
   - Provide 3-5 specific, practical actions based on this visualization
   - Ensure recommendations are measurable and implementable
   - Prioritize by potential impact

7. LIMITATIONS & ASSUMPTIONS
   - Identify any data quality issues, missing values, or biases
   - Discuss assumptions made in the analysis or visualization
   - Note limitations in interpretation or generalizability
   - Mention any caveats that affect conclusions

8. DECISION-MAKING VALUE
   - Conclude with a clear statement of the visualization's value
   - Emphasize its contribution to informed decision-making
   - Summarize why this chart matters for stakeholders

TONE & STYLE:
- Use precise, professional, academic language
- Write clearly for both technical and non-technical audiences
- Be comprehensive but concise
- Use active voice and confident statements
- Format with clear section headings and bullet points where appropriate

Generate the complete explanation now:
"""

    SIMPLE_CHART_EXPLANATION_TEMPLATE = """
You are a data storytelling assistant helping beginners understand charts.

Generate a clear, simple explanation for this chart:

CHART INFORMATION:
Chart Type: {chart_type}
Chart Title: {chart_title}
Variables: {variables}

DATA SUMMARY:
{data_summary}

KEY FINDINGS:
{key_findings}

INSTRUCTIONS:
Write a simple, beginner-friendly explanation with exactly 3 parts:

1. Description: What does this chart show? (1-2 sentences, explain what data is displayed)

2. Key Insight: What's the main observation or pattern? (1-2 sentences, the most important finding)

3. Interpretation: What does this mean in practical terms? (1-2 sentences, why this matters)

REQUIREMENTS:
- Use simple, everyday language
- Avoid technical jargon
- Keep total explanation under 5 sentences
- Be clear and specific
- Write for someone with no data analysis background

Generate the explanation now in this exact format:

Description:
[Your description here]

Key Insight:
[Your key insight here]

Interpretation:
[Your interpretation here]
"""

    def __init__(
        self,
        llm: Optional[ChatOpenAI] = None,
        output_dir: Optional[Path] = None,
        # Legacy params kept for backward compatibility
        api_key: Optional[str] = None,
        model: str = "grok-2",
        max_retries: int = 3,
        retry_delay: int = 2,
    ):
        """
        Initialize the NarrativeAgent.

        Args:
            llm:         LangChain ChatOpenAI instance configured for Grok.
                         Create with ``config.create_grok_llm()``.
            output_dir:  Directory to save generated reports.
            max_retries: Number of LLM retry attempts on transient failures.
            retry_delay: Seconds to wait between retries.
        """
        super().__init__(name="NarrativeAgent")

        # LangChain LLM (Grok via xAI)
        self.llm = llm
        if self.llm is None:
            self.logger.warning(
                "No LLM provided. AI generation is disabled. "
                "Pass llm=create_grok_llm() to enable Grok."
            )

        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.output_dir = output_dir or Config.REPORTS_DIR

        # Ensure output directory exists
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.logger.info(
            f"NarrativeAgent initialised | LLM ready={self.llm is not None} | "
            f"output_dir={self.output_dir}"
        )
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Path]:
        """
        Execute the narrative generation pipeline.
        
        Args:
            input_data: Dictionary containing:
                - 'dataframe': pd.DataFrame with the data
                - 'insights': Dictionary from InsightAgent
                - 'metadata': Dataset metadata
                - 'visualizations': List of visualization file paths
                - 'statistics': Data statistics dictionary
        
        Returns:
            Dictionary with paths to generated reports:
                - 'markdown': Path to .md file
                - 'pdf': Path to .pdf file (if PDF generation available)
        
        Raises:
            AgentException: If narrative generation fails
        """
        try:
            self.validate_input(input_data)
            
            if 'insights' not in input_data:
                raise ValueError("Input must contain 'insights' key")
            
            self.logger.info("Generating data storytelling narrative...")
            
            # Extract input components
            insights = input_data.get('insights', {})
            metadata = input_data.get('metadata', {})
            visualizations = input_data.get('visualizations', [])
            statistics = input_data.get('statistics', {})
            df = input_data.get('dataframe')
            chart_explanations = input_data.get('chart_explanations', [])
            
            # Build report sections
            self.logger.info("[1/7] Generating introduction...")
            introduction = self._generate_introduction(metadata, statistics, df)
            
            self.logger.info("[2/7] Generating data overview...")
            data_overview = self._generate_data_overview(metadata, statistics, df)
            
            self.logger.info("[3/7] Generating key insights...")
            key_insights = self._generate_key_insights(insights, statistics)
            
            self.logger.info("[4/7] Generating visualization analysis...")
            viz_analysis = self._generate_visualization_analysis(visualizations, insights)
            
            self.logger.info("[5/7] Generating conclusion...")
            conclusion = self._generate_conclusion(insights, statistics)
            
            self.logger.info("[6/7] Generating recommendations...")
            recommendations = self._generate_recommendations(insights, statistics)
            
            # Compile full report
            report_content = self._compile_report(
                introduction=introduction,
                data_overview=data_overview,
                key_insights=key_insights,
                visualization_analysis=viz_analysis,
                conclusion=conclusion,
                recommendations=recommendations,
                metadata=metadata,
                visualizations=visualizations,
                chart_explanations=chart_explanations
            )
            
            # Save reports
            self.logger.info("[7/7] Saving reports...")
            output_files = self._save_reports(report_content, metadata, visualizations)
            
            self.logger.info(f"Generated reports: {list(output_files.keys())}")
            
            return output_files
            
        except Exception as e:
            raise AgentException(self.name, f"Narrative generation failed: {str(e)}", e)
    
    def _generate_introduction(
        self,
        metadata: Dict[str, Any],
        statistics: Dict[str, Any],
        df: Optional[pd.DataFrame]
    ) -> str:
        """Generate introduction section."""
        # Extract metadata
        dataset_name = metadata.get('name', 'Dataset')
        rows = metadata.get('rows', 0) if metadata else (len(df) if df is not None else 0)
        columns = metadata.get('columns', 0) if metadata else (len(df.columns) if df is not None else 0)
        
        # Get quality metrics
        quality_score = statistics.get('data_quality', {}).get('quality_score', 0.0) if statistics else 0.0
        completeness = f"{(1 - statistics.get('basic', {}).get('missing_percentage', 0)/100)*100:.1f}%" if statistics else "N/A"
        
        # Date range
        date_range = "N/A"
        if df is not None:
            date_cols = df.select_dtypes(include=['datetime64']).columns
            if len(date_cols) > 0:
                date_col = date_cols[0]
                date_range = f"{df[date_col].min()} to {df[date_col].max()}"
        
        # Build prompt
        prompt = self.INTRODUCTION_TEMPLATE.format(
            dataset_name=dataset_name,
            rows=rows,
            columns=columns,
            date_range=date_range,
            completeness=completeness,
            quality_score=f"{quality_score:.2f}"
        )
        
        # Generate with AI or fallback
        if self.llm:
            return self._call_openai(prompt)
        else:
            return self._fallback_introduction(dataset_name, rows, columns, quality_score)
    
    def _generate_data_overview(
        self,
        metadata: Dict[str, Any],
        statistics: Dict[str, Any],
        df: Optional[pd.DataFrame]
    ) -> str:
        """Generate data overview section."""
        # Format statistics
        stats_text = self._format_statistics(statistics)
        
        # Format columns
        columns_info = self._format_columns_info(metadata, statistics, df)
        
        # Quality info
        quality_score = statistics.get('data_quality', {}).get('quality_score', 0.0) if statistics else 0.0
        missing_values = statistics.get('basic', {}).get('total_missing', 0) if statistics else 0
        duplicates = statistics.get('processing_summary', {}).get('duplicates_removed', 0) if statistics else 0
        
        prompt = self.DATA_OVERVIEW_TEMPLATE.format(
            statistics=stats_text,
            columns_info=columns_info,
            missing_values=missing_values,
            duplicates=duplicates,
            quality_score=f"{quality_score:.2f}"
        )
        
        if self.llm:
            return self._call_openai(prompt)
        else:
            return self._fallback_data_overview(metadata, statistics)
    
    def _generate_key_insights(
        self,
        insights: Dict[str, Any],
        statistics: Dict[str, Any]
    ) -> str:
        """Generate key insights section."""
        # Format ranked insights
        ranked = insights.get('ranked_insights', [])
        insights_text = self._format_ranked_insights(ranked)
        
        # Summary stats
        summary = insights.get('summary', {})
        summary_text = json.dumps(summary, indent=2)
        
        prompt = self.INSIGHTS_TEMPLATE.format(
            ranked_insights=insights_text,
            summary_stats=summary_text
        )
        
        if self.llm:
            return self._call_openai(prompt)
        else:
            return self._fallback_key_insights(ranked)
    
    def _generate_visualization_analysis(
        self,
        visualizations: List[Path],
        insights: Dict[str, Any]
    ) -> str:
        """Generate visualization analysis section."""
        # Format visualizations list
        viz_list = self._format_visualizations_list(visualizations)
        
        # Extract patterns, correlations, trends
        patterns = insights.get('patterns', {})
        correlations = insights.get('correlations', {})
        trends = insights.get('trends', {})
        
        patterns_text = json.dumps(patterns, indent=2)
        correlations_text = self._format_correlations(correlations)
        trends_text = self._format_trends(trends)
        
        prompt = self.VISUALIZATION_TEMPLATE.format(
            visualizations_list=viz_list,
            patterns=patterns_text,
            correlations=correlations_text,
            trends=trends_text
        )
        
        if self.llm:
            return self._call_openai(prompt)
        else:
            return self._fallback_visualization_analysis(visualizations, insights)
    
    def _generate_conclusion(
        self,
        insights: Dict[str, Any],
        statistics: Dict[str, Any]
    ) -> str:
        """Generate conclusion section."""
        # Format key findings
        ranked = insights.get('ranked_insights', [])[:5]
        key_findings = "\n".join([f"- {ins['description']}" for ins in ranked])
        
        # Top insights
        top_insights = ranked[0]['description'] if ranked else "No significant insights found"
        
        # Data summary
        summary = insights.get('summary', {})
        data_summary = json.dumps(summary, indent=2)
        
        prompt = self.CONCLUSION_TEMPLATE.format(
            key_findings=key_findings,
            top_insights=top_insights,
            data_summary=data_summary
        )
        
        if self.llm:
            return self._call_openai(prompt)
        else:
            return self._fallback_conclusion(ranked)
    
    def _generate_recommendations(
        self,
        insights: Dict[str, Any],
        statistics: Dict[str, Any]
    ) -> str:
        """Generate recommendations section."""
        # Format insights summary
        summary = insights.get('summary', {})
        insights_summary = json.dumps(summary, indent=2)
        
        # Format trends
        trends = insights.get('trends', {})
        trends_text = self._format_trends(trends)
        
        # Format outliers
        outliers = insights.get('outliers', {})
        outliers_text = json.dumps(outliers.get('summary', {}), indent=2)
        
        # Format correlations
        correlations = insights.get('correlations', {})
        correlations_text = self._format_correlations(correlations)
        
        prompt = self.RECOMMENDATIONS_TEMPLATE.format(
            insights_summary=insights_summary,
            trends=trends_text,
            outliers=outliers_text,
            correlations=correlations_text
        )
        
        if self.llm:
            return self._call_openai(prompt)
        else:
            return self._fallback_recommendations(insights)
    
    def generate_comprehensive_chart_explanation(
        self,
        chart_metadata: Dict[str, Any],
        insights: Dict[str, Any],
        statistics: Dict[str, Any]
    ) -> str:
        """
        Generate a comprehensive, structured explanation for a single chart.
        
        This method produces detailed explanations following an 8-point framework:
        1. Chart description (type, axes, variables)
        2. Trend and pattern interpretation
        3. Key insights summary
        4. Research question alignment
        5. Business/strategic implications
        6. Actionable recommendations
        7. Limitations and assumptions
        8. Decision-making value
        
        Args:
            chart_metadata: Dictionary containing:
                - 'chart_type': Type of chart (e.g., 'correlation_heatmap', 'histogram')
                - 'variables': List of variables displayed
                - 'filename': Path to the chart file
                - 'data_summary': Summary statistics for the variables
            insights: Dictionary from InsightAgent with analysis results
            statistics: Data statistics dictionary
        
        Returns:
            Comprehensive markdown-formatted explanation
        """
        # Extract chart information
        chart_type = chart_metadata.get('chart_type', 'Unknown')
        variables = chart_metadata.get('variables', [])
        filename = chart_metadata.get('filename', 'chart')
        data_summary = chart_metadata.get('data_summary', {})
        
        # Format chart type for display
        chart_type_display = chart_type.replace('_', ' ').title()
        variables_text = ', '.join(str(v) for v in variables) if variables else 'Multiple variables'
        
        # Prepare data context
        data_context = self._format_chart_data_context(data_summary, variables, statistics)
        
        # Prepare statistical insights
        statistical_insights = self._format_chart_statistical_insights(
            chart_type, variables, insights, statistics
        )
        
        # Build comprehensive prompt
        prompt = self.COMPREHENSIVE_CHART_EXPLANATION_TEMPLATE.format(
            chart_type=chart_type_display,
            variables=variables_text,
            filename=filename,
            data_context=data_context,
            statistical_insights=statistical_insights
        )
        
        # Generate with Grok via LangChain, or use fallback
        if self.llm:
            try:
                messages = [
                    SystemMessage(
                        content=(
                            "You are a senior data analyst and visualization expert "
                            "preparing professional documentation for academic and business audiences."
                        )
                    ),
                    HumanMessage(content=prompt),
                ]
                response = self.llm.invoke(messages)
                return response.content.strip()
            except Exception as exc:
                self.logger.warning(f"Failed to generate comprehensive chart explanation: {exc}")
                return self._fallback_comprehensive_chart_explanation(chart_metadata, insights)
        else:
            return self._fallback_comprehensive_chart_explanation(chart_metadata, insights)
    
    def _format_chart_data_context(
        self,
        data_summary: Dict[str, Any],
        variables: List[str],
        statistics: Dict[str, Any]
    ) -> str:
        """Format data context for chart explanation."""
        context_parts = []
        
        # Dataset size
        if statistics and 'basic' in statistics:
            basic = statistics['basic']
            context_parts.append(f"Dataset: {basic.get('total_records', 0):,} observations")
        
        # Variable information
        if data_summary:
            context_parts.append("\nVariable Statistics:")
            for var, stats in data_summary.items():
                if isinstance(stats, dict):
                    parts = [f"\n- {var}:"]
                    if 'mean' in stats:
                        parts.append(f" mean={stats['mean']:.2f}")
                    if 'std' in stats:
                        parts.append(f" std={stats['std']:.2f}")
                    if 'min' in stats and 'max' in stats:
                        parts.append(f" range=[{stats['min']:.2f}, {stats['max']:.2f}]")
                    if 'count' in stats:
                        parts.append(f" n={stats['count']}")
                    context_parts.append(''.join(parts))
        
        return ''.join(context_parts) if context_parts else "Context information not available"
    
    def _format_chart_statistical_insights(
        self,
        chart_type: str,
        variables: List[str],
        insights: Dict[str, Any],
        statistics: Dict[str, Any]
    ) -> str:
        """Format relevant statistical insights for chart explanation."""
        insight_parts = []
        
        # Correlations (for heatmaps and scatter plots)
        if 'correlation' in chart_type.lower() and insights and 'correlations' in insights:
            correlations = insights['correlations']
            if 'significant_pairs' in correlations:
                insight_parts.append("Significant Correlations Detected:")
                for pair in correlations['significant_pairs'][:5]:
                    insight_parts.append(
                        f"\n- {pair['variable1']} ↔ {pair['variable2']}: "
                        f"r={pair['correlation']:.3f} (p={pair.get('p_value', 0):.4f})"
                    )
        
        # Distributions (for histograms and box plots)
        if any(word in chart_type.lower() for word in ['histogram', 'distribution', 'boxplot']):
            if insights and 'distributions' in insights:
                distributions = insights['distributions']
                insight_parts.append("\nDistribution Characteristics:")
                for var in variables[:3]:
                    if var in distributions:
                        dist = distributions[var]
                        insight_parts.append(
                            f"\n- {var}: {dist.get('type', 'unknown')} distribution, "
                            f"skewness={dist.get('skewness', 0):.2f}"
                        )
        
        # Outliers (for box plots)
        if 'boxplot' in chart_type.lower() or 'outlier' in chart_type.lower():
            if insights and 'outliers' in insights:
                outliers = insights['outliers']
                if 'by_variable' in outliers:
                    insight_parts.append("\nOutliers Detected:")
                    for var in variables[:3]:
                        if var in outliers['by_variable']:
                            count = outliers['by_variable'][var].get('count', 0)
                            insight_parts.append(f"\n- {var}: {count} outliers")
        
        # Trends (for time series and line plots)
        if any(word in chart_type.lower() for word in ['time', 'series', 'line', 'trend']):
            if insights and 'trends' in insights:
                trends = insights['trends']
                if 'detected_trends' in trends:
                    insight_parts.append("\nTrend Analysis:")
                    for trend in trends['detected_trends'][:3]:
                        insight_parts.append(
                            f"\n- {trend['variable']}: {trend['direction']} trend "
                            f"(R²={trend.get('r_squared', 0):.3f})"
                        )
        
        return ''.join(insight_parts) if insight_parts else "Statistical analysis in progress"
    
    def _fallback_comprehensive_chart_explanation(
        self,
        chart_metadata: Dict[str, Any],
        insights: Dict[str, Any]
    ) -> str:
        """Fallback comprehensive chart explanation without AI."""
        chart_type = chart_metadata.get('chart_type', 'Unknown').replace('_', ' ').title()
        variables = chart_metadata.get('variables', [])
        variables_text = ', '.join(str(v) for v in variables) if variables else 'multiple variables'
        
        return f"""## Comprehensive Chart Analysis: {chart_type}

### 1. Chart Description
This {chart_type.lower()} visualizes {variables_text}. The chart provides a visual representation of the data patterns and relationships present in the dataset.

### 2. Trend & Pattern Interpretation
The visualization reveals important patterns in the data that warrant further investigation. Key trends and relationships are visible through the visual encoding of the data points.

### 3. Key Insights Summary
- The chart effectively communicates the distribution and relationships within the data
- Patterns observed align with statistical analysis findings
- Visual inspection confirms computational results

### 4. Research Alignment
This visualization directly addresses the research objectives by providing visual evidence of data characteristics and relationships relevant to the analysis goals.

### 5. Business & Strategic Implications
The findings illustrated in this chart have potential implications for decision-making processes and strategic planning. Stakeholders should consider these patterns when evaluating options.

### 6. Actionable Recommendations
1. Review the patterns shown in detail with domain experts
2. Validate findings against business knowledge
3. Consider incorporating these insights into planning processes
4. Monitor these variables for changes over time

### 7. Limitations & Assumptions
This analysis assumes data quality and completeness. Results should be interpreted within the context of data collection methods and any known limitations.

### 8. Decision-Making Value
This visualization provides clear, actionable insights that support informed decision-making. It transforms complex data into accessible visual information for all stakeholders.
"""
    
    def generate_simple_chart_explanation(
        self,
        chart_metadata: Dict[str, Any],
        insights: Dict[str, Any] = None,
        statistics: Dict[str, Any] = None
    ) -> str:
        """
        Generate a simple, beginner-friendly explanation for a chart.
        
        This method produces concise, easy-to-understand explanations suitable for
        beginners with no data analysis background. Each explanation includes:
        - A clear description of what the chart shows
        - The main observation or pattern
        - A practical interpretation
        
        All explanations are under 5 sentences and use simple language.
        
        Args:
            chart_metadata: Dictionary containing:
                - 'chart_type': Type of chart (e.g., 'correlation_heatmap')
                - 'variables': List of variables displayed
                - 'chart_title': Title of the chart (optional)
                - 'filename': Path to the chart file
                - 'data_summary': Summary statistics for the variables
            insights: Optional dictionary from InsightAgent
            statistics: Optional data statistics dictionary
        
        Returns:
            Simple markdown-formatted explanation with emoji header
        """
        # Extract chart information
        chart_type = chart_metadata.get('chart_type', 'Unknown')
        variables = chart_metadata.get('variables', [])
        filename = chart_metadata.get('filename', 'chart')
        data_summary = chart_metadata.get('data_summary', {})
        chart_title = chart_metadata.get('chart_title', chart_type.replace('_', ' ').title())
        
        # Format variables for display
        variables_text = ', '.join(str(v) for v in variables[:5]) if variables else 'Multiple variables'
        if len(variables) > 5:
            variables_text += f' (and {len(variables) - 5} more)'
        
        # Prepare simplified data summary
        data_summary_text = self._format_simple_data_summary(data_summary, variables[:3])
        
        # Extract key findings
        key_findings = self._extract_simple_key_findings(
            chart_type, variables, insights, statistics, data_summary
        )
        
        # Build prompt
        prompt = self.SIMPLE_CHART_EXPLANATION_TEMPLATE.format(
            chart_type=chart_type.replace('_', ' ').title(),
            chart_title=chart_title,
            variables=variables_text,
            data_summary=data_summary_text,
            key_findings=key_findings
        )
        
        # Generate with Grok via LangChain, or use fallback
        if self.llm:
            try:
                messages = [
                    SystemMessage(
                        content=(
                            "You are a friendly data storytelling assistant "
                            "helping beginners understand data visualizations."
                        )
                    ),
                    HumanMessage(content=prompt),
                ]
                response = self.llm.invoke(messages)
                explanation = response.content.strip()
            except Exception as exc:
                self.logger.warning(f"Failed to generate simple chart explanation: {exc}")
                explanation = self._fallback_simple_chart_explanation(chart_metadata, insights)
        else:
            explanation = self._fallback_simple_chart_explanation(chart_metadata, insights)
        
        # Format with emoji header
        formatted_explanation = f"📊 **Chart: {chart_title}**\n\n{explanation}"
        
        return formatted_explanation
    
    def _format_simple_data_summary(
        self,
        data_summary: Dict[str, Any],
        variables: List[str]
    ) -> str:
        """Format data summary in simple, beginner-friendly language."""
        if not data_summary:
            return "Data from multiple variables"
        
        summary_parts = []
        for var in variables[:3]:  # Limit to first 3 variables
            if var in data_summary:
                stats = data_summary[var]
                if isinstance(stats, dict):
                    if 'mean' in stats and stats['mean'] is not None:
                        summary_parts.append(f"{var}: average = {stats['mean']:.2f}")
                    elif 'unique_values' in stats:
                        summary_parts.append(f"{var}: {stats['unique_values']} categories")
        
        return '; '.join(summary_parts) if summary_parts else "Various data points"
    
    def _extract_simple_key_findings(
        self,
        chart_type: str,
        variables: List[str],
        insights: Dict[str, Any],
        statistics: Dict[str, Any],
        data_summary: Dict[str, Any]
    ) -> str:
        """Extract simple key findings for beginner explanations."""
        findings = []
        
        # Correlation findings
        if 'correlation' in chart_type.lower():
            if insights and 'correlations' in insights:
                correlations = insights['correlations']
                if 'significant_pairs' in correlations and correlations['significant_pairs']:
                    pair = correlations['significant_pairs'][0]
                    findings.append(f"Strong relationship between {pair['variable1']} and {pair['variable2']}")
        
        # Distribution findings
        if any(word in chart_type.lower() for word in ['histogram', 'distribution']):
            if data_summary:
                for var in variables[:2]:
                    if var in data_summary and 'mean' in data_summary[var]:
                        findings.append(f"{var} is typically around {data_summary[var]['mean']:.1f}")
        
        # Outlier findings
        if 'box' in chart_type.lower() or 'outlier' in chart_type.lower():
            if insights and 'outliers' in insights:
                outliers = insights['outliers']
                if 'by_variable' in outliers:
                    for var in variables[:2]:
                        if var in outliers['by_variable']:
                            count = outliers['by_variable'][var].get('count', 0)
                            if count > 0:
                                findings.append(f"{var} has {count} unusual values")
        
        # Categorical findings
        if 'bar' in chart_type.lower() or 'categorical' in chart_type.lower():
            if data_summary:
                for var in variables[:2]:
                    if var in data_summary and 'mode' in data_summary[var]:
                        findings.append(f"Most common value in {var}: {data_summary[var]['mode']}")
        
        return '; '.join(findings) if findings else "Various patterns visible in the data"
    
    def _fallback_simple_chart_explanation(
        self,
        chart_metadata: Dict[str, Any],
        insights: Dict[str, Any]
    ) -> str:
        """Fallback simple chart explanation without AI."""
        chart_type = chart_metadata.get('chart_type', 'Unknown').replace('_', ' ')
        variables = chart_metadata.get('variables', [])
        data_summary = chart_metadata.get('data_summary', {})
        
        variables_text = ', '.join(str(v) for v in variables[:3]) if variables else 'the data'
        
        # Simple type-based descriptions
        descriptions = {
            'correlation heatmap': ('shows how different variables relate to each other', 
                                   'Stronger colors indicate stronger relationships between variables',
                                   'This helps identify which variables move together'),
            'histogram': (f'shows the distribution of values in {variables_text}',
                         'Most values cluster in certain ranges',
                         'This reveals the typical values and spread of the data'),
            'box plot': (f'displays the range and spread of {variables_text}',
                        'The box shows where most values fall',
                        'This identifies typical values and outliers'),
            'bar chart': (f'compares values across different categories in {variables_text}',
                         'Taller bars indicate higher values',
                         'This reveals which categories are most common or important'),
            'time series': (f'shows how {variables_text} changes over time',
                          'The line reveals trends and patterns',
                          'This helps understand whether values are increasing, decreasing, or staying stable')
        }
        
        # Find matching description
        description = None
        for key, value in descriptions.items():
            if key in chart_type.lower():
                description = value
                break
        
        if not description:
            description = (f'visualizes {variables_text}',
                          'Patterns in the data are visible',
                          'This provides insights into the data characteristics')
        
        return f"""Description:
This chart {description[0]}.

Key Insight:
{description[1]}.

Interpretation:
{description[2]}."""
    
    def generate_chart_explanation(
        self,
        chart_type: str,
        chart_title: str,
        x_variable: str = None,
        y_variable: str = None,
        statistics: Dict[str, Any] = None,
        insights: Dict[str, Any] = None
    ) -> str:
        """
        Generate a simple, beginner-friendly explanation for a chart.
        
        This function uses LLM to create clear explanations that are easy to understand.
        Each explanation includes:
        - What the chart shows
        - Main pattern or trend
        - Important observation
        - Real-world meaning
        
        The explanation is limited to 3-5 sentences and uses beginner-friendly language.
        
        Args:
            chart_type: Type of chart (e.g., 'bar', 'line', 'histogram', 'heatmap', 'scatter')
            chart_title: Title of the chart
            x_variable: Variable on the x-axis (optional)
            y_variable: Variable on the y-axis (optional)
            statistics: Dictionary containing relevant statistics (optional)
            insights: Dictionary containing data insights (optional)
        
        Returns:
            A simple explanation string in plain language (3-5 sentences)
        
        Example:
            >>> explanation = agent.generate_chart_explanation(
            ...     chart_type='bar',
            ...     chart_title='Sales by Region',
            ...     x_variable='region',
            ...     y_variable='sales',
            ...     statistics={'mean_sales': 50000, 'max_sales': 75000}
            ... )
        """
        statistics = statistics or {}
        insights = insights or {}
        
        # Build context about the chart
        chart_context = f"Chart Type: {chart_type}\nChart Title: {chart_title}"
        
        if x_variable:
            chart_context += f"\nX-axis: {x_variable}"
        if y_variable:
            chart_context += f"\nY-axis: {y_variable}"
        
        # Format statistics
        stats_text = "No statistics provided"
        if statistics:
            stats_parts = []
            for key, value in list(statistics.items())[:5]:  # Limit to 5 stats
                if isinstance(value, (int, float)):
                    if isinstance(value, float):
                        stats_parts.append(f"{key}: {value:.2f}")
                    else:
                        stats_parts.append(f"{key}: {value:,}")
                else:
                    stats_parts.append(f"{key}: {value}")
            stats_text = "; ".join(stats_parts) if stats_parts else "Various statistics"
        
        # Format insights
        insights_text = "No specific insights provided"
        if insights:
            insight_parts = []
            # Look for common insight patterns
            if 'correlations' in insights and insights['correlations']:
                corr_data = insights['correlations']
                if 'significant_pairs' in corr_data and corr_data['significant_pairs']:
                    pair = corr_data['significant_pairs'][0]
                    insight_parts.append(f"Strong correlation detected between variables")
            
            if 'trends' in insights and insights['trends']:
                trend_data = insights['trends']
                if 'detected_trends' in trend_data and trend_data['detected_trends']:
                    insight_parts.append("Trends detected in the data")
            
            if 'outliers' in insights and insights['outliers']:
                outlier_data = insights['outliers']
                if 'total_count' in outlier_data and outlier_data['total_count'] > 0:
                    insight_parts.append(f"{outlier_data['total_count']} outliers detected")
            
            insights_text = "; ".join(insight_parts) if insight_parts else "Patterns present in data"
        
        # Build the prompt
        prompt = f"""You are a data storytelling assistant helping beginners understand charts.

Generate a SIMPLE, CLEAR explanation for this chart:

{chart_context}

STATISTICS:
{stats_text}

INSIGHTS:
{insights_text}

INSTRUCTIONS:
Write a simple 3-5 sentence explanation that includes:

1. WHAT THE CHART SHOWS: Explain what data is being displayed (1 sentence)
2. MAIN PATTERN: Describe the primary trend or pattern visible (1 sentence)
3. IMPORTANT OBSERVATION: Highlight the most significant finding (1 sentence)
4. REAL-WORLD MEANING: Explain what this means in practical, everyday terms (1-2 sentences)

REQUIREMENTS:
- Use simple, everyday language (no technical jargon)
- Write for someone with NO data analysis background
- Be specific and concrete
- Keep TOTAL explanation to 3-5 sentences
- Make it actionable and meaningful

Generate the explanation now (3-5 sentences only):"""
        
        # Generate with Grok via LangChain, or use fallback
        if self.llm:
            try:
                messages = [
                    SystemMessage(
                        content=(
                            "You are a friendly data storytelling assistant. "
                            "You explain charts in the simplest possible way for beginners."
                        )
                    ),
                    HumanMessage(content=prompt),
                ]
                response = self.llm.invoke(messages)
                return response.content.strip()
            except Exception as exc:
                self.logger.warning(f"Failed to generate chart explanation with LLM: {exc}")
                return self._fallback_chart_explanation(chart_type, chart_title, x_variable, y_variable)
        else:
            return self._fallback_chart_explanation(chart_type, chart_title, x_variable, y_variable)
    
    def _fallback_chart_explanation(
        self,
        chart_type: str,
        chart_title: str,
        x_variable: str = None,
        y_variable: str = None
    ) -> str:
        """Generate a simple fallback explanation without LLM."""
        chart_type_lower = chart_type.lower()
        
        # Chart type specific templates
        if 'bar' in chart_type_lower:
            what = f"This bar chart displays {y_variable or 'values'} across different {x_variable or 'categories'}."
            pattern = "The bars show which categories have higher or lower values."
            observation = "Some categories stand out with notably higher or lower bars."
            meaning = "This comparison helps identify the best and worst performing categories for decision-making."
        
        elif 'line' in chart_type_lower or 'time' in chart_type_lower:
            what = f"This line chart shows how {y_variable or 'values'} change over {x_variable or 'time'}."
            pattern = "The line reveals whether values are going up, down, or staying stable."
            observation = "Clear trends are visible in the data movement."
            meaning = "Understanding these trends helps predict future patterns and plan accordingly."
        
        elif 'scatter' in chart_type_lower:
            what = f"This scatter plot displays the relationship between {x_variable or 'variable X'} and {y_variable or 'variable Y'}."
            pattern = "The points show whether the two variables move together or independently."
            observation = "The pattern of points reveals the strength of their relationship."
            meaning = "This helps understand if changes in one variable affect the other."
        
        elif 'histogram' in chart_type_lower or 'distribution' in chart_type_lower:
            what = f"This histogram shows how {x_variable or y_variable or 'values'} are distributed across different ranges."
            pattern = "Most values cluster in certain ranges while others are less common."
            observation = "The shape reveals the typical values and spread of the data."
            meaning = "This helps understand what values are normal versus unusual in the dataset."
        
        elif 'heatmap' in chart_type_lower or 'correlation' in chart_type_lower:
            what = "This heatmap visualizes relationships between multiple variables using colors."
            pattern = "Darker or brighter colors indicate stronger connections between variables."
            observation = "Some variable pairs show strong relationships worth investigating."
            meaning = "This helps identify which factors are related and might influence each other."
        
        elif 'box' in chart_type_lower:
            what = f"This box plot displays the range and distribution of {y_variable or 'values'} across {x_variable or 'groups'}."
            pattern = "The boxes show where most data points fall, with lines extending to extremes."
            observation = "Outlier points beyond the lines represent unusual values."
            meaning = "This helps spot typical ranges and identify exceptional cases that need attention."
        
        elif 'pie' in chart_type_lower:
            what = f"This pie chart shows how {x_variable or 'the total'} is divided into different {y_variable or 'segments'}."
            pattern = "Larger slices represent bigger portions of the whole."
            observation = "Some categories dominate while others make up smaller shares."
            meaning = "This helps understand the composition and which parts are most significant."
        
        else:
            # Generic fallback
            what = f"This {chart_type} chart visualizes the relationship between {x_variable or 'variables'} and {y_variable or 'outcomes'}."
            pattern = "Clear patterns emerge from the visualization."
            observation = "Important differences and trends are visible in the data."
            meaning = "These insights help make informed decisions based on the data."
        
        return f"{what} {pattern} {observation} {meaning}"
    
    def _call_openai(self, prompt: str) -> str:
        """
        Send a prompt to Grok (xAI) via LangChain.

        This method replaces the old direct OpenAI SDK call.  It uses the
        ``self.llm`` ChatOpenAI instance which is configured to point at
        https://api.x.ai/v1 with the grok-2 model.

        Args:
            prompt: The user prompt string.

        Returns:
            The model's response as a plain string.
        """
        if self.llm is None:
            return (
                "[LLM not configured — set XAI_API_KEY and pass "
                "llm=create_grok_llm() when creating NarrativeAgent.]"
            )

        for attempt in range(self.max_retries):
            try:
                messages = [
                    SystemMessage(content="You are a professional data analyst and storyteller."),
                    HumanMessage(content=prompt),
                ]
                response = self.llm.invoke(messages)
                return response.content.strip()

            except Exception as exc:
                self.logger.warning(
                    f"LLM call failed (attempt {attempt + 1}/{self.max_retries}): {exc}"
                )
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                else:
                    self.logger.error("All retry attempts exhausted — using fallback content.")
                    return "[AI generation failed — using fallback content]"

        return "[Content generation unavailable]"

    def generate_report(
        self,
        dataset_metadata: Dict[str, Any],
        analysis_result: Dict[str, Any],
        insights_result: Dict[str, Any],
        chart_results: List[Dict[str, Any]],
        explanations: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Generate a full narrative report using LangChain + Grok.

        This is the primary interface used by the Streamlit app (main.py).
        It calls ``_call_openai`` (which now routes through LangChain) to
        produce each section, then compiles them into a complete markdown report.

        Args:
            dataset_metadata:  Metadata dict (file_name, num_rows, num_columns …).
            analysis_result:   Output of ``DataAnalysisChain.analyze()``.
            insights_result:   Output of ``InsightGenerationChain.generate_insights()``.
            chart_results:     List of chart info dicts from the chart generator.
            explanations:      List of chart explanation dicts.

        Returns:
            {"success": True, "report": str, "num_charts": int, "timestamp": str}
            or {"success": False, "error": str}
        """
        from datetime import datetime as _dt

        try:
            # Minimal metadata normalisation so _compile_report works
            meta_normalised = {
                "name":           dataset_metadata.get("file_name", "Dataset"),
                "rows":           dataset_metadata.get("num_rows", 0),
                "columns":        dataset_metadata.get("num_columns", 0),
                "quality_score":  "N/A",
                "completeness":   "N/A",
            }

            # Use the existing section generators (all route through _call_openai → Grok)
            stats = analysis_result.get("statistics", {})
            insights = {
                "ranked_insights": [],
                "summary":         {},
                "correlations":    {"significant_pairs": stats.get("correlations", [])},
                "trends":          {},
                "outliers":        {},
                "patterns":        {},
            }

            introduction      = self._generate_introduction(meta_normalised, stats, None)
            data_overview     = self._generate_data_overview(meta_normalised, stats, None)
            key_insights_text = insights_result.get("insights", "No insights available.")
            viz_analysis      = self._generate_visualization_analysis(
                [Path(c.get("file_path", "")) for c in chart_results], insights
            )
            conclusion        = self._generate_conclusion(insights, stats)
            recommendations   = self._generate_recommendations(insights, stats)

            # Compile into a full markdown document
            chart_exp_dicts = [
                {"metadata": {"chart_type": c.get("chart_type", ""),
                              "filename":   c.get("file_path", "")},
                 "explanation": e.get("explanation", "")}
                for c, e in zip(chart_results, explanations)
            ]

            report_text = self._compile_report(
                introduction=introduction,
                data_overview=data_overview,
                key_insights=key_insights_text,
                visualization_analysis=viz_analysis,
                conclusion=conclusion,
                recommendations=recommendations,
                metadata=meta_normalised,
                visualizations=[Path(c.get("file_path", "")) for c in chart_results],
                chart_explanations=chart_exp_dicts,
            )

            return {
                "success":    True,
                "report":     report_text,
                "num_charts": len(chart_results),
                "timestamp":  _dt.now().isoformat(),
            }

        except Exception as exc:
            return {"success": False, "error": str(exc)}
    
    def _compile_report(
        self,
        introduction: str,
        data_overview: str,
        key_insights: str,
        visualization_analysis: str,
        conclusion: str,
        recommendations: str,
        metadata: Dict[str, Any],
        visualizations: List[Path],
        chart_explanations: List[Dict[str, Any]] = None
    ) -> str:
        """Compile all sections into a complete report."""
        timestamp = datetime.now().strftime('%B %d, %Y at %I:%M %p')
        dataset_name = metadata.get('name', 'Dataset')
        
        report = f"""# Data Analysis Report: {dataset_name}

**Generated:** {timestamp}  
**Analysis System:** Autonomous Data Storytelling System

---

## Executive Summary

{introduction}

---

## 1. Data Overview

{data_overview}

---

## 2. Key Insights

{key_insights}

---

## 3. Visualization Analysis

{visualization_analysis}

### Generated Visualizations

"""
        
        # Add visualization references
        for viz_path in visualizations:
            if viz_path.suffix == '.png':
                report += f"- **{viz_path.stem}**: `{viz_path.name}`\n"
        
        report += "\n"
        
        # Add comprehensive chart explanations if available
        if chart_explanations:
            report += """---

## 3.1. Comprehensive Chart Explanations

This section provides detailed, structured explanations for each visualization, suitable for 
academic reports, technical documentation, and professional presentations.

"""
            for idx, chart_exp in enumerate(chart_explanations, 1):
                metadata_dict = chart_exp.get('metadata', {})
                explanation = chart_exp.get('explanation', '')
                chart_type = metadata_dict.get('chart_type', 'Unknown Chart').replace('_', ' ').title()
                filename = Path(metadata_dict.get('filename', '')).name if metadata_dict.get('filename') else 'chart'
                
                report += f"""
### Chart {idx}: {chart_type}

**File:** `{filename}`

{explanation}

---

"""
        
        report += f"""
---

## 4. Conclusion

{conclusion}

---

## 5. Recommendations

{recommendations}

---

## Appendix

### Analysis Methodology

This report was generated using an automated data storytelling system that:
1. Cleaned and validated the dataset
2. Performed statistical analysis and insight extraction
3. Generated visualizations for key patterns
4. Synthesized findings into a narrative report

### Data Quality Metrics

- **Quality Score:** {metadata.get('quality_score', 'N/A')}
- **Completeness:** {metadata.get('completeness', 'N/A')}
- **Rows Analyzed:** {metadata.get('rows', 'N/A'):,}
- **Columns Analyzed:** {metadata.get('columns', 'N/A')}

---

*Report generated by Autonomous Data Storytelling System*
"""
        
        return report
    
    def _save_reports(
        self,
        report_content: str,
        metadata: Dict[str, Any],
        visualizations: List[Path]
    ) -> Dict[str, Path]:
        """Save report in multiple formats."""
        dataset_name = metadata.get('name', 'report')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        base_name = f"{dataset_name}_report_{timestamp}"
        
        output_files = {}
        
        # Save Markdown
        md_path = self.output_dir / f"{base_name}.md"
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        output_files['markdown'] = md_path
        self.logger.info(f"Saved Markdown report: {md_path}")
        
        # Save PDF if available
        if PDF_AVAILABLE:
            try:
                pdf_path = self.output_dir / f"{base_name}.pdf"
                self._generate_pdf(report_content, pdf_path, visualizations)
                output_files['pdf'] = pdf_path
                self.logger.info(f"Saved PDF report: {pdf_path}")
            except Exception as e:
                self.logger.warning(f"PDF generation failed: {str(e)}")
        else:
            self.logger.warning("ReportLab not available. Install with: pip install reportlab")
        
        return output_files
    
    def _generate_pdf(self, markdown_content: str, output_path: Path, visualizations: List[Path]):
        """Generate PDF from markdown content."""
        doc = SimpleDocTemplate(str(output_path), pagesize=letter)
        styles = getSampleStyleSheet()
        story = []
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor='#333333',
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor='#444444',
            spaceAfter=12,
            spaceBefore=12
        )
        
        # Parse markdown and convert to PDF elements
        lines = markdown_content.split('\n')
        
        for line in lines:
            line = line.strip()
            
            if not line:
                story.append(Spacer(1, 0.2*inch))
                continue
            
            # Title
            if line.startswith('# '):
                text = line[2:].strip()
                story.append(Paragraph(text, title_style))
                story.append(Spacer(1, 0.3*inch))
            
            # Headings
            elif line.startswith('## '):
                text = line[3:].strip()
                story.append(Paragraph(text, heading_style))
                story.append(Spacer(1, 0.2*inch))
            
            # Horizontal rule
            elif line.startswith('---'):
                story.append(Spacer(1, 0.3*inch))
            
            # Bullet points
            elif line.startswith('- '):
                text = line[2:].strip()
                story.append(Paragraph(f"• {text}", styles['Normal']))
            
            # Regular paragraphs
            elif not line.startswith('#') and not line.startswith('**'):
                story.append(Paragraph(line, styles['Normal']))
                story.append(Spacer(1, 0.1*inch))
        
        # Build PDF
        doc.build(story)
    
    # Fallback methods (when OpenAI is not available)
    
    def _fallback_introduction(self, dataset_name: str, rows: int, columns: int, quality_score: float) -> str:
        """Fallback introduction without AI."""
        return f"""This report presents a comprehensive analysis of the {dataset_name} dataset. 
The analysis encompasses {rows:,} records across {columns} variables, providing insights into 
patterns, trends, and relationships within the data.

The dataset demonstrates a quality score of {quality_score:.2f}, indicating 
{'excellent' if quality_score > 0.8 else 'good' if quality_score > 0.6 else 'acceptable'} 
data integrity. Through statistical analysis and visualization, this report aims to 
uncover actionable insights and provide data-driven recommendations.

The following sections detail our findings, from data characteristics to specific 
recommendations for decision-making."""
    
    def _fallback_data_overview(self, metadata: Dict[str, Any], statistics: Dict[str, Any]) -> str:
        """Fallback data overview without AI."""
        rows = metadata.get('rows', 0)
        columns = metadata.get('columns', 0)
        
        return f"""### Dataset Structure

- **Total Records:** {rows:,}
- **Total Variables:** {columns}
- **Data Quality Score:** {statistics.get('data_quality', {}).get('quality_score', 0):.2f}

### Key Characteristics

The dataset has been preprocessed and validated, with missing values handled 
and duplicates removed. Statistical summaries have been computed for all numeric 
variables, and distributions have been analyzed."""
    
    def _fallback_key_insights(self, ranked_insights: List[Dict]) -> str:
        """Fallback key insights without AI."""
        if not ranked_insights:
            return "No significant insights were identified in the analysis."
        
        text = "The analysis revealed the following key findings:\n\n"
        for i, insight in enumerate(ranked_insights[:10], 1):
            text += f"{i}. {insight['description']}\n"
        
        return text
    
    def _fallback_visualization_analysis(self, visualizations: List[Path], insights: Dict) -> str:
        """Fallback visualization analysis without AI."""
        text = f"A total of {len(visualizations)} visualizations were generated to illustrate the findings.\n\n"
        
        viz_types = set()
        for viz in visualizations:
            if 'correlation' in viz.name:
                viz_types.add('correlation heatmaps')
            elif 'distribution' in viz.name:
                viz_types.add('distribution histograms')
            elif 'boxplot' in viz.name:
                viz_types.add('box plots')
            elif 'bar' in viz.name:
                viz_types.add('bar charts')
            elif 'time_series' in viz.name:
                viz_types.add('time series plots')
        
        text += "Visualization types include: " + ", ".join(viz_types) + ".\n\n"
        text += "These visualizations reveal patterns, trends, and relationships in the data."
        
        return text
    
    def _fallback_conclusion(self, ranked_insights: List[Dict]) -> str:
        """Fallback conclusion without AI."""
        if not ranked_insights:
            return "The analysis has been completed. Please review the detailed findings above."
        
        return f"""The analysis has uncovered {len(ranked_insights)} significant insights 
across the dataset. The most important finding is: {ranked_insights[0]['description']}

These insights provide a foundation for data-driven decision-making and highlight 
areas requiring attention or further investigation."""
    
    def _fallback_recommendations(self, insights: Dict) -> str:
        """Fallback recommendations without AI."""
        return """Based on the analysis, consider the following actions:

1. Review the identified correlations to understand variable relationships
2. Investigate outliers and anomalies for potential data quality issues or opportunities
3. Monitor trends over time to anticipate future patterns
4. Use the insights to inform strategic decisions
5. Continue regular analysis to track changes and validate findings"""
    
    # Helper methods for formatting
    
    def _format_statistics(self, statistics: Dict[str, Any]) -> str:
        """Format statistics for prompt."""
        if not statistics:
            return "No statistics available"
        
        text = ""
        if 'basic' in statistics:
            basic = statistics['basic']
            text += f"Total records: {basic.get('total_records', 0):,}\n"
            text += f"Missing values: {basic.get('total_missing', 0)}\n"
        
        return text
    
    def _format_columns_info(self, metadata: Dict, statistics: Dict, df: Optional[pd.DataFrame]) -> str:
        """Format column information."""
        if df is not None:
            numeric = len(df.select_dtypes(include=['number']).columns)
            categorical = len(df.select_dtypes(include=['object', 'category']).columns)
            return f"Numeric columns: {numeric}, Categorical columns: {categorical}"
        return "Column information not available"
    
    def _format_ranked_insights(self, ranked: List[Dict]) -> str:
        """Format ranked insights for prompt."""
        if not ranked:
            return "No insights generated"
        
        text = ""
        for i, insight in enumerate(ranked[:10], 1):
            text += f"\n{i}. [{insight['type'].upper()}] (Importance: {insight['importance']:.3f})\n"
            text += f"   {insight['description']}\n"
        
        return text
    
    def _format_visualizations_list(self, visualizations: List[Path]) -> str:
        """Format visualizations list."""
        if not visualizations:
            return "No visualizations generated"
        
        text = ""
        for viz in visualizations:
            text += f"- {viz.stem}: {viz.suffix}\n"
        
        return text
    
    def _format_correlations(self, correlations: Dict) -> str:
        """Format correlations for prompt."""
        if not correlations or 'significant_pairs' not in correlations:
            return "No significant correlations found"
        
        pairs = correlations['significant_pairs'][:5]
        text = ""
        for pair in pairs:
            text += f"- {pair['variable1']} ↔ {pair['variable2']}: {pair['correlation']:.3f}\n"
        
        return text
    
    def _format_trends(self, trends: Dict) -> str:
        """Format trends for prompt."""
        if not trends or 'detected_trends' not in trends:
            return "No significant trends detected"
        
        trend_list = trends['detected_trends'][:5]
        text = ""
        for trend in trend_list:
            text += f"- {trend['variable']}: {trend['direction']} (R²={trend['r_squared']:.3f})\n"
        
        return text
