"""
Flask Web Interface for Personal Finance Tracker
A simple web UI for managing finances.
"""

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from datetime import datetime
from database import FinanceDB
from categorizer import categorize_transaction, get_all_categories
import json

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'  # Change in production!

# Initialize database
db = FinanceDB()


@app.route('/')
def index():
    """Dashboard home page."""
    # Get current month summary
    now = datetime.now()
    summary = db.get_monthly_summary(now.year, now.month)

    # Get budget status
    budget_status = db.get_budget_status(now.year, now.month)

    # Get recent transactions
    recent_transactions = db.get_transactions()[:10]

    return render_template('dashboard.html',
                         summary=summary,
                         budget_status=budget_status,
                         recent_transactions=recent_transactions,
                         current_month=now.strftime('%B %Y'))


@app.route('/transactions')
def transactions():
    """View all transactions."""
    # Get filter parameters
    category = request.args.get('category')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    # Get transactions with filters
    trans = db.get_transactions(start_date, end_date, category)

    categories = get_all_categories()

    return render_template('transactions.html',
                         transactions=trans,
                         categories=categories,
                         selected_category=category,
                         start_date=start_date,
                         end_date=end_date)


@app.route('/budgets')
def budgets():
    """Budget management page."""
    now = datetime.now()
    budgets = db.get_budgets()
    budget_status = db.get_budget_status(now.year, now.month)
    categories = get_all_categories()

    return render_template('budgets.html',
                         budgets=budgets,
                         budget_status=budget_status,
                         categories=categories)


@app.route('/budgets/set', methods=['POST'])
def set_budget():
    """Set a new budget."""
    category = request.form.get('category')
    amount = float(request.form.get('amount'))

    db.set_budget(category, amount)
    flash(f'Budget set for {category}: ${amount:.2f}/month', 'success')

    return redirect(url_for('budgets'))


@app.route('/import', methods=['GET', 'POST'])
def import_data():
    """Import CSV data."""
    if request.method == 'POST':
        # Handle file upload
        if 'file' not in request.files:
            flash('No file selected', 'error')
            return redirect(url_for('import_data'))

        file = request.files['file']
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(url_for('import_data'))

        # Save and process file
        import csv
        from io import StringIO

        content = file.read().decode('utf-8')
        reader = csv.DictReader(StringIO(content))

        transactions = []
        for row in reader:
            trans = {
                'date': datetime.strptime(row['Date'], '%Y-%m-%d'),
                'description': row['Description'],
                'amount': float(row['Amount']),
                'category': categorize_transaction(row['Description'])
            }
            transactions.append(trans)

        db.add_transactions_bulk(transactions)
        db.log_import(file.filename, len(transactions))

        flash(f'Successfully imported {len(transactions)} transactions', 'success')
        return redirect(url_for('index'))

    return render_template('import.html')


@app.route('/reports')
def reports():
    """Reports and analytics page."""
    now = datetime.now()

    # Get last 3 months
    months_data = []
    for i in range(3):
        month = now.month - i
        year = now.year
        if month <= 0:
            month += 12
            year -= 1

        summary = db.get_monthly_summary(year, month)
        summary['month_name'] = datetime(year, month, 1).strftime('%B %Y')
        months_data.append(summary)

    months_data.reverse()

    return render_template('reports.html', months_data=months_data)


@app.route('/recurring')
def recurring():
    """Recurring transactions page."""
    recurring_trans = db.get_recurring_transactions()

    # Group by recurring name
    grouped = {}
    for trans in recurring_trans:
        name = trans['recurring_name']
        if name not in grouped:
            grouped[name] = []
        grouped[name].append(trans)

    return render_template('recurring.html', recurring_groups=grouped)


@app.route('/api/monthly-data')
def api_monthly_data():
    """API endpoint for chart data."""
    now = datetime.now()
    months = []
    expenses = []
    income = []

    for i in range(6, 0, -1):
        month = now.month - i
        year = now.year
        if month <= 0:
            month += 12
            year -= 1

        summary = db.get_monthly_summary(year, month)
        months.append(datetime(year, month, 1).strftime('%b'))
        expenses.append(summary['total_expenses'])
        income.append(summary['total_income'])

    return jsonify({
        'months': months,
        'expenses': expenses,
        'income': income
    })


