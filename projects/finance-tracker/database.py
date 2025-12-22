"""
Database Module
Handles SQLite database operations for storing transactions and budgets.
"""

import sqlite3
from datetime import datetime
from pathlib import Path


class FinanceDB:
    """Database handler for finance tracker."""

    def __init__(self, db_path='finance_tracker.db'):
        """Initialize database connection."""
        self.db_path = db_path
        self.conn = None
        self.setup_database()

    def setup_database(self):
        """Create database tables if they don't exist."""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        cursor = self.conn.cursor()

        # Transactions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE NOT NULL,
                description TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                is_recurring BOOLEAN DEFAULT 0,
                recurring_name TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Budgets table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS budgets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                period TEXT DEFAULT 'monthly',
                start_date DATE,
                end_date DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(category, period, start_date)
            )
        ''')

        # Import history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS import_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                import_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                transaction_count INTEGER
            )
        ''')

        self.conn.commit()

    def add_transaction(self, date, description, amount, category,
                       is_recurring=False, recurring_name=None):
        """Add a single transaction to the database."""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO transactions (date, description, amount, category,
                                    is_recurring, recurring_name)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (date, description, amount, category, is_recurring, recurring_name))
        self.conn.commit()
        return cursor.lastrowid

    def add_transactions_bulk(self, transactions):
        """Add multiple transactions at once."""
        cursor = self.conn.cursor()
        for trans in transactions:
            cursor.execute('''
                INSERT INTO transactions (date, description, amount, category,
                                        is_recurring, recurring_name)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                trans['date'].strftime('%Y-%m-%d'),
                trans['description'],
                trans['amount'],
                trans['category'],
                trans.get('is_recurring', False),
                trans.get('recurring_name')
            ))
        self.conn.commit()

    def get_transactions(self, start_date=None, end_date=None, category=None):
        """Retrieve transactions with optional filters."""
        cursor = self.conn.cursor()
        query = 'SELECT * FROM transactions WHERE 1=1'
        params = []

        if start_date:
            query += ' AND date >= ?'
            params.append(start_date)
        if end_date:
            query += ' AND date <= ?'
            params.append(end_date)
        if category:
            query += ' AND category = ?'
            params.append(category)

        query += ' ORDER BY date DESC'
        cursor.execute(query, params)
        return cursor.fetchall()

    def get_transactions_by_month(self, year, month):
        """Get all transactions for a specific month."""
        start_date = f'{year}-{month:02d}-01'
        if month == 12:
            end_date = f'{year + 1}-01-01'
        else:
            end_date = f'{year}-{month + 1:02d}-01'

        return self.get_transactions(start_date, end_date)

    def set_budget(self, category, amount, period='monthly',
                   start_date=None, end_date=None):
        """Set a budget for a category."""
        if start_date is None:
            start_date = datetime.now().strftime('%Y-%m-01')

        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO budgets (category, amount, period, start_date, end_date)
            VALUES (?, ?, ?, ?, ?)
        ''', (category, amount, period, start_date, end_date))
        self.conn.commit()

    def get_budgets(self, active_only=True):
        """Get all budgets."""
        cursor = self.conn.cursor()
        query = 'SELECT * FROM budgets'

        if active_only:
            query += ' WHERE end_date IS NULL OR end_date >= date("now")'

        cursor.execute(query)
        return cursor.fetchall()

    def get_budget_status(self, year, month):
        """Get budget vs actual spending for a month."""
        budgets = self.get_budgets()
        transactions = self.get_transactions_by_month(year, month)

        # Calculate actual spending by category
        actual = {}
        for trans in transactions:
            if trans['amount'] < 0:  # Only expenses
                category = trans['category']
                if category not in actual:
                    actual[category] = 0
                actual[category] += abs(trans['amount'])

        # Compare with budgets
        status = []
        for budget in budgets:
            category = budget['category']
            budget_amount = budget['amount']
            actual_amount = actual.get(category, 0)
            remaining = budget_amount - actual_amount
            percent_used = (actual_amount / budget_amount * 100) if budget_amount > 0 else 0

            status.append({
                'category': category,
                'budget': budget_amount,
                'actual': actual_amount,
                'remaining': remaining,
                'percent_used': percent_used,
                'over_budget': actual_amount > budget_amount
            })

        return status

    def get_monthly_summary(self, year, month):
        """Get summary statistics for a month."""
        transactions = self.get_transactions_by_month(year, month)

        total_income = 0
        total_expenses = 0
        by_category = {}

        for trans in transactions:
            amount = trans['amount']
            category = trans['category']

            if amount > 0:
                total_income += amount
            else:
                total_expenses += abs(amount)
                if category not in by_category:
                    by_category[category] = 0
                by_category[category] += abs(amount)

        return {
            'total_income': total_income,
            'total_expenses': total_expenses,
            'net': total_income - total_expenses,
            'by_category': by_category,
            'transaction_count': len(transactions)
        }

    def get_recurring_transactions(self):
        """Get all transactions marked as recurring."""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM transactions
            WHERE is_recurring = 1
            ORDER BY recurring_name, date DESC
        ''')
        return cursor.fetchall()

    def mark_as_recurring(self, transaction_id, recurring_name):
        """Mark a transaction as recurring."""
        cursor = self.conn.cursor()
        cursor.execute('''
            UPDATE transactions
            SET is_recurring = 1, recurring_name = ?
            WHERE id = ?
        ''', (recurring_name, transaction_id))
        self.conn.commit()

    def log_import(self, filename, count):
        """Log a CSV import."""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO import_history (filename, transaction_count)
            VALUES (?, ?)
        ''', (filename, count))
        self.conn.commit()

    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
