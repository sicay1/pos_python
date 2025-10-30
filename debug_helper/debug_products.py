#!/usr/bin/env python3
"""
Debug script to check products and categories
"""

import os
import sys

# Add parent directory to Python path to import database module
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import POSDatabase

def debug_products():
    """Debug products and categories"""
    db = POSDatabase()
    
    print("=== CATEGORIES ===")
    categories = db.get_categories()
    for i, cat in enumerate(categories):
        print(f"{i}: {cat}")
    
    print("\n=== ALL PRODUCTS ===")
    products = db.get_products()
    for i, product in enumerate(products):
        print(f"{i}: {product}")
    
    print(f"\nTotal categories: {len(categories)}")
    print(f"Total products: {len(products)}")
    
    # Check products by category
    print("\n=== PRODUCTS BY CATEGORY ===")
    for cat in categories:
        cat_id = cat[0]
        cat_name = cat[1]
        category_products = [p for p in products if p[2] == cat_id]  # p[2] is category_id
        print(f"{cat_name}: {len(category_products)} products")
        for product in category_products:
            print(f"  - {product[1]} (Category Name: {product[7] if len(product) > 7 else 'N/A'})")

if __name__ == "__main__":
    debug_products()
