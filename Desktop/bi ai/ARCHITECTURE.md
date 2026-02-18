# System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                          │
│                                                                 │
│  Command Line: python main.py [dataset_path] [options]        │
│                                                                 │
│  Options: --dataset, --output, --log-level, --help             │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                          MAIN.PY                                │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ • Parse CLI arguments                                    │  │
│  │ • Validate dataset path                                  │  │
│  │ • Setup logging and configuration                        │  │
│  │ • Initialize OrchestratorAgent                          │  │
│  │ • Handle exceptions and display results                  │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    ORCHESTRATOR AGENT                           │
│                   (Pipeline Coordinator)                        │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Manages multi-agent workflow:                           │  │
│  │  1. Initialize all sub-agents                            │  │
│  │  2. Execute pipeline stages sequentially                 │  │
│  │  3. Pass data between agents                            │  │
│  │  4. Handle errors and logging                            │  │
│  │  5. Save final outputs                                   │  │
│  └──────────────────────────────────────────────────────────┘  │
└─┬─────────────┬───────────────┬─────────────┬──────────────────┘
  │             │               │             │
  │ Stage 1     │ Stage 2       │ Stage 3     │ Stage 4
  │             │               │             │
  ▼             ▼               ▼             ▼
┌─────────┐ ┌──────────┐ ┌───────────┐ ┌─────────────┐
│  DATA   │ │VISUALIZE │ │NARRATIVE  │ │    SAVE     │
│ANALYZER │→│  AGENT   │→│  AGENT    │→│   OUTPUTS   │
└─────────┘ └──────────┘ └───────────┘ └─────────────┘
     │            │            │              │
     ▼            ▼            ▼              ▼


┌─────────────────────────────────────────────────────────────────┐
│                   DATA ANALYZER AGENT                           │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Input:  Dataset file path                                │  │
│  │                                                           │  │
│  │ Process:                                                  │  │
│  │  • Load dataset (CSV, Excel, JSON, Parquet)             │  │
│  │  • Extract metadata (shape, dtypes, missing values)     │  │
│  │  • Analyze distributions (mean, std, skewness)          │  │
│  │  • Detect correlations (Pearson, threshold > 0.5)       │  │
│  │  • Find outliers (IQR method)                           │  │
│  │  • Analyze categorical variables                         │  │
│  │  • Rank insights by significance                        │  │
│  │                                                           │  │
│  │ Output: (DataFrame, Metadata, List[Insights])           │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   VISUALIZATION AGENT                           │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Input:  (DataFrame, List[Insights])                      │  │
│  │                                                           │  │
│  │ Process:                                                  │  │
│  │  • Create chart specifications from insights            │  │
│  │  • Generate correlation heatmap                         │  │
│  │  • Create distribution plots (histogram + KDE)          │  │
│  │  • Generate scatter plots with trend lines              │  │
│  │  • Build box plots for outliers                         │  │
│  │  • Make bar charts for categorical data                 │  │
│  │  • Save as high-resolution PNG (300 DPI)                │  │
│  │                                                           │  │
│  │ Output: List[GeneratedCharts]                           │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                     NARRATIVE AGENT                             │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Input:  (Metadata, List[Insights], List[Charts])        │  │
│  │                                                           │  │
│  │ Process:                                                  │  │
│  │  • Generate report header with timestamp                │  │
│  │  • Write executive summary (top 3 insights)             │  │
│  │  • Create dataset overview table                        │  │
│  │  • Document key findings by type                        │  │
│  │  • Detail all statistical insights                      │  │
│  │  • List visualizations with descriptions                │  │
│  │  • Provide actionable recommendations                   │  │
│  │  • Add technical details (optional)                     │  │
│  │  • Format as Markdown                                    │  │
│  │                                                           │  │
│  │ Output: Markdown report (string)                        │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      OUTPUT MANAGER                             │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ • Save report: reports/report_[name]_[timestamp].md     │  │
│  │ • Charts already saved: reports/charts/chart_*.png      │  │
│  │ • Log file: logs/storytelling_system.log                │  │
│  │ • Create DataStory object with all results              │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘


┌─────────────────────────────────────────────────────────────────┐
│                     SUPPORTING MODULES                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  CONFIG.PY                                                      │
│  ├─ Paths (reports/, charts/, logs/, data/)                    │
│  ├─ Analysis settings (thresholds, sample sizes)               │
│  ├─ Visualization settings (size, DPI, style)                  │
│  └─ Report settings (max insights, technical details)          │
│                                                                 │
│  LOGGER.PY                                                      │
│  ├─ Setup logger with file and console handlers               │
│  ├─ Formatted output with timestamps                           │
│  └─ LoggerMixin for easy integration                           │
│                                                                 │
│  MODELS.PY                                                      │
│  ├─ DatasetMetadata (shape, columns, dtypes)                  │
│  ├─ StatisticalInsight (type, description, significance)       │
│  ├─ ChartSpecification (type, variables, parameters)           │
│  ├─ GeneratedChart (specification, path, description)          │
│  └─ DataStory (complete results package)                       │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘


┌─────────────────────────────────────────────────────────────────┐
│                      DATA FLOW DIAGRAM                          │
└─────────────────────────────────────────────────────────────────┘

User Input (Path)
    │
    ▼
┌─────────────┐
│   Dataset   │ (CSV/Excel/JSON/Parquet)
└──────┬──────┘
       │
       ▼
┌──────────────────────────────────┐
│      DataAnalyzerAgent           │
│  • Load & validate               │
│  • Extract metadata              │
│  • Compute statistics            │
│  • Generate insights             │
└──────┬───────────┬───────────────┘
       │           │
       │           └─────────────────┐
       ▼                             ▼
┌─────────────┐              ┌──────────────┐
│  DataFrame  │              │   Insights   │
└──────┬──────┘              └──────┬───────┘
       │                            │
       └────────┬───────────────────┘
                ▼
┌──────────────────────────────────┐
│     VisualizationAgent           │
│  • Create specifications         │
│  • Generate charts               │
│  • Save PNG files                │
└──────┬───────────────────────────┘
       │
       ▼
┌─────────────┐
│   Charts    │ (PNG files)
└──────┬──────┘
       │
       ├──────────────────────────┐
       │                          │
       ▼                          ▼
┌───────────┐              ┌──────────────┐
│ Metadata  │              │   Insights   │
└─────┬─────┘              └──────┬───────┘
      │                           │
      └────────┬──────────────────┘
               ▼
┌──────────────────────────────────┐
│       NarrativeAgent             │
│  • Build report sections         │
│  • Format as Markdown            │
│  • Add recommendations           │
└──────┬───────────────────────────┘
       │
       ▼
┌─────────────┐
│   Report    │ (Markdown)
└──────┬──────┘
       │
       ▼
┌──────────────────────────────────┐
│          Save to Files           │
│  • reports/report_*.md           │
│  • reports/charts/*.png          │
└──────────────────────────────────┘
       │
       ▼
┌─────────────┐
│  DataStory  │ (Complete result)
└──────┬──────┘
       │
       ▼
   User Output
```
