"""
Visualization Module
Generates charts and graphs for financial data.
"""

import matplotlib.pyplot as plt
from datetime import datetime
from collections import defaultdict


def generate_charts(summary, transactions, output_dir):
    """
    Generate visualization charts for the financial data.

    Args:
        summary: Summary dictionary from generate_summary()
        transactions: List of transaction dictionaries
        output_dir: Path object for output directory
    """
    # Create pie chart of expenses by category
    create_category_pie_chart(summary, output_dir)

    # Create spending over time chart
    create_spending_timeline(transactions, output_dir)

    print(f"Charts generated successfully in {output_dir}/")


def create_category_pie_chart(summary, output_dir):
    """Create a pie chart showing expenses by category."""
    # Filter out positive amounts (income) and get only expenses
    expenses = {
        cat: abs(amt)
        for cat, amt in summary['by_category'].items()
        if amt < 0
    }

    if not expenses:
        print("No expenses to visualize")
        return

    # Sort by amount
    categories = list(expenses.keys())
    amounts = list(expenses.values())

    # Create pie chart
    plt.figure(figsize=(10, 8))
    plt.pie(amounts, labels=categories, autopct='%1.1f%%', startangle=90)
    plt.title('Expenses by Category', fontsize=16, fontweight='bold')
    plt.axis('equal')

    # Save
    output_path = output_dir / 'expenses_by_category.png'
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()


def create_spending_timeline(transactions, output_dir):
    """Create a timeline chart showing spending over time."""
    # Group transactions by date
    daily_spending = defaultdict(float)

    for trans in transactions:
        date = trans['date'].date()
        if trans['amount'] < 0:  # Only expenses
            daily_spending[date] += abs(trans['amount'])

    if not daily_spending:
        print("No spending data to visualize")
        return

    # Sort by date
    dates = sorted(daily_spending.keys())
    amounts = [daily_spending[date] for date in dates]

    # Create line chart
    plt.figure(figsize=(12, 6))
    plt.plot(dates, amounts, marker='o', linestyle='-', linewidth=2, markersize=6)
    plt.title('Daily Spending Over Time', fontsize=16, fontweight='bold')
    plt.xlabel('Date', fontsize=12)
    plt.ylabel('Amount Spent ($)', fontsize=12)
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)

    # Save
    output_path = output_dir / 'spending_timeline.png'
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
