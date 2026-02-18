"""
Documentation Page - User Guide and API Reference
"""

import streamlit as st


st.set_page_config(
    page_title="Documentation - Data Storytelling AI",
    page_icon="📚",
    layout="wide"
)

st.title("📚 Documentation")
st.markdown("Complete guide to using the Data Storytelling AI system")
st.markdown("---")

# Tabs for different documentation sections
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🚀 Quick Start",
    "⚙️ Features",
    "💻 API Reference",
    "❓ FAQ",
    "🔧 Troubleshooting"
])

# Quick Start
with tab1:
    st.header("Quick Start Guide")
    
    st.markdown("""
    ### Getting Started in 3 Steps
    
    #### 1. Upload Your Data
    
    The system supports multiple file formats:
    - **CSV** (.csv) - Comma-separated values
    - **Excel** (.xlsx, .xls) - Microsoft Excel files
    - **JSON** (.json) - JavaScript Object Notation
    - **Parquet** (.parquet) - Apache Parquet format
    
    Simply drag and drop your file or click to browse.
    
    #### 2. Preview and Configure
    
    After uploading, you'll see:
    - Dataset preview (first 10 rows)
    - Summary statistics
    - Column types and missing values
    
    Configure analysis options in the sidebar:
    - Enable/disable visualizations
    - Enable/disable AI narratives
    - Choose missing value strategy
    - Set output directory
    
    #### 3. Generate Report
    
    Click the **"Generate Analysis Report"** button to start the analysis.
    
    The system will automatically:
    - Clean and validate your data
    - Extract statistical insights
    - Generate professional visualizations
    - Create an AI-powered narrative report
    
    ---
    
    ### Understanding the Results
    
    #### Report Sections
    
    Your generated report includes:
    
    1. **Introduction** - Overview and context
    2. **Data Overview** - Structure and quality metrics
    3. **Key Insights** - Important findings and patterns
    4. **Visualizations** - Charts and graphs
    5. **Conclusion** - Summary and limitations
    6. **Recommendations** - Actionable next steps
    
    #### Visualizations
    
    The system automatically generates:
    - **Correlation Heatmaps** - Variable relationships
    - **Distribution Plots** - Data spread and patterns
    - **Box Plots** - Outlier detection
    - **Bar Charts** - Categorical analysis
    - **Time Series Plots** - Trends over time (if applicable)
    
    ---
    
    ### Tips for Best Results
    
    ✅ **Data Quality**
    - Ensure column names are descriptive
    - Remove or document special characters
    - Include date columns in standard format
    
    ✅ **Dataset Size**
    - Sweet spot: 100-10,000 rows
    - Too small: Limited insights
    - Too large: Slower processing
    
    ✅ **Missing Values**
    - Review missing value percentage
    - Choose appropriate strategy:
      - `auto`: Intelligent selection
      - `mean`: Numeric columns
      - `median`: Robust to outliers
      - `mode`: Categorical columns
      - `drop`: Remove incomplete rows
    
    ✅ **API Key (Optional)**
    - Add OpenAI API key for AI narratives
    - Works fine without key (template reports)
    - Set in `.env` file or settings
    """)

# Features
with tab2:
    st.header("System Features")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🔍 Data Analysis")
        st.markdown("""
        - **Automatic type detection**
        - **Missing value handling**
        - **Duplicate removal**
        - **Quality scoring**
        - **Statistical validation**
        - **Outlier detection**
        - **Correlation analysis**
        - **Trend identification**
        """)
        
        st.subheader("📊 Visualizations")
        st.markdown("""
        - **5+ chart types**
        - **Static (PNG) format**
        - **Interactive (HTML) format**
        - **Professional styling**
        - **Automatic selection**
        - **Color-coded insights**
        """)
    
    with col2:
        st.subheader("🤖 AI-Powered Reports")
        st.markdown("""
        - **Natural language generation**
        - **GPT-3.5/GPT-4 integration**
        - **Context-aware narratives**
        - **Actionable recommendations**
        - **Professional formatting**
        - **Markdown + PDF export**
        """)
        
        st.subheader("⚡ Performance")
        st.markdown("""
        - **Fast processing** (2-20s typical)
        - **Quick mode** for speed
        - **Batch processing support**
        - **Progress tracking**
        - **Error recovery**
        - **Statistics monitoring**
        """)
    
    st.markdown("---")
    
    st.subheader("📈 Statistical Analysis")
    
    st.markdown("""
    The system performs 20+ statistical tests:
    
    | Category | Tests |
    |----------|-------|
    | **Descriptive** | Mean, median, mode, std, variance, quartiles |
    | **Correlation** | Pearson, Spearman, Kendall coefficients |
    | **Distribution** | Normality tests, skewness, kurtosis |
    | **Outliers** | IQR method, Z-score, Isolation Forest |
    | **Trends** | Linear regression, time series analysis |
    | **Categorical** | Chi-square, frequency analysis |
    """)

