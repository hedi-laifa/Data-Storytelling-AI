# Streamlit Web Interface - User Guide

## 🌐 Overview

The Streamlit web interface provides a user-friendly, browser-based UI for the autonomous data storytelling system. No coding required!

## 🚀 Quick Start

### 1. Install Streamlit

```bash
pip install streamlit>=1.28.0
```

Or install all dependencies:

```bash
pip install -r requirements.txt
```

### 2. Launch the App

```bash
streamlit run app.py
```

The app will open automatically in your default browser at `http://localhost:8501`

## ✨ Features

### Main App (`app.py`)

**Upload & Analyze Your Data**

1. **File Upload** - Drag & drop CSV/Excel/JSON/Parquet files
2. **Dataset Preview** - View data, statistics, and column types
3. **Configuration** - Customize analysis options in sidebar
4. **Run Analysis** - Click button to generate report
5. **View Results** - Interactive report with visualizations
6. **Download** - Get Markdown/PDF reports and charts

**Settings (Sidebar)**
- ✅ Enable/disable visualizations
- ✅ Enable/disable AI narratives
- ✅ Choose missing value strategy
- ✅ Set output directory
- ✅ View pipeline statistics

### Demo Mode (`pages/1_📊_Demo_Mode.py`)

**Explore with Sample Data**

- Pre-loaded sample datasets
- No file upload needed
- Quick testing and exploration
- Sample datasets:
  - Sales Data (200 rows)
  - Customer Analytics (100 rows)
  - E-commerce Transactions (300 rows)
  - HR Analytics (150 rows)

### Documentation (`pages/2_📚_Documentation.py`)

**Complete User Guide**

- Quick start tutorial
- Feature explanations
- API reference
- FAQ
- Troubleshooting

## 📊 Usage Workflow

### Step-by-Step

**1. Upload Your Data**
```
Home → Upload section → Drag file or click to browse
```

**2. Preview Dataset**
```
Automatically displays:
- Row/column counts
- Data types
- Missing values
- Summary statistics
```

**3. Configure Analysis**
```
Sidebar → Settings:
- Check "Generate Visualizations" ✅
- Check "Generate AI Report" ✅
- Select missing value strategy
- Set output directory
```

**4. Run Analysis**
```
Click "🚀 Generate Analysis Report"
Watch progress bar
Wait for completion (2-20 seconds)
```

**5. View Results**
```
Results section appears with tabs:
- 📄 Report - Full narrative
- 📊 Visualizations - Interactive charts
- 📥 Downloads - PDF/Markdown files
```

## ⚙️ Configuration Options

### Analysis Settings

| Setting | Options | Description |
|---------|---------|-------------|
| **Generate Visualizations** | ✅/❌ | Create charts and graphs |
| **Generate AI Report** | ✅/❌ | Use OpenAI for narratives |
| **Missing Value Strategy** | auto, mean, median, mode, drop | How to handle missing data |
| **Output Directory** | Any path | Where to save reports |

### Quick Mode

For fast analysis:
1. Uncheck "Generate Visualizations"
2. Uncheck "Generate AI Report"
3. Click "Quick Mode" checkbox
4. Results in 2-5 seconds

### Full Mode

For comprehensive reports:
1. Check all options
2. Ensure OpenAI API key is set (optional)
3. Allow 10-20 seconds for completion

## 🎨 UI Components

### Main Page

**Header**
- Title and description
- Professional branding

**Upload Section**
- Drag & drop file uploader
- Supported formats indicator
- Success/error messages

**Preview Section**
- Metrics cards (rows, columns, missing %)
- Data preview table
- Summary statistics
- Column information

**Analysis Section**
- Run analysis button
- Quick mode toggle
- Progress indicator
- Status messages

**Results Section**
- Execution summary metrics
- Tabbed interface:
  - Report view (Markdown rendered)
  - Visualizations grid
  - Download buttons

### Sidebar

**Settings Panel**
- Analysis option toggles
- Strategy selection
- Output directory input

**About Section**
- System capabilities
- Supported formats
- Quick links

**Statistics Panel**
- Total runs
- Success rate
- Average execution time

## 📁 Output Structure

When you run analysis, files are saved to the output directory:

```
streamlit_output/
├── charts/
│   ├── correlation_heatmap.png
│   ├── distribution_plot.png
│   ├── boxplot_outliers.png
│   └── ...
├── reports/
│   ├── analysis_report_20260218_143022.md
│   └── analysis_report_20260218_143022.pdf
└── temp_uploads/
    └── your_uploaded_file.csv
```

## 🎯 Use Cases

### Business Analyst
1. Upload sales data
2. Enable all features
3. Generate comprehensive report
4. Download PDF for presentation

### Data Scientist
1. Upload dataset for quick EDA
2. Use quick mode for speed
3. Review insights and correlations
4. Download charts for documentation

### Researcher
1. Upload experiment results
2. Enable visualizations
3. Get statistical analysis
4. Export findings

