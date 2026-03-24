"""Configuration settings for the Inventory Management System"""
import os

# Application Settings
APP_NAME = "Inventory Management System"
APP_VERSION = "1.0.0"

# Database Settings
DATABASE_PATH = os.path.join(os.path.dirname(__file__), "inventory.db")

# Security Settings
SECRET_KEY = "your-secret-key-change-in-production"
SESSION_TIMEOUT = 3600  # 1 hour in seconds

# Business Logic Settings
DEFAULT_LOW_STOCK_THRESHOLD = 10

# UI Settings
PRIMARY_COLOR = "#2563EB"  # Blue accent
BACKGROUND_COLOR = "#F9FAFB"  # Light gray
TEXT_COLOR = "#111827"  # Dark gray

# Roles
ROLE_ADMIN = "Admin"
ROLE_STAFF = "Staff"

# Permissions
PERMISSIONS = {
    ROLE_ADMIN: [
        "view_dashboard",
        "view_products",
        "add_product",
        "edit_product",
        "delete_product",
        "view_orders",
        "create_order",
        "delete_order",
        "view_suppliers",
        "add_supplier",
        "edit_supplier",
        "delete_supplier",
        "export_data",
        "manage_users",
        "view_settings"
    ],
    ROLE_STAFF: [
        "view_dashboard",
        "view_products",
        "view_orders",
        "create_order",
        "view_suppliers"
    ]
}
