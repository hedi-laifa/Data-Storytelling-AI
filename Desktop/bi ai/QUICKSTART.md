# Quick Start Guide
## Autonomous Data Storytelling System

### Installation (5 minutes)

1. **Install Python 3.8+** if not already installed

2. **Open terminal/command prompt** and navigate to project:
```bash
cd "c:\Users\Hedi\Desktop\bi ai"
```

3. **Create virtual environment** (recommended):
```bash
python -m venv venv
venv\Scripts\activate
```

4. **Install dependencies**:
```bash
pip install -r requirements.txt
```

### First Run (2 minutes)

**Test with sample data:**
```bash
python main.py data/sample_sales.csv
```

Expected output:
- ✓ Analysis complete: 10+ insights
- ✓ 6-8 charts generated  
- ✓ Report saved in `reports/`

### Using Your Own Data

```bash
python main.py
```

Then enter path when prompted, or:

```bash
python main.py path/to/your/data.csv
```

### Outputs

Check these folders:
- `reports/` - Markdown reports
- `reports/charts/` - PNG visualizations
- `logs/` - Execution logs

### Common Issues

**Import errors?**
```bash
pip install -r requirements.txt --upgrade
```

**File not found?**
- Use full path: `C:\Users\...\data.csv`
- Or relative: `data/myfile.csv`

**Need help?**
```bash
python main.py --help
```

### What It Does

1. 📊 **Analyzes** your data (correlations, distributions, outliers)
2. 📈 **Creates** professional charts (heatmaps, scatter, box plots)
3. 📝 **Writes** comprehensive report with insights
4. 💾 **Saves** everything in `reports/` folder

### Next Steps

- Review generated report
- Check visualizations
- Customize `config.py` for your needs
- Add more datasets to `data/` folder

---

**Need more details?** See [README.md](README.md)
