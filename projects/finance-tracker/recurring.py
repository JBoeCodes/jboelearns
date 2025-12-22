"""
Recurring Transaction Detection Module
Identifies subscriptions and recurring charges automatically.
"""

from collections import defaultdict
from datetime import timedelta


def detect_recurring_transactions(transactions):
    """
    Detect recurring transactions based on similar amounts and descriptions.

    Args:
        transactions: List of transaction dictionaries

    Returns:
        List of transactions with recurring flags set
    """
    # Sort transactions by date
    sorted_trans = sorted(transactions, key=lambda x: x['date'])

    # Group transactions by similar description and amount
    groups = defaultdict(list)

    for trans in sorted_trans:
        # Create a key based on simplified description and amount
        desc_key = simplify_description(trans['description'])
        amount_key = round(abs(trans['amount']), 2)
        key = (desc_key, amount_key)
        groups[key].append(trans)

    # Check each group for recurring pattern
    for (desc, amount), group_trans in groups.items():
        if len(group_trans) >= 2:  # At least 2 occurrences
            # Check if transactions are roughly monthly
            is_recurring = check_if_monthly(group_trans)

            if is_recurring:
                recurring_name = f"{desc} (${amount:.2f})"
                for trans in group_trans:
                    trans['is_recurring'] = True
                    trans['recurring_name'] = recurring_name

    return transactions


def simplify_description(description):
    """
    Simplify transaction description for matching.
    Removes numbers, dates, and special characters.
    """
    import re

    # Convert to lowercase
    desc = description.lower()

    # Remove common patterns like dates, transaction IDs
    desc = re.sub(r'\d{2,}', '', desc)  # Remove numbers
    desc = re.sub(r'[^a-z\s]', '', desc)  # Remove special chars
    desc = desc.strip()

    # Get first few meaningful words
    words = desc.split()[:3]
    return ' '.join(words) if words else description


def check_if_monthly(transactions):
    """
    Check if transactions occur roughly monthly (25-35 days apart).
    """
    if len(transactions) < 2:
        return False

    dates = [t['date'] for t in transactions]
    dates.sort()

    # Check gaps between consecutive transactions
    monthly_count = 0
    for i in range(len(dates) - 1):
        gap = (dates[i + 1] - dates[i]).days
        # Consider 25-35 days as monthly (accounts for different month lengths)
        if 25 <= gap <= 35:
            monthly_count += 1

    # If most gaps are monthly, mark as recurring
    return monthly_count >= (len(dates) - 1) * 0.7  # 70% threshold


def get_recurring_summary(transactions):
    """
    Get summary of all recurring transactions.

    Returns:
        Dictionary with recurring transaction stats
    """
    recurring = [t for t in transactions if t.get('is_recurring')]

    summary = defaultdict(lambda: {'count': 0, 'total': 0, 'transactions': []})

    for trans in recurring:
        name = trans.get('recurring_name', 'Unknown')
        summary[name]['count'] += 1
        summary[name]['total'] += abs(trans['amount'])
        summary[name]['transactions'].append(trans)

    return dict(summary)
