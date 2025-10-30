#!/usr/bin/env python3
"""
Test category filtering
"""

import os
import sys

# Add parent directory to Python path to import database module
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import POSDatabase

def test_filtering():
    """Test category filtering logic"""
    db = POSDatabase()
    
    # Get all products
    products = db.get_products()
    
    print("Testing category filtering...")
    print(f"Total products: {len(products)}")
    
    # Test filtering for Clothing
    clothing_products = [p for p in products if p[8] == "Clothing"]  # p[8] is category_name
    print(f"Clothing products: {len(clothing_products)}")
    for product in clothing_products:
        print(f"  - {product[1]} (Category: {product[8]})")
    
    print("\nTesting 'All Categories'...")
    all_products = products  # No filtering for "All Categories"
    print(f"All products: {len(all_products)}")

if __name__ == "__main__":
    test_filtering()
