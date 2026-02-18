"""
Streamlit Web Interface for Autonomous Data Storytelling System

A professional web UI for uploading data and generating AI-powered analysis reports.

Usage:
    streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import time
import traceback
from datetime import datetime
import base64

from pipeline import AnalysisPipeline, create_pipeline
from agents import AgentException


# Page configuration
st.set_page_config(
    page_title="Data Storytelling AI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
    }
    .error-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
    }
    .info-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        color: #0c5460;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .stProgress > div > div > div > div {
        background-color: #1f77b4;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables."""
    if 'uploaded_file' not in st.session_state:
        st.session_state.uploaded_file = None
    if 'df' not in st.session_state:
        st.session_state.df = None
    if 'report_path' not in st.session_state:
        st.session_state.report_path = None
    if 'analysis_complete' not in st.session_state:
        st.session_state.analysis_complete = False
    if 'visualizations' not in st.session_state:
        st.session_state.visualizations = []
    if 'execution_time' not in st.session_state:
        st.session_state.execution_time = 0
    if 'pipeline_stats' not in st.session_state:
        st.session_state.pipeline_stats = None


def get_file_download_link(file_path, link_text):
    """Generate download link for a file."""
    try:
        file_path = Path(file_path)
        if not file_path.exists():
            return None
        
        with open(file_path, 'rb') as f:
            data = f.read()
        
        b64 = base64.b64encode(data).decode()
        file_name = file_path.name
        
        return f'<a href="data:application/octet-stream;base64,{b64}" download="{file_name}">{link_text}</a>'
    except Exception as e:
        st.error(f"Download link error: {e}")
        return None


def display_header():
    """Display application header."""
    st.markdown('<div class="main-header">📊 Data Storytelling AI</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Transform your data into insights with AI-powered analysis</div>', unsafe_allow_html=True)
    st.markdown("---")


def display_sidebar():
    """Display sidebar with settings and information."""
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Analysis options
        st.subheader("Analysis Options")
        
        enable_viz = st.checkbox("Generate Visualizations", value=True, 
                                 help="Create charts and graphs")
        enable_narrative = st.checkbox("Generate AI Report", value=True,
                                      help="Create narrative report (requires OpenAI API key)")
        
        missing_strategy = st.selectbox(
            "Missing Value Strategy",
            options=['auto', 'mean', 'median', 'mode', 'drop'],
            index=0,
            help="How to handle missing values in the dataset"
        )
        
        # Output directory
        st.subheader("Output Settings")
        output_dir = st.text_input("Output Directory", value="streamlit_output",
                                   help="Where to save generated reports")
        
        st.markdown("---")
        
        # About section
        st.header("ℹ️ About")
        st.markdown("""
        **Autonomous Data Storytelling System**
        
        This application automatically:
        - 🔍 Analyzes your data
        - 📊 Generates visualizations
        - 🤖 Creates AI-powered insights
        - 📄 Produces professional reports
        
        **Supported Formats:**
        - CSV (.csv)
        - Excel (.xlsx, .xls)
        - JSON (.json)
        - Parquet (.parquet)
        """)
        
        st.markdown("---")
        
        # Pipeline statistics
        if st.session_state.pipeline_stats:
            st.header("📈 Pipeline Stats")
            stats = st.session_state.pipeline_stats
            st.metric("Total Runs", stats.get('total_executions', 0))
            st.metric("Success Rate", f"{stats.get('success_rate', 0):.1%}")
            st.metric("Avg Time", f"{stats.get('average_time', 0):.1f}s")
        
        return {
            'enable_visualizations': enable_viz,
            'enable_narratives': enable_narrative,
            'missing_value_strategy': missing_strategy,
            'output_dir': output_dir
        }


def upload_file_section():
    """File upload section."""
    st.header("1️⃣ Upload Your Data")
    
    uploaded_file = st.file_uploader(
        "Choose a file (CSV, Excel, JSON, Parquet)",
        type=['csv', 'xlsx', 'xls', 'json', 'parquet'],
        help="Upload your dataset to analyze"
    )
    
    if uploaded_file is not None:
        # Save uploaded file temporarily
        temp_dir = Path('temp_uploads')
        temp_dir.mkdir(exist_ok=True)
        
        file_path = temp_dir / uploaded_file.name
        with open(file_path, 'wb') as f:
            f.write(uploaded_file.getbuffer())
        
        st.session_state.uploaded_file = file_path
        
        # Load and display preview
        try:
            # Load based on file type
            if file_path.suffix == '.csv':
                df = pd.read_csv(file_path)
            elif file_path.suffix in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path)
            elif file_path.suffix == '.json':
                df = pd.read_json(file_path)
            elif file_path.suffix == '.parquet':
                df = pd.read_parquet(file_path)
            else:
                st.error(f"Unsupported file format: {file_path.suffix}")
                return None
            
            st.session_state.df = df
            
            # Success message
            st.markdown(f'<div class="success-box">✅ File uploaded successfully: {uploaded_file.name}</div>', 
                       unsafe_allow_html=True)
            
            return file_path
            
        except Exception as e:
            st.markdown(f'<div class="error-box">❌ Error loading file: {str(e)}</div>', 
                       unsafe_allow_html=True)
            return None
    
    return None


