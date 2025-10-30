import sqlite3
import os
from datetime import datetime

class POSDatabase:
    def __init__(self, db_name="pos_system.db"):
        self.db_name = db_name
        self.init_database()
    
    def get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_name)
    
    def init_database(self):
        """Initialize database with required tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Create categories table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create products table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category_id INTEGER,
                price REAL NOT NULL,
                stock_quantity INTEGER DEFAULT 0,
                barcode TEXT UNIQUE,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (category_id) REFERENCES categories (id)
            )
        ''')
        
        # Create orders table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                total_amount REAL NOT NULL,
                tax_amount REAL DEFAULT 0,
                discount_amount REAL DEFAULT 0,
                status TEXT DEFAULT 'completed',
                payment_method TEXT DEFAULT 'cash',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create order_lines table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS order_lines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                line_total REAL NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders (id),
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
        ''')
        
        conn.commit()
        conn.close()
        
        # Insert sample data if tables are empty
        self.insert_sample_data()
    
    def insert_sample_data(self):
        """Insert sample data for testing"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Check if categories table is empty
        cursor.execute("SELECT COUNT(*) FROM categories")
        if cursor.fetchone()[0] == 0:
            # Insert sample categories
            categories = [
                ("Beverages", "Drinks and beverages"),
                ("Snacks", "Snacks and light food"),
                ("Electronics", "Electronic items"),
                ("Stationery", "Office and school supplies"),
                ("Food", "Food items and ingredients"),
                ("Clothing", "Apparel and accessories"),
                ("Books", "Books and literature"),
                ("Health", "Health and wellness products"),
                ("Sports", "Sports equipment and gear")
            ]
            cursor.executemany("INSERT INTO categories (name, description) VALUES (?, ?)", categories)
            
            # Insert comprehensive sample products
            products = [
                # Beverages (category_id = 1)
                ("Coca Cola", 1, 2.50, 50, "12345", "500ml Coca Cola bottle"),
                ("Pepsi", 1, 2.30, 45, "12346", "500ml Pepsi bottle"),
                ("Orange Juice", 1, 3.99, 30, "12400", "Fresh orange juice 1L"),
                ("Apple Juice", 1, 3.75, 25, "12401", "Pure apple juice 1L"),
                ("Mineral Water", 1, 1.50, 100, "12402", "500ml mineral water"),
                ("Green Tea", 1, 4.25, 20, "12403", "Premium green tea bottle"),
                ("Coffee", 1, 5.50, 35, "12404", "Cold brew coffee 500ml"),
                ("Energy Drink", 1, 3.25, 40, "12405", "Energy drink 250ml"),
                
                # Snacks (category_id = 2)
                ("Potato Chips", 2, 3.99, 30, "12347", "Crispy potato chips"),
                ("Chocolate Bar", 2, 1.99, 25, "12348", "Milk chocolate bar"),
                ("Cookies", 2, 4.50, 20, "12410", "Chocolate chip cookies pack"),
                ("Peanuts", 2, 2.75, 35, "12411", "Roasted peanuts 150g"),
                ("Crackers", 2, 3.25, 28, "12412", "Wheat crackers pack"),
                ("Popcorn", 2, 2.99, 22, "12413", "Butter popcorn bag"),
                ("Granola Bar", 2, 1.75, 50, "12414", "Oats and honey granola bar"),
                ("Pretzels", 2, 3.50, 18, "12415", "Salted pretzels pack"),
                
                # Electronics (category_id = 3)
                ("USB Cable", 3, 15.99, 20, "12349", "USB-C charging cable"),
                ("Wireless Mouse", 3, 29.99, 15, "12420", "Bluetooth wireless mouse"),
                ("Phone Charger", 3, 25.50, 12, "12421", "Fast charging adapter"),
                ("Bluetooth Speaker", 3, 45.99, 8, "12422", "Portable Bluetooth speaker"),
                ("Power Bank", 3, 35.75, 10, "12423", "10000mAh power bank"),
                ("Earphones", 3, 19.99, 25, "12424", "Wired earphones with mic"),
                ("Memory Card", 3, 22.50, 18, "12425", "64GB microSD card"),
                ("Phone Case", 3, 12.99, 30, "12426", "Protective phone case"),
                
                # Stationery (category_id = 4)
                ("Notebook", 4, 5.99, 15, "12350", "A4 spiral notebook"),
                ("Pen Set", 4, 8.99, 12, "12351", "Blue ballpoint pen set"),
                ("Pencils", 4, 3.50, 40, "12430", "HB pencils pack of 12"),
                ("Highlighters", 4, 6.25, 20, "12431", "Fluorescent highlighter set"),
                ("Sticky Notes", 4, 2.99, 35, "12432", "Colorful sticky notes pack"),
                ("Ruler", 4, 1.75, 25, "12433", "30cm plastic ruler"),
                ("Eraser", 4, 0.99, 50, "12434", "White eraser"),
                ("Stapler", 4, 12.50, 8, "12435", "Desktop stapler with staples"),
                
                # Food (category_id = 5)
                ("Instant Noodles", 5, 1.25, 60, "12440", "Chicken flavor instant noodles"),
                ("Canned Soup", 5, 2.99, 25, "12441", "Tomato soup 400ml can"),
                ("Bread", 5, 2.50, 20, "12442", "Whole wheat bread loaf"),
                ("Milk", 5, 3.75, 30, "12443", "Fresh milk 1L carton"),
                ("Eggs", 5, 4.99, 15, "12444", "Free-range eggs dozen"),
                ("Cheese", 5, 6.50, 12, "12445", "Cheddar cheese block 200g"),
                ("Yogurt", 5, 1.99, 40, "12446", "Greek yogurt cup"),
                ("Cereal", 5, 5.75, 18, "12447", "Breakfast cereal 500g"),
                
                # Clothing (category_id = 6)
                ("T-Shirt", 6, 19.99, 25, "12450", "Cotton t-shirt size M"),
                ("Jeans", 6, 49.99, 15, "12451", "Blue denim jeans size 32"),
                ("Baseball Cap", 6, 14.99, 20, "12452", "Adjustable baseball cap"),
                ("Socks", 6, 7.99, 35, "12453", "Cotton socks pack of 3"),
                ("Hoodie", 6, 39.99, 12, "12454", "Pullover hoodie size L"),
                ("Scarf", 6, 16.50, 18, "12455", "Wool winter scarf"),
                ("Gloves", 6, 12.99, 22, "12456", "Warm winter gloves"),
                ("Belt", 6, 24.99, 10, "12457", "Leather belt brown"),
                
                # Books (category_id = 7)
                ("Fiction Novel", 7, 12.99, 20, "12460", "Popular fiction paperback"),
                ("Programming Guide", 7, 45.99, 8, "12461", "Python programming handbook"),
                ("Cookbook", 7, 24.99, 12, "12462", "International cuisine cookbook"),
                ("Magazine", 7, 4.99, 30, "12463", "Technology magazine monthly"),
                ("Dictionary", 7, 18.50, 15, "12464", "English dictionary hardcover"),
                ("Travel Guide", 7, 16.99, 10, "12465", "Europe travel guidebook"),
                ("Children's Book", 7, 8.99, 25, "12466", "Illustrated children's story"),
                ("Textbook", 7, 89.99, 5, "12467", "University mathematics textbook"),
                
                # Health (category_id = 8)
                ("Vitamins", 8, 19.99, 20, "12470", "Daily multivitamin tablets"),
                ("Hand Sanitizer", 8, 3.99, 50, "12471", "Antibacterial hand gel 250ml"),
                ("Band-Aids", 8, 4.50, 35, "12472", "Adhesive bandages pack"),
                ("Pain Relief", 8, 8.99, 25, "12473", "Ibuprofen tablets"),
                ("Thermometer", 8, 15.99, 12, "12474", "Digital thermometer"),
                ("First Aid Kit", 8, 24.99, 8, "12475", "Basic first aid kit"),
                ("Protein Powder", 8, 34.99, 15, "12476", "Whey protein powder 1kg"),
                ("Face Masks", 8, 12.99, 40, "12477", "Disposable face masks pack"),
                
                # Sports (category_id = 9)
                ("Tennis Ball", 9, 3.99, 30, "12480", "Professional tennis ball"),
                ("Water Bottle", 9, 9.99, 25, "12481", "Sports water bottle 750ml"),
                ("Yoga Mat", 9, 29.99, 15, "12482", "Non-slip yoga exercise mat"),
                ("Dumbbells", 9, 45.99, 10, "12483", "5kg dumbbells pair"),
                ("Basketball", 9, 24.99, 8, "12484", "Official size basketball"),
                ("Soccer Ball", 9, 19.99, 12, "12485", "FIFA approved soccer ball"),
                ("Tennis Racket", 9, 79.99, 6, "12486", "Professional tennis racket"),
                ("Resistance Bands", 9, 16.99, 20, "12487", "Exercise resistance bands set")
            ]
            cursor.executemany(
                "INSERT INTO products (name, category_id, price, stock_quantity, barcode, description) VALUES (?, ?, ?, ?, ?, ?)", 
                products
            )
        
        conn.commit()
        conn.close()

    # Category CRUD operations
    def create_category(self, name, description=""):
        """Create a new category"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO categories (name, description) VALUES (?, ?)",
                (name, description)
            )
            conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            return None
        finally:
            conn.close()
    
    def get_categories(self):
        """Get all categories"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM categories ORDER BY name")
        categories = cursor.fetchall()
        conn.close()
        return categories
    
    def update_category(self, category_id, name, description=""):
        """Update a category"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE categories SET name = ?, description = ? WHERE id = ?",
            (name, description, category_id)
        )
        conn.commit()
        affected_rows = cursor.rowcount
        conn.close()
        return affected_rows > 0
    
    def delete_category(self, category_id):
        """Delete a category"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        conn.commit()
        affected_rows = cursor.rowcount
        conn.close()
        return affected_rows > 0

    # Product CRUD operations
    def create_product(self, name, category_id, price, stock_quantity=0, barcode="", description=""):
        """Create a new product"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO products (name, category_id, price, stock_quantity, barcode, description) VALUES (?, ?, ?, ?, ?, ?)",
                (name, category_id, price, stock_quantity, barcode, description)
            )
            conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            return None
        finally:
            conn.close()
    
    def get_products(self):
        """Get all products with category names"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT p.*, c.name as category_name 
            FROM products p 
            LEFT JOIN categories c ON p.category_id = c.id 
            ORDER BY p.name
        ''')
        products = cursor.fetchall()
        conn.close()
        return products
    
    def get_products_by_category(self, category_id):
        """Get products by category"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM products WHERE category_id = ? ORDER BY name",
            (category_id,)
        )
        products = cursor.fetchall()
        conn.close()
        return products
    
    def update_product(self, product_id, name, category_id, price, stock_quantity, barcode="", description=""):
        """Update a product"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE products SET name = ?, category_id = ?, price = ?, stock_quantity = ?, barcode = ?, description = ? WHERE id = ?",
            (name, category_id, price, stock_quantity, barcode, description, product_id)
        )
        conn.commit()
        affected_rows = cursor.rowcount
        conn.close()
        return affected_rows > 0
    
    def delete_product(self, product_id):
        """Delete a product"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
        conn.commit()
        affected_rows = cursor.rowcount
        conn.close()
        return affected_rows > 0

    # Order operations
    def create_order(self, total_amount, tax_amount=0, discount_amount=0, payment_method="cash"):
        """Create a new order"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO orders (total_amount, tax_amount, discount_amount, payment_method) VALUES (?, ?, ?, ?)",
            (total_amount, tax_amount, discount_amount, payment_method)
        )
        conn.commit()
        order_id = cursor.lastrowid
        conn.close()
        return order_id
    
    def create_order_line(self, order_id, product_id, quantity, unit_price):
        """Create an order line"""
        line_total = quantity * unit_price
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO order_lines (order_id, product_id, quantity, unit_price, line_total) VALUES (?, ?, ?, ?, ?)",
            (order_id, product_id, quantity, unit_price, line_total)
        )
        conn.commit()
        conn.close()
        return cursor.lastrowid
    
    def get_orders(self, limit=50):
        """Get recent orders"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM orders ORDER BY created_at DESC LIMIT ?",
            (limit,)
        )
        orders = cursor.fetchall()
        conn.close()
        return orders
    
    def get_order_lines(self, order_id):
        """Get order lines for a specific order"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT ol.*, p.name as product_name 
            FROM order_lines ol 
            JOIN products p ON ol.product_id = p.id 
            WHERE ol.order_id = ?
        ''', (order_id,))
        lines = cursor.fetchall()
        conn.close()
        return lines
    
    def update_product_stock(self, product_id, quantity_sold):
        """Update product stock after sale"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE products SET stock_quantity = stock_quantity - ? WHERE id = ? AND stock_quantity >= ?",
            (quantity_sold, product_id, quantity_sold)
        )
        conn.commit()
        affected_rows = cursor.rowcount
        conn.close()
        return affected_rows > 0
    
    def get_orders_by_date(self, date_str):
        """Get orders for a specific date"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM orders WHERE DATE(created_at) = ? ORDER BY created_at DESC",
            (date_str,)
        )
        orders = cursor.fetchall()
        conn.close()
        return orders
    
    def get_order_by_id(self, order_id):
        """Get a specific order by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
        order = cursor.fetchone()
        conn.close()
        return order
    
    def get_sales_summary(self, start_date=None, end_date=None):
        """Get sales summary for a date range"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if start_date and end_date:
            cursor.execute(
                "SELECT COUNT(*) as order_count, SUM(total_amount) as total_sales, AVG(total_amount) as avg_order FROM orders WHERE DATE(created_at) BETWEEN ? AND ?",
                (start_date, end_date)
            )
        else:
            cursor.execute(
                "SELECT COUNT(*) as order_count, SUM(total_amount) as total_sales, AVG(total_amount) as avg_order FROM orders"
            )
        
        result = cursor.fetchone()
        conn.close()
        return result