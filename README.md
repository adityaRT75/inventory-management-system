# 📦 Inventory Management System

A professional, full-featured inventory management system built with Python and Streamlit.

## Features

### Core Features
- **Product Management**: Add, update, delete products with categories
- **Inventory Tracking**: Real-time stock tracking with automatic updates
- **Low Stock Alerts**: Configurable per-product thresholds
- **Order Management**: Create customer orders with automatic stock reduction
- **Supplier Management**: Store and manage supplier details
- **Dashboard**: Comprehensive analytics and visualizations

### Advanced Features
- **Multi-user System**: Role-based access control (Admin + Staff)
- **Demand Prediction**: ML-based trend analysis and forecasting
- **Data Visualization**: Interactive charts and graphs
- **Search & Filter**: Advanced product search capabilities
- **CSV Export**: Export data for external analysis
- **Professional UI**: Clean, minimal design with blue accent theme

## Tech Stack

- **Frontend**: Streamlit
- **Database**: SQLite
- **Visualization**: Plotly
- **Data Processing**: Pandas

## Installation

1. **Clone or navigate to the project directory**:
   ```bash
   cd /app/streamlit_app
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   streamlit run app.py
   ```

4. **Access the application**:
   - The app will open in your default browser
   - Default URL: `http://localhost:8501`

## Default Credentials

### Admin Account
- **Username**: `admin`
- **Password**: `admin123`
- **Permissions**: Full access to all features

### Staff Account
- **Username**: `staff`
- **Password**: `staff123`
- **Permissions**: View and limited actions

## Project Structure

```
streamlit_app/
├── app.py                 # Main application entry point
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── database/
│   ├── __init__.py
│   └── db_manager.py      # Database operations and CRUD
├── utils/
│   ├── __init__.py
│   ├── auth.py            # Authentication utilities
│   ├── analytics.py       # Demand prediction and analytics
│   └── export.py          # CSV export functionality
├── pages/
│   ├── 1_📊_Dashboard.py  # Dashboard with analytics
│   ├── 2_📦_Products.py    # Product management
│   ├── 3_🛒_Orders.py      # Order management
│   ├── 4_🏭_Suppliers.py   # Supplier management
│   └── 5_⚙️_Settings.py    # Settings and user management
└── inventory.db          # SQLite database (created on first run)
```

## Database Schema

### Users Table
- `id`: Primary key
- `username`: Unique username
- `password_hash`: Hashed password (SHA-256)
- `role`: User role (Admin/Staff)
- `created_at`: Account creation timestamp

### Products Table
- `id`: Primary key
- `name`: Product name
- `category`: Product category
- `quantity`: Current stock level
- `price`: Product price
- `low_stock_threshold`: Alert threshold
- `supplier_id`: Foreign key to suppliers
- `created_at`, `updated_at`: Timestamps

### Orders Table
- `id`: Primary key
- `product_id`: Foreign key to products
- `quantity`: Order quantity
- `customer_name`: Customer name
- `order_date`: Order timestamp
- `status`: Order status
- `total_price`: Total order value

### Suppliers Table
- `id`: Primary key
- `name`: Supplier name
- `contact_person`: Contact person name
- `email`: Email address
- `phone`: Phone number
- `products_supplied`: Description of supplied products
- `created_at`: Creation timestamp

### Stock History Table
- `id`: Primary key
- `product_id`: Foreign key to products
- `change_type`: Type of change (Order, Restock, etc.)
- `quantity_change`: Amount changed
- `timestamp`: Change timestamp
- `notes`: Additional notes

## Usage Guide

### Dashboard
- View key metrics (total products, low stock, orders, revenue)
- Monitor sales trends with interactive charts
- Track top-selling products
- Analyze inventory by category
- Get demand predictions for products

### Product Management
- **Add Products**: Use the "Add New Product" form
- **Edit Products**: Select a product and choose "Edit"
- **Delete Products**: Select a product and choose "Delete"
- **Search**: Use the search bar to find products
- **Filter**: View all products or low-stock items only
- **Export**: Download product data as CSV

### Order Management
- **Create Order**: Select product, quantity, and customer name
- **View Orders**: See complete order history
- **Cancel Order**: Admin can cancel orders (restores stock)
- **Analytics**: View top customers and recent orders

### Supplier Management
- **Add Suppliers**: Store supplier contact information
- **Edit Suppliers**: Update supplier details
- **Delete Suppliers**: Remove suppliers (if no associated products)
- **View Relationships**: See which products each supplier provides

### Settings
- **User Management** (Admin only): Add/remove users
- **Profile**: View your account information and permissions
- **System Info**: Check application version and settings
- **Help**: Access user guide and documentation

## Role Permissions

### Admin
- ✓ View dashboard and analytics
- ✓ Full product CRUD operations
- ✓ Create and cancel orders
- ✓ Full supplier CRUD operations
- ✓ Export data to CSV
- ✓ Manage users
- ✓ Access all settings

### Staff
- ✓ View dashboard and analytics
- ✓ View products (read-only)
- ✓ Create orders
- ✓ View suppliers (read-only)
- ✗ Cannot edit/delete products
- ✗ Cannot cancel orders
- ✗ Cannot manage suppliers
- ✗ Cannot export data
- ✗ Cannot manage users

## Key Features Explained

### Demand Prediction
The system uses simple linear regression to analyze sales trends and predict future demand:
- Analyzes last 30 days of sales data
- Predicts demand for next 30 days
- Identifies trends (increasing, decreasing, stable)
- Provides confidence levels based on data availability

### Low Stock Alerts
- Each product has a configurable threshold
- Dashboard highlights products below threshold
- Visual indicators in product lists
- Automatic alerts in analytics views

### Stock History
- Tracks all stock changes
- Records reasons (orders, restocks, updates)
- Maintains complete audit trail
- Viewable in dashboard

## Customization

Edit `config.py` to customize:
- Default low stock threshold
- Theme colors
- Session timeout
- Role permissions

## Security

- Passwords are hashed using SHA-256
- Role-based access control
- Session management
- Protected admin functions

## Data Export

Admins can export:
- Products list
- Order history
- Supplier directory

Exported as CSV files for use in Excel or other tools.

## Best Practices

1. **Regular Backups**: Backup `inventory.db` regularly
2. **Change Default Passwords**: Update admin/staff passwords after first login
3. **Set Accurate Thresholds**: Configure low stock thresholds based on your business needs
4. **Monitor Analytics**: Regularly review dashboard for insights
5. **Keep Suppliers Updated**: Maintain accurate supplier contact information

## Troubleshooting

**Database locked error**:
- Close any other applications accessing the database
- Restart the application

**Port already in use**:
```bash
streamlit run app.py --server.port 8502
```

**Missing dependencies**:
```bash
pip install -r requirements.txt --upgrade
```

## Future Enhancements

Potential improvements:
- Email notifications for low stock
- Barcode scanning integration
- Mobile responsive design
- Multi-warehouse support
- Purchase order management
- Advanced reporting
- API integration

## License

This project is provided as-is for educational and commercial use.

## Support

For issues or questions:
1. Check the Help section in Settings
2. Review this README
3. Contact your system administrator

---

**Built with ❤️ using Streamlit**