def preview_dataset_section():
    """Display dataset preview."""
    if st.session_state.df is not None:
        st.header("2️⃣ Dataset Preview")
        
        df = st.session_state.df
        
        # Dataset metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.metric("Rows", f"{len(df):,}")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.metric("Columns", len(df.columns))
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col3:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            st.metric("Numeric Columns", len(numeric_cols))
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col4:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            missing_pct = (df.isnull().sum().sum() / (len(df) * len(df.columns)) * 100)
            st.metric("Missing Values", f"{missing_pct:.1f}%")
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Data preview tabs
        tab1, tab2, tab3 = st.tabs(["📋 Data Preview", "📊 Statistics", "🔍 Data Types"])
        
        with tab1:
            # Display options
            col1, col2 = st.columns([1, 3])
            with col1:
                n_rows = st.slider("Rows to display", 5, min(100, len(df)), 10)
            
            st.dataframe(df.head(n_rows), use_container_width=True)
        
        with tab2:
            st.subheader("Summary Statistics")
            st.dataframe(df.describe(), use_container_width=True)
        
        with tab3:
            st.subheader("Column Information")
            info_df = pd.DataFrame({
                'Column': df.columns,
                'Type': df.dtypes.values,
                'Non-Null Count': df.count().values,
                'Null Count': df.isnull().sum().values,
                'Unique Values': [df[col].nunique() for col in df.columns]
            })
            st.dataframe(info_df, use_container_width=True)


def run_analysis_section(settings):
    """Run analysis section with progress tracking."""
    if st.session_state.uploaded_file is not None:
        st.header("3️⃣ Run Analysis")
        
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            run_button = st.button("🚀 Generate Analysis Report", type="primary", use_container_width=True)
        
        with col2:
            quick_mode = st.checkbox("Quick Mode", help="Fast analysis without viz/narrative")
        
        if run_button:
            st.session_state.analysis_complete = False
            st.session_state.visualizations = []
            
            # Progress tracking
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            try:
                # Create pipeline
                status_text.text("🔧 Initializing pipeline...")
                progress_bar.progress(10)
                
                if quick_mode:
                    pipeline = create_pipeline(
                        output_dir=settings['output_dir'],
                        quick_mode=True
                    )
                else:
                    pipeline = AnalysisPipeline(
                        output_dir=settings['output_dir'],
                        enable_visualizations=settings['enable_visualizations'],
                        enable_narratives=settings['enable_narratives'],
                        missing_value_strategy=settings['missing_value_strategy']
                    )
                
                # Execute analysis
                start_time = time.time()
                
                status_text.text("📊 Loading and cleaning data...")
                progress_bar.progress(25)
                time.sleep(0.3)
                
                status_text.text("🔍 Extracting insights...")
                progress_bar.progress(50)
                time.sleep(0.3)
                
                if settings['enable_visualizations'] and not quick_mode:
                    status_text.text("📈 Generating visualizations...")
                    progress_bar.progress(70)
                    time.sleep(0.3)
                
                if settings['enable_narratives'] and not quick_mode:
                    status_text.text("✍️ Creating AI narrative...")
                    progress_bar.progress(85)
                    time.sleep(0.3)
                
                # Run pipeline
                report_path = pipeline.execute(str(st.session_state.uploaded_file))
                
                execution_time = time.time() - start_time
                
                progress_bar.progress(100)
                status_text.text("✅ Analysis complete!")
                
                # Store results
                st.session_state.report_path = report_path
                st.session_state.execution_time = execution_time
                st.session_state.analysis_complete = True
                st.session_state.pipeline_stats = pipeline.get_statistics()
                
                # Find visualization files
                output_path = Path(settings['output_dir'])
                charts_dir = output_path / 'charts'
                if charts_dir.exists():
                    viz_files = list(charts_dir.glob('*.png')) + list(charts_dir.glob('*.html'))
                    st.session_state.visualizations = sorted(viz_files)
                
                # Success message
                st.markdown(f"""
                <div class="success-box">
                    <h3>✅ Analysis Complete!</h3>
                    <p>📄 Report generated: <code>{report_path.name}</code></p>
                    <p>⏱️ Execution time: <strong>{execution_time:.2f}s</strong></p>
                    <p>📊 Visualizations: <strong>{len(st.session_state.visualizations)}</strong></p>
                </div>
                """, unsafe_allow_html=True)
                
                time.sleep(1)
                st.rerun()
                
            except Exception as e:
                progress_bar.progress(0)
                status_text.text("")
                
                error_msg = str(e)
                st.markdown(f"""
                <div class="error-box">
                    <h3>❌ Analysis Failed</h3>
                    <p><strong>Error:</strong> {error_msg}</p>
                    <details>
                        <summary>Show traceback</summary>
                        <pre>{traceback.format_exc()}</pre>
                    </details>
                </div>
                """, unsafe_allow_html=True)


