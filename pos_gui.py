import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from database import POSDatabase
import threading

class POSMainWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("POS System")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # Initialize database
        self.db = POSDatabase()
        
        # Current order items
        self.cart_items = []
        
        self.setup_gui()
        self.load_data()
    
    def setup_gui(self):
        """Setup the main GUI layout"""
        # Setup menu bar
        self.setup_menu_bar()
        
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights for 2 columns
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)  # Products column - expandable
        main_frame.columnconfigure(1, weight=0)  # Order column - fixed width
        main_frame.rowconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Point of Sale System", font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Left side - Products with tabbed categories
        self.setup_products_section(main_frame)
        
        # Right side - Order Summary
        self.setup_order_section(main_frame)
    
    def setup_menu_bar(self):
        """Setup the menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Product Menu
        product_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Product", menu=product_menu)
        product_menu.add_command(label="Manage Products", command=self.manage_products)
        product_menu.add_separator()
        product_menu.add_command(label="Manage Categories", command=self.manage_categories)
        
        # Order Menu
        order_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Order", menu=order_menu)
        order_menu.add_command(label="View Orders", command=self.view_orders)
        order_menu.add_command(label="Order Details", command=self.view_order_details)
        order_menu.add_separator()
        order_menu.add_command(label="Today's Sales", command=self.view_todays_sales)
        order_menu.add_command(label="Sales Report", command=self.view_sales_report)
        
        # Help Menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
    
    def setup_categories_section(self, parent):
        """Setup the categories section on the left"""
        # Category frame
        category_frame = ttk.LabelFrame(parent, padding="10")
        category_frame.grid(row=1, column=0, sticky=(tk.W, tk.N, tk.S), padx=(0, 10))
        category_frame.columnconfigure(0, weight=1)
        category_frame.rowconfigure(0, weight=1)
        
        # Simple frame for category buttons (no scrolling, shows all categories)
        self.category_frame = ttk.Frame(category_frame)
        self.category_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        # Initialize category variables
        self.selected_category = "All Categories"
        self.category_buttons = []

    def setup_products_section(self, parent):
        """Setup the products section with tabbed categories on the left"""
        # Products frame
        products_frame = ttk.LabelFrame(parent, text="Products", padding="10")
        products_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        products_frame.columnconfigure(0, weight=1)
        products_frame.rowconfigure(0, weight=1)
        
        # Create notebook for category tabs with vertical orientation
        style = ttk.Style()
        # Configure vertical tabs with spacing between them
        style.configure('lefttab.TNotebook', 
                       tabposition='wn',
                       background='#404040',  # Dark background to show gaps
                       borderwidth=0)
        style.configure('lefttab.TNotebook.Tab', 
                       padding=[12, 12],
                       background='#505050',
                       foreground='white')
        style.map('lefttab.TNotebook.Tab',
                 background=[('selected', '#606060')])
        
        self.category_notebook = ttk.Notebook(products_frame, style='lefttab.TNotebook')
        self.category_notebook.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Initialize category variables
        self.selected_category = "All Categories"
        self.category_tabs = {}
        
        # Load categories and create tabs
        self.load_category_tabs()

    def setup_order_section(self, parent):
        """Setup the order section on the right"""
        # Order frame
        order_frame = ttk.LabelFrame(parent, text="Current Order", padding="10")
        order_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        order_frame.columnconfigure(0, weight=1)
        order_frame.rowconfigure(0, weight=1)        # Cart items
        self.cart_tree = ttk.Treeview(order_frame, columns=("Product", "Qty", "Price", "Total"), show="headings", height=10)
        self.cart_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # Configure cart columns
        self.cart_tree.heading("Product", text="Product")
        self.cart_tree.heading("Qty", text="Qty")
        self.cart_tree.heading("Price", text="Price")
        self.cart_tree.heading("Total", text="Total")
        
        self.cart_tree.column("Product", width=200)
        self.cart_tree.column("Qty", width=60)
        self.cart_tree.column("Price", width=80)
        self.cart_tree.column("Total", width=80)
        
        # Cart scrollbar
        cart_scrollbar = ttk.Scrollbar(order_frame, orient=tk.VERTICAL, command=self.cart_tree.yview)
        cart_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.cart_tree.configure(yscrollcommand=cart_scrollbar.set)
        
        # Order summary
        summary_frame = ttk.Frame(order_frame)
        summary_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        summary_frame.columnconfigure(1, weight=1)
        
        # Subtotal
        ttk.Label(summary_frame, text="Subtotal:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=tk.W, pady=2)
        self.subtotal_var = tk.StringVar(value="$0.00")
        ttk.Label(summary_frame, textvariable=self.subtotal_var, font=("Arial", 10)).grid(row=0, column=1, sticky=tk.E, pady=2)
        
        # Tax
        ttk.Label(summary_frame, text="Tax (10%):", font=("Arial", 10, "bold")).grid(row=1, column=0, sticky=tk.W, pady=2)
        self.tax_var = tk.StringVar(value="$0.00")
        ttk.Label(summary_frame, textvariable=self.tax_var, font=("Arial", 10)).grid(row=1, column=1, sticky=tk.E, pady=2)
        
        # Total
        ttk.Label(summary_frame, text="Total:", font=("Arial", 12, "bold")).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.total_var = tk.StringVar(value="$0.00")
        ttk.Label(summary_frame, textvariable=self.total_var, font=("Arial", 12, "bold")).grid(row=2, column=1, sticky=tk.E, pady=5)
        
        # Order buttons
        button_frame = ttk.Frame(order_frame)
        button_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(20, 0))

        ttk.Button(button_frame, text="Clear Cart", command=self.clear_cart).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="Process Order", command=self.process_order, style="Accent.TButton").pack(side=tk.RIGHT)
        
        # Bind cart interactions
        self.cart_tree.bind("<Button-1>", self.on_cart_click)
        self.cart_tree.bind("<Double-1>", self.edit_cart_quantity)
    
    def load_data(self):
        """Load initial data"""
        self.load_categories()
        self.load_products()
    
    def load_categories(self):
        """Load categories as tabs - compatibility method"""
        # This method now redirects to the tab loading system
        if hasattr(self, 'category_notebook'):
            self.load_category_tabs()
        else:
            # Keep the category_buttons list for compatibility
            self.category_buttons = []
    
    def create_category_button(self, category_name, icon, position):
        """Create a category button with icon - no longer used with tab interface"""
        # This method is kept for compatibility but does nothing with tab interface
        pass

    def load_category_tabs(self):
        """Load categories as tabs with product lists"""
        # Clear existing tabs
        for tab_id in self.category_notebook.tabs():
            self.category_notebook.forget(tab_id)
        self.category_tabs.clear()
        
        # Category icons
        category_icons = {
            "All Categories": "🍿",
            "Beverages": "🥤",
            "Snacks": "🍿", 
            "Electronics": "📱",
            "Stationery": "📝",
            "Food": "🍔",
            "Clothing": "👕",
            "Books": "📚",
            "Health": "💊",
            "Sports": "⚽"
        }
        
        # Create "All Categories" tab first
        self.create_category_tab("All Categories", category_icons.get("All Categories", "📦"))
        
        # Create tabs for each category
        categories = self.db.get_categories()
        for category in categories:
            category_name = category[1]
            icon = category_icons.get(category_name, "📦")
            self.create_category_tab(category_name, icon)
    
    def create_category_tab(self, category_name, icon):
        """Create a tab for a category with its product list"""
        # Create frame for this tab
        tab_frame = ttk.Frame(self.category_notebook)
        tab_frame.columnconfigure(0, weight=1)
        tab_frame.rowconfigure(0, weight=1)
        
        # Create treeview for products in this category
        products_tree = ttk.Treeview(tab_frame, columns=("ID", "Name", "Price"), show="headings", height=15)
        products_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        
        # Configure columns
        products_tree.heading("ID", text="ID")
        products_tree.heading("Name", text="Product Name")
        products_tree.heading("Price", text="Price")
        
        products_tree.column("ID", width=50)
        products_tree.column("Name", width=300)
        products_tree.column("Price", width=100, anchor='e')  # Right align price
        
        # Configure alternating row colors
        products_tree.tag_configure('oddrow')
        products_tree.tag_configure('evenrow')
        
        # Scrollbar for products
        scrollbar = ttk.Scrollbar(tab_frame, orient=tk.VERTICAL, command=products_tree.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        products_tree.configure(yscrollcommand=scrollbar.set)
        
        # Double-click to add to cart
        products_tree.bind("<Double-1>", lambda event: self.add_to_cart_from_tab(event, products_tree))
        
        # Add tab to notebook
        tab_text = f"{icon} {category_name}"
        self.category_notebook.add(tab_frame, text=tab_text)
        
        # Store reference to the tree
        self.category_tabs[category_name] = products_tree
        
        # Load products for this category
        self.load_products_for_category(category_name, products_tree)

    def load_products_for_category(self, category_name, products_tree):
        """Load products for a specific category into the tree"""
        # Clear existing items
        for item in products_tree.get_children():
            products_tree.delete(item)
        
        # Get products from database
        products = self.db.get_products()
        
        # Filter products by category
        if category_name == "All Categories":
            filtered_products = products
        else:
            filtered_products = [p for p in products if p[8] == category_name]  # p[8] is category_name
        
        # Insert products into tree with alternating row colors
        for index, product in enumerate(filtered_products):
            # Ensure price is a float before formatting
            try:
                price = float(product[3]) if product[3] is not None else 0.0
            except (ValueError, TypeError):
                price = 0.0
            
            # Determine row tag for alternating colors
            row_tag = 'evenrow' if index % 2 == 0 else 'oddrow'
                
            products_tree.insert("", "end", values=(
                product[0],  # ID
                product[1],  # Name
                f"${price:.2f}"  # Price
            ), tags=(row_tag,))
    
    def add_to_cart_from_tab(self, event, products_tree):
        """Add selected product to cart from tab view"""
        selection = products_tree.selection()
        if not selection:
            return
        
        item = products_tree.item(selection[0])
        product_id = item['values'][0]
        product_name = item['values'][1]
        price = float(item['values'][2].replace('$', ''))
        
        # Get the full product details from database
        products = self.db.get_products()
        product = next((p for p in products if p[0] == product_id), None)
        
        if not product:
            messagebox.showerror("Error", "Product not found!")
            return
        
        stock = product[4]
        
        if stock <= 0:
            messagebox.showwarning("Out of Stock", f"{product_name} is out of stock!")
            return
        
        # Check if product already in cart
        for i, cart_item in enumerate(self.cart_items):
            if cart_item['id'] == product_id:
                # Increase quantity
                if cart_item['quantity'] < stock:
                    self.cart_items[i]['quantity'] += 1
                    self.cart_items[i]['total'] = self.cart_items[i]['quantity'] * price
                else:
                    messagebox.showwarning("Insufficient Stock", f"Only {stock} units available!")
                break
        else:
            # Add new item to cart
            self.cart_items.append({
                'id': product_id,
                'name': product_name,
                'price': price,
                'quantity': 1,
                'total': price
            })
        
        self.update_cart_display()
        self.update_totals()

    def select_category(self, category_name):
        """Select a category and filter products - now handled by tabs"""
        self.selected_category = category_name
        # Note: Tab selection automatically handles category filtering
        # No need to update buttons or filter products manually
    
    def update_category_buttons(self):
        """Update the visual state of category buttons - not needed with tabs"""
        # This method is kept for compatibility but does nothing with tab interface
        pass
    
    def load_products(self):
        """Load products into all category tabs"""
        # If we have the tab system, reload all tabs
        if hasattr(self, 'category_notebook') and hasattr(self, 'category_tabs'):
            # Reload each tab's products
            for category_name, products_tree in self.category_tabs.items():
                self.load_products_for_category(category_name, products_tree)
        # If no tab system exists yet, do nothing (compatibility)
        # This prevents errors during initialization
    
    def filter_products(self, event=None):
        """Filter products by selected category"""
        self.load_products()
    
    def add_to_cart(self, event=None):
        """Add double-clicked product to cart - compatibility method for tab interface"""
        # This method is kept for compatibility but doesn't work with tab interface
        # Products should be added using double-click on individual category tabs
        # Each tab has its own add_to_cart_from_tab method
        pass
    
    def add_selected_to_cart(self):
        """Add selected product to cart"""
        self.add_to_cart()
    
    def remove_from_cart(self):
        """Remove selected item from cart"""
        selection = self.cart_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an item to remove from cart.")
            return
        
        item_index = self.cart_tree.index(selection[0])
        del self.cart_items[item_index]
        self.update_cart_display()
    
    def clear_cart(self):
        """Clear all items from cart"""
        if self.cart_items and messagebox.askyesno("Clear Cart", "Are you sure you want to clear the cart?"):
            self.cart_items.clear()
            self.update_cart_display()
    
    def edit_cart_quantity(self, event=None):
        """Edit quantity of cart item"""
        selection = self.cart_tree.selection()
        if not selection:
            return
        
        item_index = self.cart_tree.index(selection[0])
        cart_item = self.cart_items[item_index]
        
        # Use custom quantity dialog instead of simpledialog
        new_qty = self.show_quantity_dialog(cart_item['name'], cart_item['quantity'])
        
        if new_qty and new_qty > 0:
            self.cart_items[item_index]['quantity'] = new_qty
            self.cart_items[item_index]['total'] = new_qty * cart_item['price']
            self.update_cart_display()
    
    def on_cart_click(self, event):
        """Handle click events on cart tree to determine column clicked"""
        # Get the item and column that was clicked
        item = self.cart_tree.identify('item', event.x, event.y)
        column = self.cart_tree.identify('column', event.x, event.y)
        
        if not item:
            return
        
        # Get the item index in the cart
        try:
            item_index = self.cart_tree.index(item)
            cart_item = self.cart_items[item_index]
        except (IndexError, ValueError):
            return
        
        # Column #1 is Product name - remove item
        if column == '#1':
            if messagebox.askyesno("Remove Item", f"Remove '{cart_item['name']}' from cart?"):
                del self.cart_items[item_index]
                self.update_cart_display()
        
        # Column #2 is Quantity - edit quantity
        elif column == '#2':
            new_qty = self.show_quantity_dialog(cart_item['name'], cart_item['quantity'])
            
            if new_qty and new_qty > 0:
                self.cart_items[item_index]['quantity'] = new_qty
                self.cart_items[item_index]['total'] = new_qty * cart_item['price']
                self.update_cart_display()
    
    def show_quantity_dialog(self, product_name, current_qty):
        """Show custom quantity dialog that works properly"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Quantity")
        dialog.geometry("350x180")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)
        
        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (350 // 2)
        y = (dialog.winfo_screenheight() // 2) - (180 // 2)
        dialog.geometry(f"350x180+{x}+{y}")
        
        result = [None]  # Use list to store result (mutable)
        
        # Main frame
        main_frame = ttk.Frame(dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Label
        label = ttk.Label(main_frame, text=f"Enter new quantity for:\n{product_name}", font=("Arial", 10))
        label.pack(pady=(0, 15))
        
        # Entry frame
        entry_frame = ttk.Frame(main_frame)
        entry_frame.pack(pady=(0, 20))
        
        ttk.Label(entry_frame, text="Quantity:").pack(side=tk.LEFT, padx=(0, 10))
        
        quantity_var = tk.StringVar(value=str(current_qty))
        entry = ttk.Entry(entry_frame, textvariable=quantity_var, width=10, font=("Arial", 12))
        entry.pack(side=tk.LEFT)
        entry.select_range(0, tk.END)
        entry.focus_set()
        
        # Button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack()
        
        def on_ok():
            try:
                qty = int(quantity_var.get().strip())
                if qty > 0:
                    result[0] = qty
                    dialog.destroy()
                else:
                    messagebox.showerror("Invalid Input", "Quantity must be greater than 0", parent=dialog)
            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter a valid number", parent=dialog)
        
        def on_cancel():
            dialog.destroy()
        
        def on_enter(event):
            on_ok()
        
        # Bind Enter key to OK
        entry.bind('<Return>', on_enter)
        dialog.bind('<Return>', on_enter)
        
        # Bind Escape key to Cancel
        dialog.bind('<Escape>', lambda e: on_cancel())
        
        ttk.Button(button_frame, text="OK", command=on_ok).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Cancel", command=on_cancel).pack(side=tk.LEFT)
        
        # Wait for dialog to close
        dialog.wait_window()
        
        return result[0]
    
    def update_cart_display(self):
        """Update cart display and totals"""
        # Clear cart tree
        for item in self.cart_tree.get_children():
            self.cart_tree.delete(item)
        
        # Add cart items
        subtotal = 0
        for cart_item in self.cart_items:
            self.cart_tree.insert("", tk.END, values=(
                cart_item['name'],
                cart_item['quantity'],
                f"${cart_item['price']:.2f}",
                f"${cart_item['total']:.2f}"
            ))
            subtotal += cart_item['total']
        
        # Update totals
        tax = subtotal * 0.10  # 10% tax
        total = subtotal + tax
        
        self.subtotal_var.set(f"${subtotal:.2f}")
        self.tax_var.set(f"${tax:.2f}")
        self.total_var.set(f"${total:.2f}")
    
    def process_order(self):
        """Process the current order"""
        if not self.cart_items:
            messagebox.showwarning("Empty Cart", "Please add items to cart before processing order.")
            return
        
        # Calculate totals
        subtotal = sum(item['total'] for item in self.cart_items)
        tax = subtotal * 0.10
        total = subtotal + tax
        
        # Create order
        order_id = self.db.create_order(total, tax)
        
        if order_id:
            # Create order lines
            for item in self.cart_items:
                self.db.create_order_line(order_id, item['id'], item['quantity'], item['price'])
                # Update stock
                self.db.update_product_stock(item['id'], item['quantity'])
            
            messagebox.showinfo("Order Processed", f"Order #{order_id} processed successfully!\nTotal: ${total:.2f}")
            
            # Clear cart and refresh products
            self.cart_items.clear()
            self.update_cart_display()
            self.load_products()
        else:
            messagebox.showerror("Error", "Failed to process order. Please try again.")
    
    def add_product(self):
        """Open add product dialog"""
        ProductDialog(self.root, self.db, callback=self.load_products)
    
    def edit_product(self):
        """Edit selected product - now managed through Product Management dialog"""
        # With tab interface, product editing is done through the management dialog
        self.manage_products()
    
    def delete_product(self):
        """Delete selected product - now managed through Product Management dialog"""
        # With tab interface, product deletion is done through the management dialog
        self.manage_products()
    
    def manage_products(self):
        """Open product management dialog"""
        ProductManagementDialog(self.root, self.db, callback=self.load_products)
    
    def manage_categories(self):
        """Open category management dialog"""
        CategoryDialog(self.root, self.db, callback=lambda: (self.load_categories(), self.load_products()))
    
    def view_all_products(self):
        """Reset filter to show all products"""
        self.select_category("All Categories")
    
    def view_orders(self):
        """Open order history dialog"""
        OrderHistoryDialog(self.root, self.db)
    
    def view_order_details(self):
        """Open order details dialog"""
        order_id = simpledialog.askinteger("Order Details", "Enter Order ID:")
        if order_id:
            OrderDetailsDialog(self.root, self.db, order_id)
    
    def view_todays_sales(self):
        """Show today's sales summary"""
        from datetime import date
        today = date.today().strftime('%Y-%m-%d')
        orders = self.db.get_orders_by_date(today)
        
        if not orders:
            messagebox.showinfo("Today's Sales", "No sales recorded for today.")
            return
        
        total_sales = sum(order[2] for order in orders)  # order[2] is total_amount
        order_count = len(orders)
        
        message = f"Today's Sales Summary:\n\n"
        message += f"Number of Orders: {order_count}\n"
        message += f"Total Sales: ${total_sales:.2f}\n"
        message += f"Average Order Value: ${total_sales/order_count:.2f}"
        
        messagebox.showinfo("Today's Sales", message)
    
    def view_sales_report(self):
        """Open sales report dialog"""
        SalesReportDialog(self.root, self.db)
    
    def show_about(self):
        """Show about dialog"""
        messagebox.showinfo("About POS System", 
                          "Point of Sale System v1.0\n\n"
                          "A simple POS system built with Python and Tkinter\n"
                          "Features: Product management, Order processing, Sales reporting\n\n"
                          "Created with Python, Tkinter, and SQLite")


class ProductDialog:
    def __init__(self, parent, db, product_id=None, callback=None):
        self.db = db
        self.product_id = product_id
        self.callback = callback
        
        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Add Product" if product_id is None else "Edit Product")
        self.dialog.geometry("400x300")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.setup_form()
        
        if product_id:
            self.load_product_data()
    
    def setup_form(self):
        """Setup the product form"""
        frame = ttk.Frame(self.dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Name
        ttk.Label(frame, text="Product Name:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.name_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.name_var, width=30).grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5)
        
        # Category
        ttk.Label(frame, text="Category:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(frame, textvariable=self.category_var, state="readonly", width=27)
        self.category_combo.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)
        
        # Load categories
        categories = self.db.get_categories()
        self.category_combo['values'] = [f"{cat[0]} - {cat[1]}" for cat in categories]
        
        # Price
        ttk.Label(frame, text="Price:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.price_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.price_var, width=30).grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5)
        
        # Stock
        ttk.Label(frame, text="Stock Quantity:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.stock_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.stock_var, width=30).grid(row=3, column=1, sticky=(tk.W, tk.E), pady=5)
        
        # Barcode
        ttk.Label(frame, text="Barcode:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.barcode_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.barcode_var, width=30).grid(row=4, column=1, sticky=(tk.W, tk.E), pady=5)
        
        # Description
        ttk.Label(frame, text="Description:").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.description_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.description_var, width=30).grid(row=5, column=1, sticky=(tk.W, tk.E), pady=5)
        
        # Buttons
        button_frame = ttk.Frame(frame)
        button_frame.grid(row=6, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Save", command=self.save_product).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=self.dialog.destroy).pack(side=tk.LEFT, padx=5)
        
        frame.columnconfigure(1, weight=1)
    
    def load_product_data(self):
        """Load existing product data"""
        products = self.db.get_products()
        product = next((p for p in products if p[0] == self.product_id), None)
        
        if product:
            self.name_var.set(product[1])
            
            # Set category
            categories = self.db.get_categories()
            for cat in categories:
                if cat[0] == product[2]:
                    self.category_combo.set(f"{cat[0]} - {cat[1]}")
                    break
            
            self.price_var.set(str(product[3]))
            self.stock_var.set(str(product[4]))
            self.barcode_var.set(product[5] or "")
            self.description_var.set(product[6] or "")
    
    def save_product(self):
        """Save the product"""
        try:
            name = self.name_var.get().strip()
            category_text = self.category_var.get()
            price = float(self.price_var.get())
            stock = int(self.stock_var.get())
            barcode = self.barcode_var.get().strip()
            description = self.description_var.get().strip()
            
            if not name:
                messagebox.showerror("Error", "Product name is required!")
                return
            
            if not category_text:
                messagebox.showerror("Error", "Please select a category!")
                return
            
            category_id = int(category_text.split(" - ")[0])
            
            if self.product_id:
                # Update existing product
                success = self.db.update_product(self.product_id, name, category_id, price, stock, barcode, description)
                message = "Product updated successfully!" if success else "Failed to update product!"
            else:
                # Create new product
                product_id = self.db.create_product(name, category_id, price, stock, barcode, description)
                success = product_id is not None
                message = "Product created successfully!" if success else "Failed to create product!"
            
            if success:
                messagebox.showinfo("Success", message)
                if self.callback:
                    self.callback()
                self.dialog.destroy()
            else:
                messagebox.showerror("Error", message)
                
        except ValueError:
            messagebox.showerror("Error", "Please enter valid price and stock values!")


class CategoryDialog:
    def __init__(self, parent, db, callback=None):
        self.db = db
        self.callback = callback
        
        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Manage Categories")
        self.dialog.geometry("500x400")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.setup_dialog()
        self.load_categories()
    
    def setup_dialog(self):
        """Setup category management dialog"""
        frame = ttk.Frame(self.dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Categories list
        self.categories_tree = ttk.Treeview(frame, columns=("ID", "Name", "Description"), show="headings", height=10)
        self.categories_tree.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.categories_tree.heading("ID", text="ID")
        self.categories_tree.heading("Name", text="Name")
        self.categories_tree.heading("Description", text="Description")
        
        self.categories_tree.column("ID", width=50)
        self.categories_tree.column("Name", width=150)
        self.categories_tree.column("Description", width=250)
        
        # Form
        form_frame = ttk.Frame(frame)
        form_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(form_frame, text="Name:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.name_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.name_var, width=20).grid(row=0, column=1, padx=(0, 10))
        
        ttk.Label(form_frame, text="Description:").grid(row=0, column=2, sticky=tk.W, padx=(0, 10))
        self.description_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.description_var, width=30).grid(row=0, column=3)
        
        # Buttons
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(button_frame, text="Add", command=self.add_category).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Update", command=self.update_category).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Delete", command=self.delete_category).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Close", command=self.dialog.destroy).pack(side=tk.RIGHT, padx=5)
        
        # Bind selection
        self.categories_tree.bind('<<TreeviewSelect>>', self.on_category_select)
    
    def load_categories(self):
        """Load categories into tree"""
        for item in self.categories_tree.get_children():
            self.categories_tree.delete(item)
        
        categories = self.db.get_categories()
        for category in categories:
            self.categories_tree.insert("", tk.END, values=category[:3])
    
    def on_category_select(self, event):
        """Handle category selection"""
        selection = self.categories_tree.selection()
        if selection:
            item = self.categories_tree.item(selection[0])
            values = item['values']
            self.name_var.set(values[1])
            self.description_var.set(values[2])
    
    def add_category(self):
        """Add new category"""
        name = self.name_var.get().strip()
        description = self.description_var.get().strip()
        
        if not name:
            messagebox.showerror("Error", "Category name is required!")
            return
        
        category_id = self.db.create_category(name, description)
        if category_id:
            messagebox.showinfo("Success", "Category added successfully!")
            self.load_categories()
            self.clear_form()
            if self.callback:
                self.callback()
        else:
            messagebox.showerror("Error", "Failed to add category. Name might already exist.")
    
    def update_category(self):
        """Update selected category"""
        selection = self.categories_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a category to update.")
            return
        
        item = self.categories_tree.item(selection[0])
        category_id = item['values'][0]
        name = self.name_var.get().strip()
        description = self.description_var.get().strip()
        
        if not name:
            messagebox.showerror("Error", "Category name is required!")
            return
        
        if self.db.update_category(category_id, name, description):
            messagebox.showinfo("Success", "Category updated successfully!")
            self.load_categories()
            self.clear_form()
            if self.callback:
                self.callback()
        else:
            messagebox.showerror("Error", "Failed to update category.")
    
    def delete_category(self):
        """Delete selected category"""
        selection = self.categories_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a category to delete.")
            return
        
        item = self.categories_tree.item(selection[0])
        category_id = item['values'][0]
        category_name = item['values'][1]
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{category_name}'?"):
            if self.db.delete_category(category_id):
                messagebox.showinfo("Success", "Category deleted successfully!")
                self.load_categories()
                self.clear_form()
                if self.callback:
                    self.callback()
            else:
                messagebox.showerror("Error", "Failed to delete category.")
    
    def clear_form(self):
        """Clear form fields"""
        self.name_var.set("")
        self.description_var.set("")


class ProductManagementDialog:
    def __init__(self, parent, db, callback=None):
        self.db = db
        self.callback = callback
        
        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Manage Products")
        self.dialog.geometry("800x600")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.setup_dialog()
        self.load_products()
    
    def setup_dialog(self):
        """Setup product management dialog"""
        frame = ttk.Frame(self.dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Products list
        self.products_tree = ttk.Treeview(frame, columns=("ID", "Name", "Category", "Price", "Stock", "Barcode"), show="headings", height=15)
        self.products_tree.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.products_tree.heading("ID", text="ID")
        self.products_tree.heading("Name", text="Product Name")
        self.products_tree.heading("Category", text="Category")
        self.products_tree.heading("Price", text="Price")
        self.products_tree.heading("Stock", text="Stock")
        self.products_tree.heading("Barcode", text="Barcode")
        
        self.products_tree.column("ID", width=50)
        self.products_tree.column("Name", width=200)
        self.products_tree.column("Category", width=120)
        self.products_tree.column("Price", width=80, anchor='e')  # Right align price
        self.products_tree.column("Stock", width=80)
        self.products_tree.column("Barcode", width=100)
        
        # Configure alternating row colors
        self.products_tree.tag_configure('oddrow')
        self.products_tree.tag_configure('evenrow')
        
        # Form for adding/editing products
        form_frame = ttk.LabelFrame(frame, text="Product Details", padding="10")
        form_frame.pack(fill=tk.X, pady=10)
        
        # First row
        row1_frame = ttk.Frame(form_frame)
        row1_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(row1_frame, text="Name:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.name_var = tk.StringVar()
        ttk.Entry(row1_frame, textvariable=self.name_var, width=25).grid(row=0, column=1, padx=(0, 20))
        
        ttk.Label(row1_frame, text="Category:").grid(row=0, column=2, sticky=tk.W, padx=(0, 10))
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(row1_frame, textvariable=self.category_var, state="readonly", width=20)
        self.category_combo.grid(row=0, column=3)
        
        # Second row
        row2_frame = ttk.Frame(form_frame)
        row2_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(row2_frame, text="Price:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.price_var = tk.StringVar()
        ttk.Entry(row2_frame, textvariable=self.price_var, width=15).grid(row=0, column=1, padx=(0, 20))
        
        ttk.Label(row2_frame, text="Stock:").grid(row=0, column=2, sticky=tk.W, padx=(0, 10))
        self.stock_var = tk.StringVar()
        ttk.Entry(row2_frame, textvariable=self.stock_var, width=15).grid(row=0, column=3, padx=(0, 20))
        
        ttk.Label(row2_frame, text="Barcode:").grid(row=0, column=4, sticky=tk.W, padx=(0, 10))
        self.barcode_var = tk.StringVar()
        ttk.Entry(row2_frame, textvariable=self.barcode_var, width=15).grid(row=0, column=5)
        
        # Third row
        row3_frame = ttk.Frame(form_frame)
        row3_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(row3_frame, text="Description:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.description_var = tk.StringVar()
        ttk.Entry(row3_frame, textvariable=self.description_var, width=60).grid(row=0, column=1, sticky=(tk.W, tk.E))
        row3_frame.columnconfigure(1, weight=1)
        
        # Load categories
        categories = self.db.get_categories()
        self.category_combo['values'] = [f"{cat[0]} - {cat[1]}" for cat in categories]
        
        # Buttons
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(button_frame, text="Add", command=self.add_product).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Update", command=self.update_product).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Delete", command=self.delete_product).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear Form", command=self.clear_form).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Refresh", command=self.load_products).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Close", command=self.dialog.destroy).pack(side=tk.RIGHT, padx=5)
        
        # Bind selection
        self.products_tree.bind('<<TreeviewSelect>>', self.on_product_select)
    
    def load_products(self):
        """Load products into tree"""
        for item in self.products_tree.get_children():
            self.products_tree.delete(item)
        
        products = self.db.get_products()
        for index, product in enumerate(products):
            # Determine row tag for alternating colors
            row_tag = 'evenrow' if index % 2 == 0 else 'oddrow'
            
            self.products_tree.insert("", tk.END, values=(
                product[0],  # ID
                product[1],  # Name
                product[8] if len(product) > 8 else "N/A",  # Category name
                f"${product[3]:.2f}",  # Price
                product[4],  # Stock
                product[5] or ""  # Barcode
            ), tags=(row_tag,))
    
    def on_product_select(self, event):
        """Handle product selection"""
        selection = self.products_tree.selection()
        if selection:
            item = self.products_tree.item(selection[0])
            values = item['values']
            
            # Get the full product data
            product_id = values[0]
            products = self.db.get_products()
            product = next((p for p in products if p[0] == product_id), None)
            
            if product:
                self.name_var.set(product[1])
                
                # Set category
                categories = self.db.get_categories()
                for cat in categories:
                    if cat[0] == product[2]:
                        self.category_combo.set(f"{cat[0]} - {cat[1]}")
                        break
                
                self.price_var.set(str(product[3]))
                self.stock_var.set(str(product[4]))
                self.barcode_var.set(product[5] or "")
                self.description_var.set(product[6] or "")
    
    def add_product(self):
        """Add new product"""
        try:
            name = self.name_var.get().strip()
            category_text = self.category_var.get()
            price = float(self.price_var.get()) if self.price_var.get() else 0.0
            stock = int(self.stock_var.get()) if self.stock_var.get() else 0
            barcode = self.barcode_var.get().strip()
            description = self.description_var.get().strip()
            
            if not name:
                messagebox.showerror("Error", "Product name is required!")
                return
            
            if not category_text:
                messagebox.showerror("Error", "Please select a category!")
                return
            
            category_id = int(category_text.split(" - ")[0])
            
            product_id = self.db.create_product(name, category_id, price, stock, barcode, description)
            if product_id:
                messagebox.showinfo("Success", "Product added successfully!")
                self.load_products()
                self.clear_form()
                if self.callback:
                    self.callback()
            else:
                messagebox.showerror("Error", "Failed to add product.")
                
        except ValueError:
            messagebox.showerror("Error", "Please enter valid price and stock values!")
    
    def update_product(self):
        """Update selected product"""
        selection = self.products_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a product to update.")
            return
        
        try:
            item = self.products_tree.item(selection[0])
            product_id = item['values'][0]
            
            name = self.name_var.get().strip()
            category_text = self.category_var.get()
            price = float(self.price_var.get()) if self.price_var.get() else 0.0
            stock = int(self.stock_var.get()) if self.stock_var.get() else 0
            barcode = self.barcode_var.get().strip()
            description = self.description_var.get().strip()
            
            if not name:
                messagebox.showerror("Error", "Product name is required!")
                return
            
            if not category_text:
                messagebox.showerror("Error", "Please select a category!")
                return
            
            category_id = int(category_text.split(" - ")[0])
            
            if self.db.update_product(product_id, name, category_id, price, stock, barcode, description):
                messagebox.showinfo("Success", "Product updated successfully!")
                self.load_products()
                self.clear_form()
                if self.callback:
                    self.callback()
            else:
                messagebox.showerror("Error", "Failed to update product.")
                
        except ValueError:
            messagebox.showerror("Error", "Please enter valid price and stock values!")
    
    def delete_product(self):
        """Delete selected product"""
        selection = self.products_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a product to delete.")
            return
        
        item = self.products_tree.item(selection[0])
        product_id = item['values'][0]
        product_name = item['values'][1]
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{product_name}'?"):
            if self.db.delete_product(product_id):
                messagebox.showinfo("Success", "Product deleted successfully!")
                self.load_products()
                self.clear_form()
                if self.callback:
                    self.callback()
            else:
                messagebox.showerror("Error", "Failed to delete product.")
    
    def clear_form(self):
        """Clear form fields"""
        self.name_var.set("")
        self.category_var.set("")
        self.price_var.set("")
        self.stock_var.set("")
        self.barcode_var.set("")
        self.description_var.set("")


class OrderHistoryDialog:
    def __init__(self, parent, db):
        self.db = db
        
        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Order History")
        self.dialog.geometry("800x600")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.setup_dialog()
        self.load_orders()
    
    def setup_dialog(self):
        """Setup order history dialog"""
        frame = ttk.Frame(self.dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Orders list
        self.orders_tree = ttk.Treeview(frame, columns=("ID", "Total", "Tax", "Status", "Date"), show="headings", height=15)
        self.orders_tree.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.orders_tree.heading("ID", text="Order ID")
        self.orders_tree.heading("Total", text="Total Amount")
        self.orders_tree.heading("Tax", text="Tax")
        self.orders_tree.heading("Status", text="Status")
        self.orders_tree.heading("Date", text="Date")
        
        self.orders_tree.column("ID", width=80)
        self.orders_tree.column("Total", width=100)
        self.orders_tree.column("Tax", width=80)
        self.orders_tree.column("Status", width=100)
        self.orders_tree.column("Date", width=150)
        
        # Buttons
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(button_frame, text="View Details", command=self.view_details).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Refresh", command=self.load_orders).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Close", command=self.dialog.destroy).pack(side=tk.RIGHT, padx=5)
    
    def load_orders(self):
        """Load orders into tree"""
        for item in self.orders_tree.get_children():
            self.orders_tree.delete(item)
        
        orders = self.db.get_orders(100)  # Get last 100 orders
        for order in orders:
            self.orders_tree.insert("", tk.END, values=(
                order[0],  # ID
                f"${order[1]:.2f}",  # Total
                f"${order[2]:.2f}",  # Tax
                order[4],  # Status
                order[6][:19] if len(order[6]) > 19 else order[6]  # Date (truncated)
            ))
    
    def view_details(self):
        """View details of selected order"""
        selection = self.orders_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an order to view details.")
            return
        
        item = self.orders_tree.item(selection[0])
        order_id = item['values'][0]
        OrderDetailsDialog(self.dialog, self.db, order_id)


class OrderDetailsDialog:
    def __init__(self, parent, db, order_id):
        self.db = db
        self.order_id = order_id
        
        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(f"Order Details - #{order_id}")
        self.dialog.geometry("600x500")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.setup_dialog()
        self.load_order_details()
    
    def setup_dialog(self):
        """Setup order details dialog"""
        frame = ttk.Frame(self.dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Order info
        info_frame = ttk.LabelFrame(frame, text="Order Information", padding="10")
        info_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.info_text = tk.Text(info_frame, height=4, width=50)
        self.info_text.pack(fill=tk.X)
        
        # Order items
        items_frame = ttk.LabelFrame(frame, text="Order Items", padding="10")
        items_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.items_tree = ttk.Treeview(items_frame, columns=("Product", "Qty", "Price", "Total"), show="headings", height=10)
        self.items_tree.pack(fill=tk.BOTH, expand=True)
        
        self.items_tree.heading("Product", text="Product")
        self.items_tree.heading("Qty", text="Quantity")
        self.items_tree.heading("Price", text="Unit Price")
        self.items_tree.heading("Total", text="Line Total")
        
        # Close button
        ttk.Button(frame, text="Close", command=self.dialog.destroy).pack(pady=10)
    
    def load_order_details(self):
        """Load order details"""
        # Get order info
        order = self.db.get_order_by_id(self.order_id)
        if not order:
            messagebox.showerror("Error", "Order not found!")
            self.dialog.destroy()
            return
        
        # Display order info
        info_text = f"Order ID: {order[0]}\n"
        info_text += f"Total Amount: ${order[1]:.2f}\n"
        info_text += f"Tax Amount: ${order[2]:.2f}\n"
        info_text += f"Status: {order[4]}\n"
        info_text += f"Date: {order[6]}"
        
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(1.0, info_text)
        self.info_text.config(state=tk.DISABLED)
        
        # Load order items
        order_lines = self.db.get_order_lines(self.order_id)
        for line in order_lines:
            self.items_tree.insert("", tk.END, values=(
                line[7],  # Product name
                line[3],  # Quantity
                f"${line[4]:.2f}",  # Unit price
                f"${line[5]:.2f}"   # Line total
            ))


class SalesReportDialog:
    def __init__(self, parent, db):
        self.db = db
        
        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Sales Report")
        self.dialog.geometry("500x400")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.setup_dialog()
        self.load_report()
    
    def setup_dialog(self):
        """Setup sales report dialog"""
        frame = ttk.Frame(self.dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Date selection
        date_frame = ttk.LabelFrame(frame, text="Date Range", padding="10")
        date_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(date_frame, text="From:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.start_date_var = tk.StringVar()
        start_date_entry = ttk.Entry(date_frame, textvariable=self.start_date_var, width=12)
        start_date_entry.grid(row=0, column=1, padx=(0, 20))
        
        ttk.Label(date_frame, text="To:").grid(row=0, column=2, sticky=tk.W, padx=(0, 10))
        self.end_date_var = tk.StringVar()
        end_date_entry = ttk.Entry(date_frame, textvariable=self.end_date_var, width=12)
        end_date_entry.grid(row=0, column=3, padx=(0, 20))
        
        ttk.Button(date_frame, text="Generate Report", command=self.load_report).grid(row=0, column=4)
        
        # Set default dates (last 30 days)
        from datetime import date, timedelta
        end_date = date.today()
        start_date = end_date - timedelta(days=30)
        self.start_date_var.set(start_date.strftime('%Y-%m-%d'))
        self.end_date_var.set(end_date.strftime('%Y-%m-%d'))
        
        # Report display
        report_frame = ttk.LabelFrame(frame, text="Sales Summary", padding="10")
        report_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.report_text = tk.Text(report_frame, height=15, width=50)
        self.report_text.pack(fill=tk.BOTH, expand=True)
        
        # Close button
        ttk.Button(frame, text="Close", command=self.dialog.destroy).pack(pady=10)
    
    def load_report(self):
        """Load sales report"""
        start_date = self.start_date_var.get()
        end_date = self.end_date_var.get()
        
        try:
            # Validate dates
            from datetime import datetime
            datetime.strptime(start_date, '%Y-%m-%d')
            datetime.strptime(end_date, '%Y-%m-%d')
        except ValueError:
            messagebox.showerror("Error", "Please enter dates in YYYY-MM-DD format")
            return
        
        # Get sales summary
        summary = self.db.get_sales_summary(start_date, end_date)
        
        # Generate report
        report_text = f"Sales Report\n"
        report_text += f"Period: {start_date} to {end_date}\n"
        report_text += f"=" * 40 + "\n\n"
        
        if summary and summary[0] > 0:
            report_text += f"Total Orders: {summary[0]}\n"
            report_text += f"Total Sales: ${summary[1]:.2f}\n"
            report_text += f"Average Order Value: ${summary[2]:.2f}\n\n"
            
            # Get recent orders in period
            orders = self.db.get_orders_by_date(end_date)  # Today's orders as example
            if orders:
                report_text += "Recent Orders:\n"
                report_text += "-" * 20 + "\n"
                for order in orders[:10]:  # Show last 10 orders
                    report_text += f"Order #{order[0]}: ${order[1]:.2f} - {order[6][:10]}\n"
        else:
            report_text += "No sales data found for the selected period."
        
        self.report_text.delete(1.0, tk.END)
        self.report_text.insert(1.0, report_text)


if __name__ == "__main__":
    root = tk.Tk()
    app = POSMainWindow(root)
    root.mainloop()