### Manager
1. Use demo mode with sample data
2. Explore system capabilities
3. Review sample reports
4. Decide on deployment

## 💡 Tips & Tricks

### Best Practices

✅ **File Preparation**
- Clean column names (no special chars)
- Consistent date formats
- Remove empty rows/columns
- Document data dictionary

✅ **Performance**
- Start with quick mode for large files
- Sample data if > 10,000 rows
- Close other browser tabs
- Use modern browser (Chrome/Edge/Firefox)

✅ **Results Quality**
- Include date columns for trends
- Have numeric columns for correlations
- Clear categorical variables
- Meaningful column names

### Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl + R` | Reload app |
| `Ctrl + Shift + R` | Hard reload |
| `Esc` | Close popups |

### URL Parameters

Run with custom settings:

```bash
# Custom port
streamlit run app.py --server.port 8502

# Custom host
streamlit run app.py --server.address 0.0.0.0

# Dark theme
streamlit run app.py -- --theme.base dark
```

## 🔧 Customization

### Theme

Create `.streamlit/config.toml`:

```toml
[theme]
primaryColor = "#1f77b4"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
font = "sans serif"
```

### Port Configuration

```bash
streamlit run app.py --server.port 8080
```

### Browser Auto-Open

```bash
streamlit run app.py --server.headless true
```

## 🐛 Troubleshooting

### Common Issues

**"Address already in use"**
```bash
# Use different port
streamlit run app.py --server.port 8502
```

**"Cannot connect to app"**
```bash
# Check firewall settings
# Try: http://127.0.0.1:8501
```

**"Upload failed"**
- Check file size (< 200MB)
- Verify file format
- Ensure file is not corrupted

**"Slow performance"**
- Use quick mode
- Reduce dataset size
- Close other apps
- Clear browser cache

**"API key error"**
- Create `.env` file with `OPENAI_API_KEY=sk-...`
- Or disable AI narratives
- Restart Streamlit app

### Debug Mode

Run with debug logging:

```bash
streamlit run app.py --logger.level debug
```

## 📱 Mobile Support

The UI is responsive and works on mobile devices:
- Touch-friendly buttons
- Adaptive layout
- Mobile-optimized tables
- Gesture support

Note: Large datasets may be slow on mobile.

## 🔒 Security

**Data Privacy:**
- All processing is local
- Files stored in specified output directory
- No data sent to external servers (except OpenAI for narratives)
- Temporary uploads cleaned automatically

**API Keys:**
- Never displayed in logs
- Stored in `.env` file (not in code)
- Not shared with other users
- Use environment variables

## 📊 Example Workflow

### Sales Analysis Example

1. **Prepare Data**
   - Export sales data from your system
   - Save as CSV with columns: date, revenue, region, product

2. **Upload to App**
   - Launch: `streamlit run app.py`
   - Drag CSV file to upload area
   - Preview appears automatically

3. **Configure**
   - Sidebar: Enable visualizations ✅
   - Sidebar: Enable AI report ✅
   - Missing values: "auto"

4. **Analyze**
   - Click "Generate Analysis Report"
   - Wait ~15 seconds
   - Progress bar shows stages

5. **Review Results**
   - Read AI-generated insights
   - View correlation heatmap
   - Check trend visualizations
   - Download PDF report

6. **Share**
   - Download PDF: For stakeholders
   - Download charts: For presentation
   - Save Markdown: For documentation

## 🎓 Learning Resources

**Try Demo Mode First**
```bash
streamlit run app.py
# Navigate to: Demo Mode page
# Select sample dataset
# Run analysis
```

**Watch Tutorial**
1. Open Documentation page
2. Read Quick Start guide
3. Follow step-by-step instructions
4. Try with your own data

**Example Datasets**
- Sales: Daily revenue, costs, customers
- Customers: Demographics, purchases, satisfaction
- E-commerce: Orders, products, payments
- HR: Employees, performance, salaries

## 🚀 Deployment

### Local Network

Share on your network:

```bash
streamlit run app.py --server.address 0.0.0.0 --server.port 8501
```

Access from other devices: `http://YOUR_IP:8501`

### Cloud Deployment

**Streamlit Cloud:**
1. Push code to GitHub
2. Go to share.streamlit.io
3. Connect repository
4. Deploy!

**Docker:**
```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port", "8501"]
```

## 📚 Additional Resources

- **Main Docs**: `docs/PIPELINE.md` - Pipeline API
- **Agent Docs**: `docs/*.md` - Individual agents
- **Examples**: `example_pipeline.py` - Code examples
- **Tests**: `tests/test_system.py` - Test suite

## ✅ Checklist: First Run

- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] (Optional) Add OpenAI API key to `.env`
- [ ] Launch app: `streamlit run app.py`
- [ ] Try demo mode with sample data
- [ ] Upload your own data
- [ ] Configure analysis settings
- [ ] Generate report
- [ ] Download results
- [ ] Share insights!

---

**Enjoy using Data Storytelling AI!** 🎉

For issues or questions, see the Documentation page in the app.