# API Reference
with tab3:
    st.header("API Reference")
    
    st.markdown("""
    ### Using the System Programmatically
    
    #### AnalysisPipeline (Recommended)
    
    Simplest interface for automated analysis:
    
    ```python
    from pipeline import AnalysisPipeline
    
    # Create pipeline
    pipeline = AnalysisPipeline(
        output_dir='reports',
        enable_visualizations=True,
        enable_narratives=True,
        missing_value_strategy='auto'
    )
    
    # Execute
    report = pipeline.execute('data.csv')
    print(f"Report: {report}")
    ```
    
    #### Parameters
    
    - `output_dir` (str): Output directory path
    - `enable_visualizations` (bool): Generate charts (default: True)
    - `enable_narratives` (bool): Generate AI reports (default: True)
    - `openai_api_key` (str): API key override (default: from .env)
    - `missing_value_strategy` (str): 'auto', 'mean', 'median', 'mode', 'drop'
    
    #### Methods
    
    **`execute(file_path: str) -> Path`**
    
    Execute analysis on a single file.
    
    - **Args**: `file_path` - Path to dataset
    - **Returns**: Path to generated report
    - **Raises**: ValueError, FileNotFoundError, AgentException
    
    **`execute_batch(files: List[str]) -> Dict`**
    
    Process multiple files.
    
    - **Args**: `files` - List of file paths
    - **Returns**: Results dictionary with statistics
    
    **`get_statistics() -> Dict`**
    
    Get execution statistics.
    
    - **Returns**: Dict with execution metrics
    
    ---
    
    ### Using Individual Agents
    
    For advanced control:
    
    ```python
    from agents import (
        DataUnderstandingAgent,
        InsightAgent,
        VisualizationAgent,
        NarrativeAgent
    )
    
    # 1. Data cleaning
    data_agent = DataUnderstandingAgent()
    df, metadata, stats = data_agent.execute('data.csv')
    
    # 2. Extract insights
    insight_agent = InsightAgent()
    insights = insight_agent.execute({
        'dataframe': df,
        'metadata': metadata
    })
    
    # 3. Generate charts
    viz_agent = VisualizationAgent(output_dir='charts')
    visualizations = viz_agent.execute({
        'dataframe': df,
        'insights': insights
    })
    
    # 4. Create report
    narrative_agent = NarrativeAgent(output_dir='reports')
    reports = narrative_agent.execute({
        'dataframe': df,
        'insights': insights,
        'metadata': metadata,
        'visualizations': visualizations['files'],
        'statistics': stats
    })
    ```
    
    ---
    
    ### Configuration Options
    
    #### Missing Value Strategies
    
    | Strategy | Description | Best For |
    |----------|-------------|----------|
    | `auto` | Intelligent selection | General use |
    | `mean` | Fill with column mean | Numeric, normal distribution |
    | `median` | Fill with median | Numeric, with outliers |
    | `mode` | Fill with most common | Categorical |
    | `drop` | Remove rows | Small % missing |
    
    #### Output Formats
    
    - **Markdown** (.md) - Always generated
    - **PDF** (.pdf) - If reportlab available
    - **PNG** (.png) - Static charts
    - **HTML** (.html) - Interactive charts
    """)

# FAQ
with tab4:
    st.header("Frequently Asked Questions")
    
    with st.expander("❓ What file formats are supported?"):
        st.markdown("""
        The system supports:
        - **CSV** (.csv)
        - **Excel** (.xlsx, .xls)
        - **JSON** (.json)
        - **Parquet** (.parquet)
        
        Maximum file size: Limited by available RAM (recommended < 100MB)
        """)
    
    with st.expander("❓ Do I need an OpenAI API key?"):
        st.markdown("""
        **No, it's optional.**
        
        - **With API key**: AI-generated narrative reports
        - **Without API key**: Template-based reports with all insights
        
        The analysis and visualizations work the same either way.
        
        To add a key:
        1. Create `.env` file in project root
        2. Add: `OPENAI_API_KEY=sk-your-key-here`
        3. Or enter in sidebar settings
        """)
    
    with st.expander("❓ How long does analysis take?"):
        st.markdown("""
        Typical execution times (500-row dataset):
        
        | Configuration | Time |
        |--------------|------|
        | Quick mode | 2-5s |
        | With visualizations | 5-10s |
        | Full (with AI narrative) | 10-20s |
        
        Factors:
        - Dataset size (rows × columns)
        - Number of numeric columns
        - OpenAI API latency
        - System resources
        """)
    
    with st.expander("❓ What insights are extracted?"):
        st.markdown("""
        The system automatically identifies:
        
        **Statistical Insights:**
        - Descriptive statistics (mean, median, std)
        - Distribution characteristics
        - Correlation patterns
        - Outliers and anomalies
        
        **Patterns:**
        - Trends over time
        - Seasonal patterns
        - Categorical relationships
        - Feature importance
        
        **Quality Metrics:**
        - Missing value analysis
        - Duplicate detection
        - Data quality score
        - Validation results
        """)
    
    with st.expander("❓ Can I customize the analysis?"):
        st.markdown("""
        Yes! Several options:
        
        **Via UI:**
        - Enable/disable visualizations
        - Enable/disable narratives
        - Choose missing value strategy
        - Set output directory
        
        **Via Code:**
        - Use individual agents for custom workflows
        - Override configuration parameters
        - Add custom preprocessing
        - Extend agent classes
        
        See API Reference tab for details.
        """)
    
    with st.expander("❓ How are visualizations selected?"):
        st.markdown("""
        The system automatically chooses charts based on data:
        
        - **Numeric columns**: Histograms, box plots
        - **Categorical columns**: Bar charts
        - **Correlations**: Heatmaps
        - **Time series**: Line plots
        - **Mixed data**: Combination charts
        
        Charts are ranked by relevance and top 5-10 are generated.
        """)
    
    with st.expander("❓ Is my data secure?"):
        st.markdown("""
        **Data Privacy:**
        - All processing is local (on your machine)
        - No data sent to external servers (except OpenAI for narratives)
        - Files saved in specified output directory
        - No data retention by the system
        
        **OpenAI Usage:**
        - Only metadata and insights sent (not raw data)
        - Only when narrative generation enabled
        - Follows OpenAI's privacy policy
        """)

