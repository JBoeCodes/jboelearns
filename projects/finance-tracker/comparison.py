"""
Month-over-Month Comparison Module
Compares spending across multiple months.
"""

from datetime import datetime


def generate_comparison_report(db, year=None):
    """
    Generate a comparison report for the last 3 months.

    Args:
        db: FinanceDB instance
        year: Year to analyze (default: current year)
    """
    if year is None:
        year = datetime.now().year

    current_month = datetime.now().month

    # Get last 3 months
    months = []
    for i in range(3):
        month = current_month - i
        year_adj = year
        if month <= 0:
            month += 12
            year_adj -= 1
        months.append((year_adj, month))

    months.reverse()  # Chronological order

    # Get summaries for each month
    summaries = []
    for y, m in months:
        summary = db.get_monthly_summary(y, m)
        summary['year'] = y
        summary['month'] = m
        summaries.append(summary)

    # Print comparison table
    print("\n" + "="*80)
    print("MONTH-OVER-MONTH COMPARISON")
    print("="*80 + "\n")

    # Header
    print(f"{'Month':<15} {'Income':>12} {'Expenses':>12} {'Net':>12} {'Transactions':>12}")
    print("-"*80)

    # Data rows
    for summary in summaries:
        month_str = f"{summary['year']}-{summary['month']:02d}"
        print(f"{month_str:<15} "
              f"${summary['total_income']:>11.2f} "
              f"${summary['total_expenses']:>11.2f} "
              f"${summary['net']:>11.2f} "
              f"{summary['transaction_count']:>12}")

    print("-"*80)

    # Calculate trends
    if len(summaries) >= 2:
        expense_change = summaries[-1]['total_expenses'] - summaries[-2]['total_expenses']
        expense_pct = (expense_change / summaries[-2]['total_expenses'] * 100) if summaries[-2]['total_expenses'] > 0 else 0

        print(f"\nExpense Trend: ", end="")
        if expense_change > 0:
            print(f"↑ +${expense_change:.2f} ({expense_pct:+.1f}%)")
        else:
            print(f"↓ ${expense_change:.2f} ({expense_pct:+.1f}%)")

    # Category comparison
    print("\n" + "="*80)
    print("CATEGORY BREAKDOWN")
    print("="*80 + "\n")

    # Get all categories
    all_categories = set()
    for summary in summaries:
        all_categories.update(summary['by_category'].keys())

    # Print category table
    print(f"{'Category':<20}", end="")
    for summary in summaries:
        month_str = f"{summary['year']}-{summary['month']:02d}"
        print(f"{month_str:>15}", end="")
    print()
    print("-"*80)

    for category in sorted(all_categories):
        print(f"{category:<20}", end="")
        for summary in summaries:
            amount = summary['by_category'].get(category, 0)
            if amount != 0:
                print(f"${abs(amount):>14.2f}", end="")
            else:
                print(f"{'—':>15}", end="")
        print()

    print("="*80 + "\n")


def compare_two_months(db, year1, month1, year2, month2):
    """
    Compare two specific months.

    Args:
        db: FinanceDB instance
        year1, month1: First month to compare
        year2, month2: Second month to compare

    Returns:
        Dictionary with comparison data
    """
    summary1 = db.get_monthly_summary(year1, month1)
    summary2 = db.get_monthly_summary(year2, month2)

    comparison = {
        'month1': f"{year1}-{month1:02d}",
        'month2': f"{year2}-{month2:02d}",
        'income_change': summary2['total_income'] - summary1['total_income'],
        'expense_change': summary2['total_expenses'] - summary1['total_expenses'],
        'net_change': summary2['net'] - summary1['net'],
        'category_changes': {}
    }

    # Calculate category changes
    all_categories = set(list(summary1['by_category'].keys()) + list(summary2['by_category'].keys()))
    for category in all_categories:
        amt1 = abs(summary1['by_category'].get(category, 0))
        amt2 = abs(summary2['by_category'].get(category, 0))
        comparison['category_changes'][category] = amt2 - amt1

    return comparison
