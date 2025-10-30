#!/usr/bin/env python3
"""
Point of Sale (POS) System
A simple POS system built with Python Tkinter and SQLite

Features:
- Product management (CRUD operations)
- Category management
- Order processing
- Cart functionality
- Stock management
- Tax calculation

Author: AI Assistant
Date: October 2025
"""

import tkinter as tk
from tkinter import messagebox
import sys
import os

# Add current directory to path to import local modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from pos_gui import POSMainWindow
    from database import POSDatabase
except ImportError as e:
    print(f"Error importing modules: {e}")
    print("Please ensure all required files are in the same directory:")
    print("- main.py")
    print("- pos_gui.py") 
    print("- database.py")
    sys.exit(1)

def main():
    """Main function to start the POS application"""
    try:
        # Create root window
        root = tk.Tk()
        
        # Set window icon and properties
        root.resizable(True, True)
        root.minsize(1000, 600)
        
        # Configure style
        style = {
            'bg': '#f0f0f0',
            'font': ('Arial', 10)
        }
        root.configure(bg=style['bg'])
        
        # Test database connection
        try:
            db = POSDatabase()
            print("Database initialized successfully!")
        except Exception as e:
            messagebox.showerror(
                "Database Error", 
                f"Failed to initialize database:\n{str(e)}\n\nPlease check file permissions and try again."
            )
            return
        
        # Create and start the application
        app = POSMainWindow(root)
        
        # Center window on screen
        root.update_idletasks()
        width = root.winfo_width()
        height = root.winfo_height()
        x = (root.winfo_screenwidth() // 2) - (width // 2)
        y = (root.winfo_screenheight() // 2) - (height // 2)
        root.geometry(f'{width}x{height}+{x}+{y}')
        
        print("POS System started successfully!")
        print("Features available:")
        print("- Double-click products to add to cart")
        print("- Use Product Management buttons to add/edit/delete products")
        print("- Manage Categories to organize products")
        print("- Process orders with automatic tax calculation")
        print("- Stock levels are automatically updated after sales")
        
        # Start the GUI event loop
        root.mainloop()
        
    except KeyboardInterrupt:
        print("\nApplication interrupted by user")
    except Exception as e:
        error_msg = f"An unexpected error occurred:\n{str(e)}"
        print(error_msg)
        messagebox.showerror("Application Error", error_msg)

if __name__ == "__main__":
    main()