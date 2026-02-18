"""
Demo Mode - Pre-loaded Sample Data

Explore the system with sample datasets without uploading files.
"""

import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import time

from pipeline import create_pipeline


# Page config
st.set_page_config(
    page_title="Demo Mode - Data Storytelling AI",
    page_icon="📊",
    layout="wide"
)

# Header
st.title("📊 Demo Mode")
st.markdown("Explore the system with pre-loaded sample datasets")
st.markdown("---")

# Sample dataset selection
st.header("1️⃣ Select Sample Dataset")

dataset_options = {
    "Sales Data (200 rows)": "sample_sales",
    "Customer Analytics (100 rows)": "sample_customers",
    "E-commerce Transactions (300 rows)": "sample_ecommerce",
    "HR Analytics (150 rows)": "sample_hr"
}

selected_dataset = st.selectbox(
    "Choose a sample dataset",
    options=list(dataset_options.keys())
)


def create_sample_sales():
    """Create sample sales dataset."""
    np.random.seed(42)
    n = 200
    
    dates = pd.date_range('2024-01-01', periods=n, freq='D')
    
    df = pd.DataFrame({
        'date': dates,
        'revenue': np.random.normal(5000, 1000, n) + np.linspace(0, 500, n),
        'costs': np.random.normal(3000, 500, n),
        'customers': np.random.poisson(50, n),
        'region': np.random.choice(['North', 'South', 'East', 'West'], n),
        'product': np.random.choice(['Product A', 'Product B', 'Product C'], n),
        'satisfaction': np.random.uniform(3.5, 5.0, n)
    })
    
    df['profit'] = df['revenue'] - df['costs']
    df['profit_margin'] = (df['profit'] / df['revenue'] * 100).round(2)
    
    return df


def create_sample_customers():
    """Create sample customer dataset."""
    np.random.seed(43)
    n = 100
    
    df = pd.DataFrame({
        'customer_id': range(1, n + 1),
        'age': np.random.randint(18, 80, n),
        'income': np.random.normal(50000, 15000, n),
        'satisfaction': np.random.uniform(1, 5, n),
        'purchases': np.random.poisson(10, n),
        'tenure_months': np.random.randint(1, 60, n),
        'segment': np.random.choice(['Premium', 'Standard', 'Basic'], n, p=[0.2, 0.5, 0.3])
    })
    
    df['lifetime_value'] = df['purchases'] * df['income'] / 1000
    
    return df


def create_sample_ecommerce():
    """Create sample e-commerce dataset."""
    np.random.seed(44)
    n = 300
    
    df = pd.DataFrame({
        'order_id': range(1, n + 1),
        'order_date': pd.date_range('2024-01-01', periods=n, freq='H'),
        'order_value': np.random.gamma(2, 50, n),
        'items_count': np.random.randint(1, 10, n),
        'shipping_cost': np.random.uniform(5, 25, n),
        'category': np.random.choice(['Electronics', 'Clothing', 'Home', 'Books'], n),
        'payment_method': np.random.choice(['Credit Card', 'PayPal', 'Debit Card'], n),
        'customer_type': np.random.choice(['New', 'Returning'], n, p=[0.3, 0.7])
    })
    
    df['total_cost'] = df['order_value'] + df['shipping_cost']
    df['discount_applied'] = np.random.choice([True, False], n, p=[0.4, 0.6])
    
    return df


def create_sample_hr():
    """Create sample HR dataset."""
    np.random.seed(45)
    n = 150
    
    df = pd.DataFrame({
        'employee_id': range(1, n + 1),
        'department': np.random.choice(['Sales', 'Engineering', 'HR', 'Marketing'], n),
        'salary': np.random.normal(65000, 20000, n),
        'experience_years': np.random.randint(0, 20, n),
        'performance_score': np.random.uniform(2.5, 5.0, n),
        'training_hours': np.random.randint(0, 100, n),
        'projects_completed': np.random.poisson(5, n),
        'employee_satisfaction': np.random.uniform(2.0, 5.0, n)
    })
    
    df['salary'] = df['salary'].clip(lower=30000)
    
    return df


# Generate selected dataset
dataset_name = dataset_options[selected_dataset]

if dataset_name == "sample_sales":
    df = create_sample_sales()
    description = """
    **Sales Performance Data**
    
    This dataset contains daily sales metrics including:
    - Revenue and costs
    - Customer counts
    - Regional performance
    - Product categories
    - Profit margins
    """
