"""
Personal Finance Tracker - Main Application
Parses bank statements and generates spending reports.
"""

import csv
import argparse
from datetime import datetime
from pathlib import Path
from categorizer import categorize_transaction
from visualizer import generate_charts
from database import FinanceDB
from recurring import detect_recurring_transactions
from comparison import generate_comparison_report
from export import export_to_pdf, export_to_html


def parse_csv(filepath):
    """
    Parse a CSV bank statement file.

    Args:
        filepath: Path to the CSV file

    Returns:
        List of transaction dictionaries
    """
    transactions = []

    with open(filepath, 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file)

        for row in reader:
            transaction = {
                'date': datetime.strptime(row['Date'], '%Y-%m-%d'),
                'description': row['Description'],
                'amount': float(row['Amount']),
                'category': categorize_transaction(row['Description'])
            }
            transactions.append(transaction)

    return transactions


def generate_summary(transactions):
    """
    Generate a summary report of transactions by category.

    Args:
        transactions: List of transaction dictionaries

    Returns:
        Dictionary with category totals
    """
    summary = {}
    total_income = 0
    total_expenses = 0

    for trans in transactions:
        category = trans['category']
        amount = trans['amount']

        if category not in summary:
            summary[category] = 0
        summary[category] += amount

        if amount > 0:
            total_income += amount
        else:
            total_expenses += abs(amount)

    return {
        'by_category': summary,
        'total_income': total_income,
        'total_expenses': total_expenses,
        'net': total_income - total_expenses
    }


def print_report(summary, transactions):
    """Print a formatted report to the console."""
    print("\n" + "="*50)
    print("PERSONAL FINANCE REPORT")
    print("="*50 + "\n")

    print(f"Total Transactions: {len(transactions)}")
    print(f"Total Income: ${summary['total_income']:.2f}")
    print(f"Total Expenses: ${summary['total_expenses']:.2f}")
    print(f"Net: ${summary['net']:.2f}\n")

    print("-"*50)
    print("SPENDING BY CATEGORY")
    print("-"*50)

    # Sort categories by amount (expenses first, negative values)
    sorted_categories = sorted(
        summary['by_category'].items(),
        key=lambda x: x[1]
    )

    for category, amount in sorted_categories:
        if amount < 0:
            print(f"{category:.<30} ${abs(amount):>10.2f}")

    print("="*50 + "\n")


