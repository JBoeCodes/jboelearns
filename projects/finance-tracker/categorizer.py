"""
Transaction Categorization Module
Automatically categorizes transactions based on description keywords.
"""

# Category keywords mapping
CATEGORY_KEYWORDS = {
    'Groceries': ['grocery', 'supermarket', 'market', 'whole foods', 'trader joe', 'safeway', 'walmart'],
    'Restaurants': ['restaurant', 'cafe', 'coffee', 'starbucks', 'pizza', 'burger', 'food'],
    'Transportation': ['uber', 'lyft', 'gas', 'fuel', 'parking', 'transit', 'metro', 'bus'],
    'Utilities': ['electric', 'water', 'internet', 'phone', 'mobile', 'cable', 'utility'],
    'Entertainment': ['netflix', 'spotify', 'hulu', 'disney', 'movie', 'theater', 'game', 'steam'],
    'Shopping': ['amazon', 'target', 'ebay', 'shop', 'store', 'retail'],
    'Health': ['pharmacy', 'doctor', 'hospital', 'medical', 'health', 'cvs', 'walgreens'],
    'Income': ['salary', 'paycheck', 'deposit', 'transfer in', 'refund'],
    'Housing': ['rent', 'mortgage', 'landlord', 'apartment'],
}


def categorize_transaction(description):
    """
    Categorize a transaction based on its description.

    Args:
        description: Transaction description string

    Returns:
        Category name as string
    """
    description_lower = description.lower()

    # Check each category's keywords
    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in description_lower:
                return category

    # Default category if no match found
    return 'Other'


def add_custom_category(category_name, keywords):
    """
    Add a custom category with keywords.

    Args:
        category_name: Name of the category
        keywords: List of keywords to match
    """
    CATEGORY_KEYWORDS[category_name] = keywords


def get_all_categories():
    """Get list of all available categories."""
    return list(CATEGORY_KEYWORDS.keys())