# Troubleshooting
with tab5:
    st.header("🔧 Troubleshooting")
    
    st.subheader("Common Issues")
    
    with st.expander("❌ 'No module named openai'"):
        st.markdown("""
        **Solution:**
        ```bash
        pip install openai>=1.0.0
        ```
        
        Or:
        ```bash
        pip install -r requirements.txt
        ```
        """)
    
    with st.expander("❌ 'Invalid API key'"):
        st.markdown("""
        **Possible causes:**
        1. API key not set in `.env` file
        2. Incorrect key format
        3. Key has expired
        
        **Solution:**
        1. Check `.env` file exists in project root
        2. Verify key format: `OPENAI_API_KEY=sk-...`
        3. Test key at platform.openai.com
        4. Reload page/restart app
        """)
    
    with st.expander("❌ 'File upload failed'"):
        st.markdown("""
        **Possible causes:**
        - File too large
        - Corrupted file
        - Unsupported format
        - Permission issues
        
        **Solution:**
        1. Check file size (< 100MB recommended)
        2. Try re-exporting from source
        3. Verify file extension
        4. Check file permissions
        """)
    
    with st.expander("❌ 'Analysis failed'"):
        st.markdown("""
        **Debugging steps:**
        
        1. **Check error message** - Click to expand traceback
        2. **Try quick mode** - Disable viz/narratives
        3. **Check data quality**:
           - Remove special characters from column names
           - Ensure consistent data types
           - Check for corrupted rows
        4. **Reduce dataset** - Try with smaller sample
        5. **Check logs** - Look in `logs/` directory
        
        If issue persists, try individual agents in code.
        """)
    
    with st.expander("❌ 'PDF generation failed'"):
        st.markdown("""
        **Solution:**
        ```bash
        pip install reportlab>=4.0.0
        ```
        
        Note: Markdown report is always generated even if PDF fails.
        """)
    
    with st.expander("❌ 'Visualization not displaying'"):
        st.markdown("""
        **Possible causes:**
        - Matplotlib/Plotly not installed
        - File path issues
        - Browser compatibility
        
        **Solution:**
        1. Install dependencies:
        ```bash
        pip install matplotlib plotly seaborn
        ```
        2. Clear browser cache
        3. Try different browser
        4. Check charts directory exists
        """)
    
    with st.expander("⚠️ 'Slow processing'"):
        st.markdown("""
        **Optimization tips:**
        
        1. **Use quick mode** - Disable viz/narratives
        2. **Reduce data**:
           - Sample large datasets
           - Remove unnecessary columns
           - Filter to relevant rows
        3. **Disable narratives** - If no API key
        4. **Check system resources** - Close other apps
        5. **Use batch processing** - For multiple files
        """)
    
    st.markdown("---")
    
    st.subheader("Getting Help")
    
    st.markdown("""
    If you're still experiencing issues:
    
    1. **Check Documentation** - Review all tabs above
    2. **View Examples** - Run `python example_pipeline.py`
    3. **Run Tests** - `python -m pytest tests/ -v`
    4. **Check Logs** - Look in `logs/` directory
    5. **Try Demo Mode** - Use pre-loaded sample data
    
    For code-level integration, see:
    - `docs/PIPELINE.md` - Pipeline documentation
    - `docs/ORCHESTRATOR_AGENT.md` - Advanced usage
    - `README.md` - System overview
    """)


# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666;">
    <p>📚 Complete documentation for Data Storytelling AI</p>
    <p>For more details, see the docs/ folder in the project</p>
</div>
""", unsafe_allow_html=True)
