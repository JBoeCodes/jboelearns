# Personal Finance Tracker

A Python-based personal finance tracker that helps you analyze your spending habits by parsing bank statements and generating insightful reports.

## Features

### Core Features
- Parse CSV bank statements
- Categorize transactions automatically
- SQLite database for persistent storage
- Generate spending reports by category
- Visualize spending patterns with charts
- Track spending over time

### Advanced Features
- **Budget Tracking**: Set monthly budgets per category and track progress
- **Recurring Transaction Detection**: Automatically identify subscriptions and recurring charges
- **Month-over-Month Comparison**: Compare spending trends across multiple months
- **Export Reports**: Generate beautiful PDF and HTML reports
- **Web Interface**: Modern Flask-based web UI for managing finances
- **Command-line Tools**: Comprehensive CLI for power users

## Setup

1. Create a virtual environment:
```bash
python -m venv venv
```

2. Activate the virtual environment:
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Quick Start (Legacy Mode)
```bash
# View report from CSV file
python finance_tracker.py data/your_statement.csv

# With visualizations
python finance_tracker.py data/your_statement.csv -v
```

### Database Mode (Recommended)

```bash
# Import CSV to database
python finance_tracker.py --import data/your_statement.csv

# View current month report
python finance_tracker.py --month 11 --year 2025

# View with visualizations
python finance_tracker.py --month 11 -v

# Export to PDF
python finance_tracker.py --month 11 --export pdf
```

### Budget Management

```bash
# Set budgets
python finance_tracker.py --set-budget Groceries 500
python finance_tracker.py --set-budget Entertainment 200

# Check budget status
python finance_tracker.py --budget
```

### Analysis Tools

```bash
# Month-over-month comparison
python finance_tracker.py --compare

# Detect recurring transactions
python finance_tracker.py --recurring

# Specific month analysis
python finance_tracker.py --month 10 --year 2025 -v
```

### Web Interface

```bash
# Start web server
python webapp.py

# Open http://localhost:5000 in your browser
```

## Project Structure

```
finance-tracker/
├── README.md
├── GETTING_STARTED.md
├── requirements.txt
├── .gitignore
├── finance_tracker.py    # Main CLI application
├── webapp.py             # Flask web interface
├── database.py           # SQLite database handler
├── categorizer.py        # Transaction categorization logic
├── visualizer.py         # Chart generation
├── recurring.py          # Recurring transaction detection
├── comparison.py         # Month-over-month comparison
├── export.py             # PDF/HTML export
├── data/                 # Place your CSV files here
│   └── sample.csv        # Sample data format
├── reports/              # Generated reports saved here
├── templates/            # Flask HTML templates
└── finance_tracker.db    # SQLite database (created on first run)
```

## CSV Format

Your bank statement CSV should have columns like:
- Date
- Description
- Amount
- (Optional) Category

See `data/sample.csv` for an example format.

## Feature Status

- [x] Basic CSV parsing
- [x] Transaction categorization
- [x] Summary reports
- [x] Visualization with matplotlib
- [x] SQLite database for history
- [x] Budget tracking
- [x] Monthly comparisons
- [x] Recurring transaction detection
- [x] PDF/HTML export
- [x] Web interface

## CLI Reference

```
Options:
  csv_file                  Legacy mode: Parse CSV file directly
  --import, -i FILE         Import CSV file to database
  --month, -m MONTH         Analyze specific month (1-12)
  --year, -y YEAR           Year to analyze (default: current)
  --budget, -b              Show budget status
  --set-budget CAT AMOUNT   Set budget for category
  --compare                 Compare last 3 months
  --recurring               Show recurring transactions
  --visualize, -v           Generate charts
  --export {pdf,html}       Export report
  --db PATH                 Database file path
```

---
*Created: 2025-11-11*
