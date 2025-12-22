"""
Export Module
Export reports to PDF and HTML formats.
"""

from datetime import datetime
from pathlib import Path


def export_to_html(summary, transactions, output_path):
    """
    Export financial report to HTML.

    Args:
        summary: Summary dictionary
        transactions: List of transactions
        output_path: Path to save HTML file
    """
    html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Personal Finance Report</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 20px;
        }}
        .header h1 {{
            margin: 0;
            font-size: 2.5em;
        }}
        .summary-cards {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        .card {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .card h3 {{
            margin: 0 0 10px 0;
            color: #666;
            font-size: 0.9em;
            text-transform: uppercase;
        }}
        .card .amount {{
            font-size: 2em;
            font-weight: bold;
            margin: 0;
        }}
        .income {{ color: #10b981; }}
        .expense {{ color: #ef4444; }}
        .net {{ color: #3b82f6; }}
        table {{
            width: 100%;
            background: white;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            border-collapse: collapse;
        }}
        th {{
            background: #667eea;
            color: white;
            padding: 15px;
            text-align: left;
        }}
        td {{
            padding: 12px 15px;
            border-bottom: 1px solid #eee;
        }}
        tr:hover {{
            background: #f9f9f9;
        }}
        .footer {{
            margin-top: 30px;
            text-align: center;
            color: #666;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Personal Finance Report</h1>
        <p>Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
    </div>

    <div class="summary-cards">
        <div class="card">
            <h3>Total Income</h3>
            <p class="amount income">${summary['total_income']:,.2f}</p>
        </div>
        <div class="card">
            <h3>Total Expenses</h3>
            <p class="amount expense">${summary['total_expenses']:,.2f}</p>
        </div>
        <div class="card">
            <h3>Net</h3>
            <p class="amount net">${summary['net']:,.2f}</p>
        </div>
        <div class="card">
            <h3>Transactions</h3>
            <p class="amount">{len(transactions)}</p>
        </div>
    </div>

    <h2>Spending by Category</h2>
    <table>
        <thead>
            <tr>
                <th>Category</th>
                <th>Amount</th>
                <th>% of Total</th>
            </tr>
        </thead>
        <tbody>
"""

    # Sort categories by expense amount
    expense_categories = [(cat, abs(amt)) for cat, amt in summary['by_category'].items() if amt < 0]
    expense_categories.sort(key=lambda x: x[1], reverse=True)

    for category, amount in expense_categories:
        percentage = (amount / summary['total_expenses'] * 100) if summary['total_expenses'] > 0 else 0
        html += f"""
            <tr>
                <td>{category}</td>
                <td>${amount:,.2f}</td>
                <td>{percentage:.1f}%</td>
            </tr>
"""

    html += """
        </tbody>
    </table>

    <h2 style="margin-top: 30px;">Recent Transactions</h2>
    <table>
        <thead>
            <tr>
                <th>Date</th>
                <th>Description</th>
                <th>Category</th>
                <th>Amount</th>
            </tr>
        </thead>
        <tbody>
"""

    # Show last 50 transactions
    recent_trans = sorted(transactions, key=lambda x: x['date'], reverse=True)[:50]
    for trans in recent_trans:
        amount_class = 'income' if trans['amount'] > 0 else 'expense'
        html += f"""
            <tr>
                <td>{trans['date'].strftime('%Y-%m-%d')}</td>
                <td>{trans['description']}</td>
                <td>{trans['category']}</td>
                <td class="{amount_class}">${trans['amount']:,.2f}</td>
            </tr>
"""

    html += f"""
        </tbody>
    </table>

    <div class="footer">
        <p>Personal Finance Tracker | Generated with Python</p>
    </div>
</body>
</html>
"""

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)


def export_to_pdf(summary, transactions, output_path):
    """
    Export financial report to PDF.

    Args:
        summary: Summary dictionary
        transactions: List of transactions
        output_path: Path to save PDF file
    """
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.units import inch

        doc = SimpleDocTemplate(str(output_path), pagesize=letter)
        story = []
        styles = getSampleStyleSheet()

        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#667eea'),
            spaceAfter=30,
        )
        title = Paragraph("Personal Finance Report", title_style)
        story.append(title)

        # Date
        date_text = f"Generated on {datetime.now().strftime('%B %d, %Y')}"
        story.append(Paragraph(date_text, styles['Normal']))
        story.append(Spacer(1, 0.3*inch))

        # Summary Table
        summary_data = [
            ['Metric', 'Amount'],
            ['Total Income', f"${summary['total_income']:,.2f}"],
            ['Total Expenses', f"${summary['total_expenses']:,.2f}"],
            ['Net', f"${summary['net']:,.2f}"],
            ['Transactions', str(len(transactions))]
        ]

        summary_table = Table(summary_data)
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))

        story.append(summary_table)
        story.append(Spacer(1, 0.5*inch))

        # Category Breakdown
        story.append(Paragraph("Spending by Category", styles['Heading2']))
        story.append(Spacer(1, 0.2*inch))

        category_data = [['Category', 'Amount', '% of Total']]
        expense_categories = [(cat, abs(amt)) for cat, amt in summary['by_category'].items() if amt < 0]
        expense_categories.sort(key=lambda x: x[1], reverse=True)

        for category, amount in expense_categories:
            percentage = (amount / summary['total_expenses'] * 100) if summary['total_expenses'] > 0 else 0
            category_data.append([category, f"${amount:,.2f}", f"{percentage:.1f}%"])

        category_table = Table(category_data)
        category_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))

        story.append(category_table)

        # Build PDF
        doc.build(story)

    except ImportError:
        print("Warning: reportlab not installed. Falling back to HTML export.")
        # Fallback to HTML if reportlab not available
        html_path = output_path.with_suffix('.html')
        export_to_html(summary, transactions, html_path)
        print(f"Exported to HTML instead: {html_path}")
