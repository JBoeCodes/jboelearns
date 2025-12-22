# Getting Started with Personal Finance Tracker

## Quick Start Guide

### Step 1: Set Up Your Environment

Open a terminal in the `finance-tracker` directory and create a virtual environment:

```bash
# Create virtual environment
python -m venv venv

# Activate it (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Import Your Data to the Database

The tracker now uses a SQLite database for persistent storage:

```bash
# Import sample data
python finance_tracker.py --import data/sample.csv
```

You should see: "✓ Imported 20 transactions to database"

### Step 3: View Your Financial Report

```bash
# View report for current month
python finance_tracker.py --month 11 --year 2025

# Or view all data
python finance_tracker.py
```

### Step 4: Set Up Budgets

Set monthly budgets for different categories:

```bash
python finance_tracker.py --set-budget Groceries 500
python finance_tracker.py --set-budget Restaurants 200
python finance_tracker.py --set-budget Entertainment 150

# Check budget status
python finance_tracker.py --budget
```

### Step 5: Generate Visualizations

Add the `-v` flag to create charts:

```bash
python finance_tracker.py --month 11 -v
```

Check the `reports/` folder for:
- `expenses_by_category.png` - Pie chart of your spending
- `spending_timeline.png` - Daily spending over time

### Step 6: Try the Web Interface

For a modern UI experience:

```bash
python webapp.py
```

Then open http://localhost:5000 in your browser!

## Customizing Categories

Edit `categorizer.py` to add your own categories or keywords:

```python
CATEGORY_KEYWORDS = {
    'Your Category': ['keyword1', 'keyword2'],
    # ... add more
}
```

## Advanced Features

### Month-over-Month Comparison

Compare your spending across the last 3 months:

```bash
python finance_tracker.py --compare
```

This shows:
- Income, expenses, and net for each month
- Spending trends
- Category breakdown comparison

### Recurring Transaction Detection

Automatically detect subscriptions and recurring charges:

```bash
# Import with recurring detection
python finance_tracker.py --import data/your_file.csv --recurring

# View detected recurring transactions
python finance_tracker.py --recurring
```

### Export Reports

Generate beautiful reports to share or archive:

```bash
# Export to HTML
python finance_tracker.py --month 11 --export html

# Export to PDF (requires reportlab)
python finance_tracker.py --month 11 --export pdf
```

Reports are saved in the `reports/` directory.

## Web Interface Features

The web interface provides:

1. **Dashboard** - Overview of current month with budget status
2. **Transactions** - Browse and filter all transactions
3. **Budgets** - Manage budgets visually with progress bars
4. **Reports** - View multi-month comparisons
5. **Recurring** - See all detected recurring transactions
6. **Import** - Upload CSV files directly through the browser

## Working with Your Own Data

1. Export your bank statement as a CSV file
2. Make sure it has these columns:
   - `Date` (format: YYYY-MM-DD)
   - `Description` (transaction description)
   - `Amount` (positive for income, negative for expenses)

3. Import it to the database:
   ```bash
   python finance_tracker.py --import data/your_bank_statement.csv
   ```

## Learning Opportunities

This project demonstrates many Python concepts:

### Database Operations
- **SQLite Integration**: See `database.py` for database schema and queries
- **Transaction Management**: Learn about ACID properties

### Data Analysis
- **Pandas**: Data manipulation for complex operations
- **Statistics**: Calculate trends and comparisons in `comparison.py`

### Pattern Recognition
- **Recurring Detection**: Algorithm in `recurring.py` finds patterns
- **String Matching**: Categorization logic in `categorizer.py`

### Web Development
- **Flask Framework**: Full web app in `webapp.py`
- **Templates**: HTML templates with Jinja2
- **REST APIs**: API endpoints for chart data

### Data Visualization
- **Matplotlib**: Charts in `visualizer.py`
- **ReportLab**: PDF generation in `export.py`

### Command-line Tools
- **Argparse**: Comprehensive CLI in `finance_tracker.py`
- **User Experience**: Progress indicators and formatted output

## Troubleshooting

**Issue**: `ModuleNotFoundError: No module named 'matplotlib'`
- **Solution**: Make sure you activated your virtual environment and ran `pip install -r requirements.txt`

**Issue**: CSV parsing errors
- **Solution**: Check that your CSV has the correct column names (Date, Description, Amount)

**Issue**: Charts not generating
- **Solution**: Make sure the `reports/` directory exists and you have write permissions

## Getting Help

If you run into issues or want to add features, feel free to experiment! This is your learning project.

Happy tracking!