def main():
    """Main application entry point."""
    parser = argparse.ArgumentParser(
        description='Personal Finance Tracker - Analyze your spending'
    )
    parser.add_argument(
        'csv_file',
        nargs='?',
        help='Path to your bank statement CSV file'
    )
    parser.add_argument(
        '--import', '-i',
        dest='import_file',
        help='Import CSV file to database'
    )
    parser.add_argument(
        '--visualize', '-v',
        action='store_true',
        help='Generate charts and visualizations'
    )
    parser.add_argument(
        '--month', '-m',
        type=int,
        help='Month to analyze (1-12)'
    )
    parser.add_argument(
        '--year', '-y',
        type=int,
        default=datetime.now().year,
        help='Year to analyze (default: current year)'
    )
    parser.add_argument(
        '--budget', '-b',
        action='store_true',
        help='Show budget status'
    )
    parser.add_argument(
        '--set-budget',
        nargs=2,
        metavar=('CATEGORY', 'AMOUNT'),
        help='Set budget for a category'
    )
    parser.add_argument(
        '--compare',
        action='store_true',
        help='Compare last 3 months'
    )
    parser.add_argument(
        '--recurring',
        action='store_true',
        help='Detect and show recurring transactions'
    )
    parser.add_argument(
        '--export',
        choices=['pdf', 'html'],
        help='Export report to PDF or HTML'
    )
    parser.add_argument(
        '--db',
        default='finance_tracker.db',
        help='Database file path (default: finance_tracker.db)'
    )

    args = parser.parse_args()

    # Initialize database
    db = FinanceDB(args.db)

    try:
        # Import CSV file to database
        if args.import_file:
            print(f"Importing transactions from {args.import_file}...")
            transactions = parse_csv(args.import_file)

            # Detect recurring transactions
            if args.recurring:
                transactions = detect_recurring_transactions(transactions)

            db.add_transactions_bulk(transactions)
            db.log_import(args.import_file, len(transactions))
            print(f"✓ Imported {len(transactions)} transactions to database")
            return

        # Set budget
        if args.set_budget:
            category, amount = args.set_budget
            db.set_budget(category, float(amount))
            print(f"✓ Budget set: {category} = ${float(amount):.2f}/month")
            return

        # Show budget status
        if args.budget:
            month = args.month or datetime.now().month
            year = args.year
            print(f"\nBudget Status for {year}-{month:02d}\n")
            print("="*70)

            status = db.get_budget_status(year, month)
            if not status:
                print("No budgets set. Use --set-budget to create budgets.")
            else:
                for item in status:
                    status_symbol = "⚠️ " if item['over_budget'] else "✓ "
                    print(f"{status_symbol}{item['category']:.<25} "
                          f"${item['actual']:>8.2f} / ${item['budget']:>8.2f} "
                          f"({item['percent_used']:>5.1f}%)")
            print("="*70 + "\n")
            return

        # Month-over-month comparison
        if args.compare:
            print("\nMonth-over-Month Comparison")
            generate_comparison_report(db, args.year)
            return

        # Show recurring transactions
        if args.recurring:
            recurring = db.get_recurring_transactions()
            if not recurring:
                print("No recurring transactions found.")
            else:
                print(f"\nRecurring Transactions ({len(recurring)} found)\n")
                print("="*60)
                current_name = None
                for trans in recurring:
                    if trans['recurring_name'] != current_name:
                        current_name = trans['recurring_name']
                        print(f"\n{current_name}:")
                    print(f"  {trans['date']} - ${abs(trans['amount']):>8.2f} - {trans['description']}")
                print("="*60 + "\n")
            return

        # Generate report for specific month or from CSV
        if args.csv_file:
            # Parse transactions from CSV (legacy mode)
            print(f"Reading transactions from {args.csv_file}...")
            transactions = parse_csv(args.csv_file)
            summary = generate_summary(transactions)
        elif args.month:
            # Get transactions from database for specific month
            transactions = db.get_transactions_by_month(args.year, args.month)
            transactions = [dict(t) for t in transactions]  # Convert Row objects
            # Convert date strings back to datetime objects
            for t in transactions:
                t['date'] = datetime.strptime(t['date'], '%Y-%m-%d')
            summary = generate_summary(transactions)
            print(f"\nReport for {args.year}-{args.month:02d}")
        else:
            # Get all transactions from database
            transactions = db.get_transactions()
            transactions = [dict(t) for t in transactions]
            for t in transactions:
                t['date'] = datetime.strptime(t['date'], '%Y-%m-%d')
            summary = generate_summary(transactions)

        # Print report
        if transactions:
            print_report(summary, transactions)

            # Generate visualizations
            if args.visualize:
                print("Generating charts...")
                output_dir = Path('reports')
                output_dir.mkdir(exist_ok=True)
                generate_charts(summary, transactions, output_dir)
                print(f"Charts saved to {output_dir}/")

            # Export report
            if args.export == 'pdf':
                output_dir = Path('reports')
                output_dir.mkdir(exist_ok=True)
                export_to_pdf(summary, transactions, output_dir / 'report.pdf')
                print(f"Report exported to reports/report.pdf")
            elif args.export == 'html':
                output_dir = Path('reports')
                output_dir.mkdir(exist_ok=True)
                export_to_html(summary, transactions, output_dir / 'report.html')
                print(f"Report exported to reports/report.html")
        else:
            print("No transactions found. Import data using --import")

    finally:
        db.close()


if __name__ == '__main__':
    main()
