"""Products management page"""
import streamlit as st
import sys
from pathlib import Path
import pandas as pd

# Add parent directory to path
app_dir = Path(__file__).parent.parent
sys.path.insert(0, str(app_dir))

import config
from db_manager import DatabaseManager
from auth import check_permission, require_permission
from export import export_to_csv

st.set_page_config(page_title="Products", page_icon="📦", layout="wide")

# Check authentication
if "user" not in st.session_state or st.session_state.user is None:
    st.warning("⚠️ Please login first")
    st.stop()

if not check_permission("view_products"):
    st.error("❌ You don't have permission to access this page")
    st.stop()

# Initialize database
db = DatabaseManager()

st.title("📦 Product Management")
st.markdown("---")

# Action buttons row
col1, col2, col3 = st.columns([2, 1, 1])

with col1:
    search_query = st.text_input("🔍 Search products", placeholder="Search by name or category...")

with col2:
    filter_option = st.selectbox("Filter", ["All Products", "Low Stock Only"])

with col3:
    if check_permission("export_data"):
        if st.button("📥 Export to CSV", use_container_width=True):
            products = db.get_all_products()
            if products:
                csv_data = export_to_csv(products, "products.csv")
                st.download_button(
                    label="Download CSV",
                    data=csv_data,
                    file_name="products_export.csv",
                    mime="text/csv",
                    use_container_width=True
                )

st.markdown("")

# Add new product section
if check_permission("add_product"):
    with st.expander("➕ Add New Product", expanded=False):
        with st.form("add_product_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("Product Name*")
                category = st.text_input("Category*")
                quantity = st.number_input("Quantity*", min_value=0, value=0, step=1)
            
            with col2:
                price = st.number_input("Price ($)*", min_value=0.0, value=0.0, step=0.01, format="%.2f")
                low_stock_threshold = st.number_input(
                    "Low Stock Threshold*",
                    min_value=1,
                    value=config.DEFAULT_LOW_STOCK_THRESHOLD,
                    step=1
                )
                
                # Get suppliers for dropdown
                suppliers = db.get_all_suppliers()
                supplier_options = ["None"] + [f"{s['id']} - {s['name']}" for s in suppliers]
                supplier_selection = st.selectbox("Supplier", supplier_options)
            
            submitted = st.form_submit_button("Add Product", use_container_width=True)
            
            if submitted:
                if name and category and price > 0:
                    # Parse supplier ID
                    supplier_id = None
                    if supplier_selection != "None":
                        supplier_id = int(supplier_selection.split(" - ")[0])
                    
                    product_id = db.create_product(
                        name=name,
                        category=category,
                        quantity=quantity,
                        price=price,
                        low_stock_threshold=low_stock_threshold,
                        supplier_id=supplier_id
                    )
                    st.success(f"✓ Product added successfully! (ID: {product_id})")
                    st.rerun()
                else:
                    st.error("❌ Please fill all required fields")

st.markdown("---")

# Display products
st.markdown("### Product Inventory")

# Fetch products based on filters
if search_query:
    products = db.search_products(search_query)
else:
    if filter_option == "Low Stock Only":
        products = db.get_low_stock_products()
    else:
        products = db.get_all_products()

if products:
    df = pd.DataFrame(products)
    
    # Add stock status column
    def get_stock_status(row):
        if row['quantity'] == 0:
            return "🔴 Out of Stock"
        elif row['quantity'] < row['low_stock_threshold']:
            return "🟡 Low Stock"
        else:
            return "🟢 In Stock"
    
    df['Status'] = df.apply(get_stock_status, axis=1)
    
    # Select and reorder columns for display
    display_columns = ['id', 'name', 'category', 'quantity', 'price', 'low_stock_threshold', 'Status', 'supplier_name']
    df_display = df[display_columns].copy()
    df_display.columns = ['ID', 'Product Name', 'Category', 'Quantity', 'Price ($)', 'Threshold', 'Status', 'Supplier']
    
    # Format price column
    df_display['Price ($)'] = df_display['Price ($)'].apply(lambda x: f"${x:.2f}")
    
    st.dataframe(df_display, use_container_width=True, hide_index=True)
    
    st.info(f"📊 Showing {len(products)} product(s)")
    
    # Edit/Delete section
    if check_permission("edit_product") or check_permission("delete_product"):
        st.markdown("---")
        st.markdown("### Manage Products")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            product_options = [f"{p['id']} - {p['name']}" for p in products]
            selected_product = st.selectbox("Select Product", product_options)
        
        with col2:
            action = st.selectbox("Action", ["Edit", "Delete"])
        
        if selected_product:
            product_id = int(selected_product.split(" - ")[0])
            product = db.get_product_by_id(product_id)
            
            if action == "Edit" and check_permission("edit_product"):
                with st.form("edit_product_form"):
                    st.markdown(f"#### Editing: {product['name']}")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        new_name = st.text_input("Product Name", value=product['name'])
                        new_category = st.text_input("Category", value=product['category'])
                        new_quantity = st.number_input("Quantity", min_value=0, value=product['quantity'], step=1)
                    
                    with col2:
                        new_price = st.number_input("Price ($)", min_value=0.0, value=float(product['price']), step=0.01, format="%.2f")
                        new_threshold = st.number_input(
                            "Low Stock Threshold",
                            min_value=1,
                            value=product['low_stock_threshold'],
                            step=1
                        )
                        
                        # Supplier dropdown
                        suppliers = db.get_all_suppliers()
                        supplier_options = ["None"] + [f"{s['id']} - {s['name']}" for s in suppliers]
                        
                        current_supplier_idx = 0
                        if product['supplier_id']:
                            for idx, opt in enumerate(supplier_options):
                                if opt.startswith(str(product['supplier_id'])):
                                    current_supplier_idx = idx
                                    break
                        
                        new_supplier = st.selectbox("Supplier", supplier_options, index=current_supplier_idx)
                    
                    update_submitted = st.form_submit_button("Update Product", use_container_width=True)
                    
                    if update_submitted:
                        if new_name and new_category and new_price > 0:
                            # Parse supplier ID
                            new_supplier_id = None
                            if new_supplier != "None":
                                new_supplier_id = int(new_supplier.split(" - ")[0])
                            
                            success = db.update_product(
                                product_id=product_id,
                                name=new_name,
                                category=new_category,
                                quantity=new_quantity,
                                price=new_price,
                                low_stock_threshold=new_threshold,
                                supplier_id=new_supplier_id
                            )
                            
                            if success:
                                st.success("✓ Product updated successfully!")
                                st.rerun()
                            else:
                                st.error("❌ Failed to update product")
                        else:
                            st.error("❌ Please fill all required fields")
            
            elif action == "Delete" and check_permission("delete_product"):
                st.warning(f"⚠️ Are you sure you want to delete **{product['name']}**?")
                st.markdown("This action cannot be undone.")
                
                col1, col2, col3 = st.columns([1, 1, 2])
                
                with col1:
                    if st.button("🗑️ Confirm Delete", type="primary", use_container_width=True):
                        success = db.delete_product(product_id)
                        if success:
                            st.success("✓ Product deleted successfully!")
                            st.rerun()
                        else:
                            st.error("❌ Failed to delete product")
                
                with col2:
                    if st.button("Cancel", use_container_width=True):
                        st.rerun()

else:
    st.info("No products found. Add your first product to get started!")
