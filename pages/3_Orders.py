"""Orders management page"""
import streamlit as st
import sys
from pathlib import Path
import pandas as pd
from datetime import datetime

# Add parent directory to path
app_dir = Path(__file__).parent.parent
sys.path.insert(0, str(app_dir))

import config
from db_manager import DatabaseManager
from auth import check_permission, require_permission
from export import export_to_csv
st.set_page_config(page_title="Orders", page_icon="🛒", layout="wide")

# Check authentication
if "user" not in st.session_state or st.session_state.user is None:
    st.warning("⚠️ Please login first")
    st.stop()

if not check_permission("view_orders"):
    st.error("❌ You don't have permission to access this page")
    st.stop()

# Initialize database
db = DatabaseManager()

st.title("🛒 Order Management")
st.markdown("---")

# Action buttons row
col1, col2 = st.columns([3, 1])

with col1:
    st.markdown("### Create New Order")

with col2:
    if check_permission("export_data"):
        if st.button("📥 Export Orders", use_container_width=True):
            orders = db.get_all_orders()
            if orders:
                csv_data = export_to_csv(orders, "orders.csv")
                st.download_button(
                    label="Download CSV",
                    data=csv_data,
                    file_name="orders_export.csv",
                    mime="text/csv",
                    use_container_width=True
                )

# Create order section
if check_permission("create_order"):
    with st.form("create_order_form"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Get all products
            products = db.get_all_products()
            if products:
                product_options = [f"{p['id']} - {p['name']} (Stock: {p['quantity']})" for p in products]
                selected_product = st.selectbox("Select Product*", product_options)
            else:
                st.warning("⚠️ No products available")
                selected_product = None
        
        with col2:
            quantity = st.number_input("Quantity*", min_value=1, value=1, step=1)
        
        with col3:
            customer_name = st.text_input("Customer Name*", placeholder="Enter customer name")
        
        submit_order = st.form_submit_button("💳 Create Order", use_container_width=True)
        
        if submit_order:
            if selected_product and customer_name and quantity > 0:
                product_id = int(selected_product.split(" - ")[0])
                success, message = db.create_order(product_id, quantity, customer_name)
                
                if success:
                    st.success(f"✓ {message}")
                    st.rerun()
                else:
                    st.error(f"❌ {message}")
            else:
                st.error("❌ Please fill all required fields")
else:
    st.info("ℹ️ You don't have permission to create orders")

st.markdown("---")

# Display orders
st.markdown("### Order History")

orders = db.get_all_orders()

if orders:
    df = pd.DataFrame(orders)
    
    # Calculate order summary
    total_orders = len(orders)
    total_revenue = df['total_price'].sum()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Orders", total_orders)
    with col2:
        st.metric("Total Revenue", f"${total_revenue:,.2f}")
    with col3:
        avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
        st.metric("Avg Order Value", f"${avg_order_value:.2f}")
    
    st.markdown("")
    
    # Format datetime
    df['order_date'] = pd.to_datetime(df['order_date']).dt.strftime('%Y-%m-%d %H:%M')
    
    # Select and reorder columns
    display_columns = ['id', 'product_name', 'category', 'quantity', 'customer_name', 'total_price', 'order_date', 'status']
    df_display = df[display_columns].copy()
    df_display.columns = ['Order ID', 'Product', 'Category', 'Quantity', 'Customer', 'Total Price', 'Order Date', 'Status']
    
    # Format price
    df_display['Total Price'] = df_display['Total Price'].apply(lambda x: f"${x:.2f}")
    
    st.dataframe(df_display, use_container_width=True, hide_index=True)
    
    # Delete order section (Admin only)
    if check_permission("delete_order"):
        st.markdown("---")
        st.markdown("### Cancel Order")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            order_options = [f"{o['id']} - {o['customer_name']} ({o['product_name']})" for o in orders]
            selected_order = st.selectbox("Select Order to Cancel", order_options)
        
        if selected_order:
            order_id = int(selected_order.split(" - ")[0])
            order = next((o for o in orders if o['id'] == order_id), None)
            
            if order:
                st.warning(f"""
                    ⚠️ **Order Details:**
                    - Order ID: {order['id']}
                    - Customer: {order['customer_name']}
                    - Product: {order['product_name']}
                    - Quantity: {order['quantity']}
                    - Total: ${order['total_price']:.2f}
                    
                    Cancelling this order will restore {order['quantity']} units to inventory.
                """)
                
                col1, col2, col3 = st.columns([1, 1, 2])
                
                with col1:
                    if st.button("🚫 Cancel Order", type="primary", use_container_width=True):
                        success, message = db.delete_order(order_id)
                        if success:
                            st.success(f"✓ {message}")
                            st.rerun()
                        else:
                            st.error(f"❌ {message}")
                
                with col2:
                    if st.button("Back", use_container_width=True):
                        st.rerun()
else:
    st.info("No orders found. Create your first order to get started!")

st.markdown("---")

# Order analytics
if orders:
    st.markdown("### Order Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Recent Orders")
        recent_orders = orders[:5]
        for order in recent_orders:
            with st.container():
                st.markdown(f"""
                    <div style='background-color: white; padding: 1rem; border-radius: 0.5rem; border: 1px solid #E5E7EB; margin-bottom: 0.5rem;'>
                        <p style='margin: 0; font-weight: 600;'>{order['product_name']}</p>
                        <p style='margin: 0; font-size: 0.875rem; color: #6B7280;'>Customer: {order['customer_name']}</p>
                        <p style='margin: 0; font-size: 0.875rem; color: #6B7280;'>Quantity: {order['quantity']} | Total: ${order['total_price']:.2f}</p>
                    </div>
                """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("#### Top Customers")
        df_customers = pd.DataFrame(orders)
        customer_stats = df_customers.groupby('customer_name').agg({
            'id': 'count',
            'total_price': 'sum'
        }).reset_index()
        customer_stats.columns = ['Customer', 'Orders', 'Total Spent']
        customer_stats = customer_stats.sort_values('Total Spent', ascending=False).head(5)
        customer_stats['Total Spent'] = customer_stats['Total Spent'].apply(lambda x: f"${x:.2f}")
        
        st.dataframe(customer_stats, use_container_width=True, hide_index=True)