def display_results_section(settings):
    """Display analysis results."""
    if st.session_state.analysis_complete and st.session_state.report_path:
        st.header("4️⃣ Results")
        
        # Execution summary
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("⏱️ Execution Time", f"{st.session_state.execution_time:.2f}s")
        
        with col2:
            st.metric("📊 Visualizations", len(st.session_state.visualizations))
        
        with col3:
            report_size = st.session_state.report_path.stat().st_size / 1024
            st.metric("📄 Report Size", f"{report_size:.1f} KB")
        
        st.markdown("---")
        
        # Tabs for different result views
        tabs = ["📄 Report", "📊 Visualizations", "📥 Downloads"]
        tab_objects = st.tabs(tabs)
        
        # Report tab
        with tab_objects[0]:
            st.subheader("Generated Report")
            
            try:
                report_content = st.session_state.report_path.read_text(encoding='utf-8')
                
                # Display markdown with custom styling
                st.markdown(report_content)
                
            except Exception as e:
                st.error(f"Error displaying report: {e}")
        
        # Visualizations tab
        with tab_objects[1]:
            st.subheader("Generated Charts")
            
            if st.session_state.visualizations:
                # Display visualizations in grid
                cols_per_row = 2
                viz_files = st.session_state.visualizations
                
                for i in range(0, len(viz_files), cols_per_row):
                    cols = st.columns(cols_per_row)
                    
                    for j, col in enumerate(cols):
                        if i + j < len(viz_files):
                            viz_file = viz_files[i + j]
                            
                            with col:
                                st.markdown(f"**{viz_file.stem}**")
                                
                                if viz_file.suffix == '.png':
                                    st.image(str(viz_file), use_container_width=True)
                                elif viz_file.suffix == '.html':
                                    # Read and display HTML
                                    html_content = viz_file.read_text(encoding='utf-8')
                                    st.components.v1.html(html_content, height=400)
            else:
                st.info("No visualizations generated. Enable visualizations in settings.")
        
        # Downloads tab
        with tab_objects[2]:
            st.subheader("Download Reports")
            
            # Markdown report
            if st.session_state.report_path.exists():
                with open(st.session_state.report_path, 'rb') as f:
                    st.download_button(
                        label="📥 Download Markdown Report",
                        data=f,
                        file_name=st.session_state.report_path.name,
                        mime="text/markdown",
                        use_container_width=True
                    )
            
            # PDF report (if exists)
            pdf_path = st.session_state.report_path.with_suffix('.pdf')
            if pdf_path.exists():
                with open(pdf_path, 'rb') as f:
                    st.download_button(
                        label="📥 Download PDF Report",
                        data=f,
                        file_name=pdf_path.name,
                        mime="application/pdf",
                        use_container_width=True
                    )
            
            # Download all visualizations as ZIP
            if st.session_state.visualizations:
                st.markdown("---")
                st.markdown("**Visualizations**")
                
                for viz_file in st.session_state.visualizations:
                    if viz_file.suffix == '.png':
                        with open(viz_file, 'rb') as f:
                            st.download_button(
                                label=f"📥 {viz_file.name}",
                                data=f,
                                file_name=viz_file.name,
                                mime="image/png",
                                use_container_width=True
                            )


def main():
    """Main application function."""
    # Initialize session state
    init_session_state()
    
    # Display header
    display_header()
    
    # Display sidebar and get settings
    settings = display_sidebar()
    
    # Main content area
    # Step 1: Upload file
    file_path = upload_file_section()
    
    # Step 2: Preview dataset
    if file_path:
        preview_dataset_section()
        
        # Step 3: Run analysis
        run_analysis_section(settings)
        
        # Step 4: Display results
        display_results_section(settings)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; font-size: 0.9rem;">
        <p>Powered by <strong>Autonomous Data Storytelling System</strong></p>
        <p>Built with Streamlit • OpenAI • Pandas • Matplotlib • Plotly</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
