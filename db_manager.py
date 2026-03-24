"""Database manager for SQLite operations"""
import sqlite3
import hashlib
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from contextlib import contextmanager
import config


class DatabaseManager:
    """Handles all database operations"""
    
    def __init__(self, db_path: str = config.DATABASE_PATH):
        self.db_path = db_path
        self.init_database()
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    def init_database(self):
        """Initialize database with schema"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Products table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    quantity INTEGER NOT NULL DEFAULT 0,
                    price REAL NOT NULL,
                    low_stock_threshold INTEGER DEFAULT 10,
                    supplier_id INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
                )
            """)
            
            # Orders table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER NOT NULL,
                    quantity INTEGER NOT NULL,
                    customer_name TEXT NOT NULL,
                    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status TEXT DEFAULT 'Completed',
                    total_price REAL NOT NULL,
                    FOREIGN KEY (product_id) REFERENCES products(id)
                )
            """)
            
            # Suppliers table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS suppliers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    contact_person TEXT,
                    email TEXT,
                    phone TEXT,
                    products_supplied TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Stock history table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS stock_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER NOT NULL,
                    change_type TEXT NOT NULL,
                    quantity_change INTEGER NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    notes TEXT,
                    FOREIGN KEY (product_id) REFERENCES products(id)
                )
            """)
            
            # Create default admin user if not exists
            cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'admin'")
            if cursor.fetchone()[0] == 0:
                admin_password = self.hash_password("admin123")
                cursor.execute(
                    "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                    ("admin", admin_password, config.ROLE_ADMIN)
                )
                
                # Create default staff user
                staff_password = self.hash_password("staff123")
                cursor.execute(
                    "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                    ("staff", staff_password, config.ROLE_STAFF)
                )
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    # User operations
    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        """Authenticate user and return user data"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            password_hash = self.hash_password(password)
            cursor.execute(
                "SELECT id, username, role FROM users WHERE username = ? AND password_hash = ?",
                (username, password_hash)
            )
            result = cursor.fetchone()
            return dict(result) if result else None
    
    def get_all_users(self) -> List[Dict]:
        """Get all users"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, username, role, created_at FROM users ORDER BY id")
            return [dict(row) for row in cursor.fetchall()]
    
    def create_user(self, username: str, password: str, role: str) -> bool:
        """Create new user"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                password_hash = self.hash_password(password)
                cursor.execute(
                    "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                    (username, password_hash, role)
                )
                return True
        except sqlite3.IntegrityError:
            return False
    
    def delete_user(self, user_id: int) -> bool:
        """Delete user"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
            return cursor.rowcount > 0
    
    # Product operations
    def get_all_products(self) -> List[Dict]:
        """Get all products with supplier information"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT p.*, s.name as supplier_name
                FROM products p
                LEFT JOIN suppliers s ON p.supplier_id = s.id
                ORDER BY p.id DESC
            """)
            return [dict(row) for row in cursor.fetchall()]
    
    def get_product_by_id(self, product_id: int) -> Optional[Dict]:
        """Get single product by ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
            result = cursor.fetchone()
            return dict(result) if result else None
    
    def create_product(self, name: str, category: str, quantity: int, price: float,
                      low_stock_threshold: int = 10, supplier_id: Optional[int] = None) -> int:
        """Create new product"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO products (name, category, quantity, price, low_stock_threshold, supplier_id)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (name, category, quantity, price, low_stock_threshold, supplier_id))
            product_id = cursor.lastrowid
            
            # Record in stock history
            if quantity > 0:
                cursor.execute("""
                    INSERT INTO stock_history (product_id, change_type, quantity_change, notes)
                    VALUES (?, 'Initial Stock', ?, 'Product created')
                """, (product_id, quantity))
            
            return product_id
    
    def update_product(self, product_id: int, name: str, category: str, quantity: int,
                      price: float, low_stock_threshold: int, supplier_id: Optional[int] = None) -> bool:
        """Update product"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Get old quantity for history
            cursor.execute("SELECT quantity FROM products WHERE id = ?", (product_id,))
            old_quantity = cursor.fetchone()[0]
            quantity_change = quantity - old_quantity
            
            cursor.execute("""
                UPDATE products
                SET name = ?, category = ?, quantity = ?, price = ?,
                    low_stock_threshold = ?, supplier_id = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (name, category, quantity, price, low_stock_threshold, supplier_id, product_id))
            
            # Record in stock history if quantity changed
            if quantity_change != 0:
                change_type = "Stock Increase" if quantity_change > 0 else "Stock Decrease"
                cursor.execute("""
                    INSERT INTO stock_history (product_id, change_type, quantity_change, notes)
                    VALUES (?, ?, ?, 'Product updated')
                """, (product_id, change_type, abs(quantity_change)))
            
            return cursor.rowcount > 0
    
    def delete_product(self, product_id: int) -> bool:
        """Delete product"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
            return cursor.rowcount > 0
    
    def search_products(self, query: str) -> List[Dict]:
        """Search products by name or category"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT p.*, s.name as supplier_name
                FROM products p
                LEFT JOIN suppliers s ON p.supplier_id = s.id
                WHERE p.name LIKE ? OR p.category LIKE ?
                ORDER BY p.id DESC
            """, (f"%{query}%", f"%{query}%"))
            return [dict(row) for row in cursor.fetchall()]
    
    def get_low_stock_products(self) -> List[Dict]:
        """Get products with low stock"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT p.*, s.name as supplier_name
                FROM products p
                LEFT JOIN suppliers s ON p.supplier_id = s.id
                WHERE p.quantity < p.low_stock_threshold
                ORDER BY p.quantity ASC
            """)
            return [dict(row) for row in cursor.fetchall()]
    
    # Order operations
    def get_all_orders(self) -> List[Dict]:
        """Get all orders with product information"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT o.*, p.name as product_name, p.category
                FROM orders o
                JOIN products p ON o.product_id = p.id
                ORDER BY o.order_date DESC
            """)
            return [dict(row) for row in cursor.fetchall()]
    
    def create_order(self, product_id: int, quantity: int, customer_name: str) -> Tuple[bool, str]:
        """Create order and reduce stock"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Check if product exists and has enough stock
            cursor.execute("SELECT quantity, price, name FROM products WHERE id = ?", (product_id,))
            result = cursor.fetchone()
            
            if not result:
                return False, "Product not found"
            
            current_quantity, price, product_name = result
            
            if current_quantity < quantity:
                return False, f"Insufficient stock. Available: {current_quantity}"
            
            # Calculate total price
            total_price = price * quantity
            
            # Create order
            cursor.execute("""
                INSERT INTO orders (product_id, quantity, customer_name, total_price)
                VALUES (?, ?, ?, ?)
            """, (product_id, quantity, customer_name, total_price))
            
            # Reduce stock
            new_quantity = current_quantity - quantity
            cursor.execute(
                "UPDATE products SET quantity = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (new_quantity, product_id)
            )
            
            # Record in stock history
            cursor.execute("""
                INSERT INTO stock_history (product_id, change_type, quantity_change, notes)
                VALUES (?, 'Order', ?, ?)
            """, (product_id, quantity, f"Order for {customer_name}"))
            
            return True, "Order created successfully"
    
    def delete_order(self, order_id: int) -> Tuple[bool, str]:
        """Delete order and restore stock"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Get order details
            cursor.execute("SELECT product_id, quantity FROM orders WHERE id = ?", (order_id,))
            result = cursor.fetchone()
            
            if not result:
                return False, "Order not found"
            
            product_id, quantity = result
            
            # Restore stock
            cursor.execute(
                "UPDATE products SET quantity = quantity + ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (quantity, product_id)
            )
            
            # Delete order
            cursor.execute("DELETE FROM orders WHERE id = ?", (order_id,))
            
            # Record in stock history
            cursor.execute("""
                INSERT INTO stock_history (product_id, change_type, quantity_change, notes)
                VALUES (?, 'Order Cancellation', ?, 'Order cancelled')
            """, (product_id, quantity))
            
            return True, "Order deleted and stock restored"
    
    # Supplier operations
    def get_all_suppliers(self) -> List[Dict]:
        """Get all suppliers"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM suppliers ORDER BY id DESC")
            return [dict(row) for row in cursor.fetchall()]
    
    def create_supplier(self, name: str, contact_person: str, email: str,
                       phone: str, products_supplied: str) -> int:
        """Create new supplier"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO suppliers (name, contact_person, email, phone, products_supplied)
                VALUES (?, ?, ?, ?, ?)
            """, (name, contact_person, email, phone, products_supplied))
            return cursor.lastrowid
    
    def update_supplier(self, supplier_id: int, name: str, contact_person: str,
                       email: str, phone: str, products_supplied: str) -> bool:
        """Update supplier"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE suppliers
                SET name = ?, contact_person = ?, email = ?, phone = ?, products_supplied = ?
                WHERE id = ?
            """, (name, contact_person, email, phone, products_supplied, supplier_id))
            return cursor.rowcount > 0
    
    def delete_supplier(self, supplier_id: int) -> bool:
        """Delete supplier"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM suppliers WHERE id = ?", (supplier_id,))
            return cursor.rowcount > 0
    
    # Analytics operations
    def get_dashboard_stats(self) -> Dict:
        """Get dashboard statistics"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Total products
            cursor.execute("SELECT COUNT(*) FROM products")
            total_products = cursor.fetchone()[0]
            
            # Low stock count
            cursor.execute("""
                SELECT COUNT(*) FROM products WHERE quantity < low_stock_threshold
            """)
            low_stock_count = cursor.fetchone()[0]
            
            # Total inventory value
            cursor.execute("SELECT SUM(quantity * price) FROM products")
            total_value = cursor.fetchone()[0] or 0
            
            # Total orders
            cursor.execute("SELECT COUNT(*) FROM orders")
            total_orders = cursor.fetchone()[0]
            
            # Total revenue
            cursor.execute("SELECT SUM(total_price) FROM orders")
            total_revenue = cursor.fetchone()[0] or 0
            
            # Total suppliers
            cursor.execute("SELECT COUNT(*) FROM suppliers")
            total_suppliers = cursor.fetchone()[0]
            
            return {
                "total_products": total_products,
                "low_stock_count": low_stock_count,
                "total_value": total_value,
                "total_orders": total_orders,
                "total_revenue": total_revenue,
                "total_suppliers": total_suppliers
            }
    
    def get_stock_history(self, product_id: Optional[int] = None) -> List[Dict]:
        """Get stock history"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if product_id:
                cursor.execute("""
                    SELECT sh.*, p.name as product_name
                    FROM stock_history sh
                    JOIN products p ON sh.product_id = p.id
                    WHERE sh.product_id = ?
                    ORDER BY sh.timestamp DESC
                """, (product_id,))
            else:
                cursor.execute("""
                    SELECT sh.*, p.name as product_name
                    FROM stock_history sh
                    JOIN products p ON sh.product_id = p.id
                    ORDER BY sh.timestamp DESC
                    LIMIT 100
                """)
            return [dict(row) for row in cursor.fetchall()]
    
    def get_sales_by_date(self, days: int = 30) -> List[Dict]:
        """Get sales grouped by date"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT DATE(order_date) as date, COUNT(*) as order_count, SUM(total_price) as total_sales
                FROM orders
                WHERE order_date >= datetime('now', '-' || ? || ' days')
                GROUP BY DATE(order_date)
                ORDER BY date ASC
            """, (days,))
            return [dict(row) for row in cursor.fetchall()]
    
    def get_top_selling_products(self, limit: int = 10) -> List[Dict]:
        """Get top selling products"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT p.id, p.name, p.category, SUM(o.quantity) as total_sold,
                       SUM(o.total_price) as total_revenue
                FROM orders o
                JOIN products p ON o.product_id = p.id
                GROUP BY p.id, p.name, p.category
                ORDER BY total_sold DESC
                LIMIT ?
            """, (limit,))
            return [dict(row) for row in cursor.fetchall()]
    
    def get_category_distribution(self) -> List[Dict]:
        """Get product distribution by category"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT category, COUNT(*) as count, SUM(quantity * price) as total_value
                FROM products
                GROUP BY category
                ORDER BY count DESC
            """)
            return [dict(row) for row in cursor.fetchall()]
