#!/usr/bin/env python3
"""
Script to reset the POS database with fresh sample data
"""

import os
import sys
import sqlite3

# Add parent directory to Python path to import database module
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import POSDatabase

def reset_database():
    """Reset the database with fresh sample data"""
    db_file = "pos_system.db"
    
    # Remove existing database file if it exists
    if os.path.exists(db_file):
        os.remove(db_file)
        print(f"Removed existing database: {db_file}")
    
    # Create new database with sample data
    print("Creating new database with comprehensive sample data...")
    db = POSDatabase()
    
    # Count products in each category
    conn = db.get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT c.name, COUNT(p.id) as product_count
        FROM categories c
        LEFT JOIN products p ON c.id = p.category_id
        GROUP BY c.id, c.name
        ORDER BY c.name
    """)
    
    results = cursor.fetchall()
    
    print("\nDatabase populated successfully!")
    print("Categories and product counts:")
    print("-" * 40)
    
    total_products = 0
    for category_name, product_count in results:
        print(f"{category_name:15}: {product_count:2} products")
        total_products += product_count
    
    print("-" * 40)
    print(f"{'Total':15}: {total_products:2} products")
    
    conn.close()
    print(f"\nDatabase file: {db_file}")
    print("You can now run the POS system with: python3 main.py")

if __name__ == "__main__":
    reset_database()