elif dataset_name == "sample_customers":
    df = create_sample_customers()
    description = """
    **Customer Analytics Data**
    
    Customer segmentation data including:
    - Demographics (age, income)
    - Purchase behavior
    - Satisfaction scores
    - Customer segments
    - Lifetime value
    """
elif dataset_name == "sample_ecommerce":
    df = create_sample_ecommerce()
    description = """
    **E-commerce Transactions**
    
    Online shopping data with:
    - Order values and items
    - Shipping information
    - Product categories
    - Payment methods
    - Customer types
    """
else:  # sample_hr
    df = create_sample_hr()
    description = """
    **HR Analytics Data**
    
    Employee performance metrics:
    - Salary and compensation
    - Experience and tenure
    - Performance scores
    - Training hours
    - Project completion
    """


# Display dataset info
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown(description)

with col2:
    st.metric("Rows", len(df))
    st.metric("Columns", len(df.columns))


# Preview data
st.header("2️⃣ Dataset Preview")

tab1, tab2 = st.tabs(["Data", "Statistics"])

with tab1:
    st.dataframe(df.head(20), use_container_width=True)

with tab2:
    st.dataframe(df.describe(), use_container_width=True)


# Analysis options
st.header("3️⃣ Run Demo Analysis")

col1, col2 = st.columns([1, 1])

with col1:
    quick_mode = st.checkbox("Quick Mode (Fast)", value=False,
                            help="Skip visualizations and narratives for speed")

with col2:
    include_viz = st.checkbox("Include Visualizations", value=True,
                             disabled=quick_mode)


# Run analysis button
if st.button("🚀 Generate Analysis", type="primary", use_container_width=True):
    
    # Save dataset temporarily
    temp_dir = Path('temp_uploads')
    temp_dir.mkdir(exist_ok=True)
    
    temp_file = temp_dir / f'{dataset_name}.csv'
    df.to_csv(temp_file, index=False)
    
    # Progress tracking
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        status_text.text("🔧 Initializing pipeline...")
        progress_bar.progress(10)
        
        # Create pipeline
        pipeline = create_pipeline(
            output_dir='demo_output',
            quick_mode=quick_mode
        )
        
        status_text.text("📊 Analyzing data...")
        progress_bar.progress(30)
        time.sleep(0.5)
        
        status_text.text("🔍 Extracting insights...")
        progress_bar.progress(60)
        time.sleep(0.5)
        
        if include_viz and not quick_mode:
            status_text.text("📈 Generating visualizations...")
            progress_bar.progress(80)
            time.sleep(0.5)
        
        # Execute
        start_time = time.time()
        report_path = pipeline.execute(str(temp_file))
        execution_time = time.time() - start_time
        
        progress_bar.progress(100)
        status_text.text("✅ Analysis complete!")
        
        # Success message
        st.success(f"✅ Analysis completed in {execution_time:.2f}s")
        
        # Display results
        st.header("4️⃣ Results")
        
        # Show report
        st.subheader("📄 Generated Report")
        
        try:
            report_content = report_path.read_text(encoding='utf-8')
            st.markdown(report_content)
        except Exception as e:
            st.error(f"Error loading report: {e}")
        
        # Show visualizations if available
        if include_viz and not quick_mode:
            st.subheader("📊 Visualizations")
            
            charts_dir = Path('demo_output') / 'charts'
            if charts_dir.exists():
                viz_files = list(charts_dir.glob('*.png'))
                
                if viz_files:
                    cols = st.columns(2)
                    for i, viz_file in enumerate(viz_files[:6]):  # Show max 6
                        with cols[i % 2]:
                            st.image(str(viz_file), use_container_width=True)
        
        # Download buttons
        st.subheader("📥 Downloads")
        
        with open(report_path, 'rb') as f:
            st.download_button(
                label="Download Report (Markdown)",
                data=f,
                file_name=report_path.name,
                mime="text/markdown"
            )
        
        # Statistics
        stats = pipeline.get_statistics()
        
        st.markdown("---")
        st.subheader("📈 Pipeline Statistics")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Executions", stats['total_executions'])
        with col2:
            st.metric("Success Rate", f"{stats['success_rate']:.0%}")
        with col3:
            st.metric("Avg Time", f"{stats['average_time']:.1f}s")
        
    except Exception as e:
        progress_bar.progress(0)
        status_text.text("")
        st.error(f"❌ Analysis failed: {e}")
        
        with st.expander("Show error details"):
            import traceback
            st.code(traceback.format_exc())


# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666;">
    <p><strong>Demo Mode</strong> - Explore with sample data</p>
    <p>Upload your own data in the main app for custom analysis</p>
</div>
""", unsafe_allow_html=True)
