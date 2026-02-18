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

# OpenAI API
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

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

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "gpt-3.5-turbo",
        max_retries: int = 3,
        retry_delay: int = 2,
        output_dir: Optional[Path] = None
    ):
        """
        Initialize the NarrativeAgent.
        
        Args:
            api_key: OpenAI API key (loads from .env if not provided)
            model: OpenAI model to use (default: gpt-3.5-turbo)
            max_retries: Maximum number of retry attempts
            retry_delay: Delay between retries in seconds
            output_dir: Directory to save reports (default: reports/)
        """
        super().__init__(name="NarrativeAgent")
        
        # Load environment variables
        load_dotenv()
        
        # Get API key
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            self.logger.warning("No OpenAI API key found. Set OPENAI_API_KEY in .env file or pass as parameter.")
        
        self.model = model
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.output_dir = output_dir or Config.REPORTS_DIR
        
        # Initialize OpenAI client
        if OPENAI_AVAILABLE and self.api_key:
            self.client = OpenAI(api_key=self.api_key)
            self.logger.info(f"OpenAI client initialized with model: {model}")
        else:
            self.client = None
            if not OPENAI_AVAILABLE:
                self.logger.warning("OpenAI library not available. Install with: pip install openai")
        
        # Ensure output directory exists
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.logger.info(f"Configuration: model={model}, max_retries={max_retries}, "
                        f"output_dir={self.output_dir}")
    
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
                visualizations=visualizations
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
        if self.client:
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
        
        if self.client:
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
        
        if self.client:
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
        
        if self.client:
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
        
        if self.client:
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
        
        if self.client:
            return self._call_openai(prompt)
        else:
            return self._fallback_recommendations(insights)
    
    def _call_openai(self, prompt: str) -> str:
        """
        Call OpenAI API with retry logic.
        
        Args:
            prompt: The prompt to send
        
        Returns:
            Generated text response
        """
        for attempt in range(self.max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "You are a professional data analyst and storyteller."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                    max_tokens=1000
                )
                
                return response.choices[0].message.content.strip()
                
            except Exception as e:
                self.logger.warning(f"OpenAI API call failed (attempt {attempt + 1}/{self.max_retries}): {str(e)}")
                
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                else:
                    self.logger.error("All retry attempts failed, using fallback")
                    return "[AI generation failed - using fallback content]"
        
        return "[Content generation unavailable]"
    
    def _compile_report(
        self,
        introduction: str,
        data_overview: str,
        key_insights: str,
        visualization_analysis: str,
        conclusion: str,
        recommendations: str,
        metadata: Dict[str, Any],
        visualizations: List[Path]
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