def create_templates():
    """Create template files for the web interface."""
    from pathlib import Path

    # Create templates directory
    templates_dir = Path('templates')
    templates_dir.mkdir(exist_ok=True)

    # Base template
    base_html = """<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Finance Tracker{% endblock %}</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css">
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.8.0/font/bootstrap-icons.css">
    <style>
        body { background: #f8f9fa; }
        .navbar { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
        .card { box-shadow: 0 2px 10px rgba(0,0,0,0.1); border: none; }
        .stat-card { text-align: center; padding: 20px; }
        .stat-card h3 { font-size: 2em; margin: 10px 0; }
    </style>
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark">
        <div class="container">
            <a class="navbar-brand" href="{{ url_for('index') }}">
                <i class="bi bi-wallet2"></i> Finance Tracker
            </a>
            <div class="navbar-nav">
                <a class="nav-link" href="{{ url_for('index') }}">Dashboard</a>
                <a class="nav-link" href="{{ url_for('transactions') }}">Transactions</a>
                <a class="nav-link" href="{{ url_for('budgets') }}">Budgets</a>
                <a class="nav-link" href="{{ url_for('reports') }}">Reports</a>
                <a class="nav-link" href="{{ url_for('recurring') }}">Recurring</a>
                <a class="nav-link" href="{{ url_for('import_data') }}">Import</a>
            </div>
        </div>
    </nav>

    <div class="container mt-4">
        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
                {% for category, message in messages %}
                    <div class="alert alert-{{ 'success' if category == 'success' else 'danger' }} alert-dismissible">
                        {{ message }}
                        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                    </div>
                {% endfor %}
            {% endif %}
        {% endwith %}

        {% block content %}{% endblock %}
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@3.7.0/dist/chart.min.js"></script>
    {% block scripts %}{% endblock %}
</body>
</html>
"""

    # Dashboard template
    dashboard_html = """{% extends "base.html" %}

{% block title %}Dashboard - Finance Tracker{% endblock %}

{% block content %}
<h1>Dashboard <small class="text-muted">{{ current_month }}</small></h1>

<div class="row mt-4">
    <div class="col-md-4">
        <div class="card stat-card">
            <div class="card-body">
                <p class="text-muted mb-0">Total Income</p>
                <h3 class="text-success">${{ "%.2f"|format(summary.total_income) }}</h3>
            </div>
        </div>
    </div>
    <div class="col-md-4">
        <div class="card stat-card">
            <div class="card-body">
                <p class="text-muted mb-0">Total Expenses</p>
                <h3 class="text-danger">${{ "%.2f"|format(summary.total_expenses) }}</h3>
            </div>
        </div>
    </div>
    <div class="col-md-4">
        <div class="card stat-card">
            <div class="card-body">
                <p class="text-muted mb-0">Net</p>
                <h3 class="text-primary">${{ "%.2f"|format(summary.net) }}</h3>
            </div>
        </div>
    </div>
</div>

<div class="row mt-4">
    <div class="col-md-6">
        <div class="card">
            <div class="card-header">
                <h5>Budget Status</h5>
            </div>
            <div class="card-body">
                {% if budget_status %}
                    {% for item in budget_status %}
                        <div class="mb-3">
                            <div class="d-flex justify-content-between">
                                <span>{{ item.category }}</span>
                                <span>${{ "%.2f"|format(item.actual) }} / ${{ "%.2f"|format(item.budget) }}</span>
                            </div>
                            <div class="progress">
                                <div class="progress-bar {% if item.over_budget %}bg-danger{% else %}bg-success{% endif %}"
                                     style="width: {{ [item.percent_used, 100]|min }}%"></div>
                            </div>
                        </div>
                    {% endfor %}
                {% else %}
                    <p class="text-muted">No budgets set. <a href="{{ url_for('budgets') }}">Create one?</a></p>
                {% endif %}
            </div>
        </div>
    </div>

    <div class="col-md-6">
        <div class="card">
            <div class="card-header">
                <h5>Recent Transactions</h5>
            </div>
            <div class="card-body">
                <div class="list-group list-group-flush">
                    {% for trans in recent_transactions %}
                        <div class="list-group-item d-flex justify-content-between">
                            <div>
                                <strong>{{ trans['description'] }}</strong>
                                <br><small class="text-muted">{{ trans['date'] }} • {{ trans['category'] }}</small>
                            </div>
                            <div class="text-end">
                                <strong class="{% if trans['amount'] > 0 %}text-success{% else %}text-danger{% endif %}">
                                    ${{ "%.2f"|format(trans['amount']) }}
                                </strong>
                            </div>
                        </div>
                    {% endfor %}
                </div>
                <a href="{{ url_for('transactions') }}" class="btn btn-sm btn-primary mt-2">View All</a>
            </div>
        </div>
    </div>
</div>
{% endblock %}
"""

    # Write templates
    (templates_dir / 'base.html').write_text(base_html)
    (templates_dir / 'dashboard.html').write_text(dashboard_html)


if __name__ == '__main__':
    create_templates()
    print("Starting Finance Tracker Web Interface...")
    print("Open http://localhost:5000 in your browser")
    app.run(debug=True)
