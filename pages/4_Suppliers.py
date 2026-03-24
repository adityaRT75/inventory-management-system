"""Suppliers management page"""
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
st.set_page_config(page_title="Suppliers", page_icon="🏭", layout="wide")

# Check authentication
if "user" not in st.session_state or st.session_state.user is None:
    st.warning("⚠️ Please login first")
    st.stop()

if not check_permission("view_suppliers"):
    st.error("❌ You don't have permission to access this page")
    st.stop()

# Initialize database
db = DatabaseManager()

st.title("🏭 Supplier Management")
st.markdown("---")

# Action buttons row
col1, col2 = st.columns([3, 1])

with col2:
    if check_permission("export_data"):
        if st.button("📥 Export Suppliers", use_container_width=True):
            suppliers = db.get_all_suppliers()
            if suppliers:
                csv_data = export_to_csv(suppliers, "suppliers.csv")
                st.download_button(
                    label="Download CSV",
                    data=csv_data,
                    file_name="suppliers_export.csv",
                    mime="text/csv",
                    use_container_width=True
                )

# Add new supplier section
if check_permission("add_supplier"):
    with st.expander("➕ Add New Supplier", expanded=False):
        with st.form("add_supplier_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("Supplier Name*")
                contact_person = st.text_input("Contact Person*")
                email = st.text_input("Email*", placeholder="supplier@example.com")
            
            with col2:
                phone = st.text_input("Phone*", placeholder="+1 234 567 8900")
                products_supplied = st.text_area(
                    "Products Supplied*",
                    placeholder="List the products this supplier provides...",
                    height=100
                )
            
            submitted = st.form_submit_button("Add Supplier", use_container_width=True)
            
            if submitted:
                if name and contact_person and email and phone and products_supplied:
                    supplier_id = db.create_supplier(
                        name=name,
                        contact_person=contact_person,
                        email=email,
                        phone=phone,
                        products_supplied=products_supplied
                    )
                    st.success(f"✓ Supplier added successfully! (ID: {supplier_id})")
                    st.rerun()
                else:
                    st.error("❌ Please fill all required fields")
else:
    st.info("ℹ️ You don't have permission to add suppliers")

st.markdown("---")

# Display suppliers
st.markdown("### Supplier Directory")

suppliers = db.get_all_suppliers()

if suppliers:
    # Summary metrics
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Suppliers", len(suppliers))
    
    st.markdown("")
    
    # Display as cards for better readability
    for supplier in suppliers:
        with st.container():
            st.markdown(f"""
                <div style='background-color: white; padding: 1.5rem; border-radius: 0.5rem; border: 1px solid #E5E7EB; margin-bottom: 1rem;'>
                    <h3 style='margin: 0 0 0.5rem 0; color: #111827;'>{supplier['name']}</h3>
                    <div style='display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-bottom: 1rem;'>
                        <div>
                            <p style='margin: 0; font-size: 0.875rem; color: #6B7280;'>Contact Person</p>
                            <p style='margin: 0; font-weight: 500; color: #111827;'>{supplier['contact_person']}</p>
                        </div>
                        <div>
                            <p style='margin: 0; font-size: 0.875rem; color: #6B7280;'>Email</p>
                            <p style='margin: 0; font-weight: 500; color: #2563EB;'>{supplier['email']}</p>
                        </div>
                        <div>
                            <p style='margin: 0; font-size: 0.875rem; color: #6B7280;'>Phone</p>
                            <p style='margin: 0; font-weight: 500; color: #111827;'>{supplier['phone']}</p>
                        </div>
                        <div>
                            <p style='margin: 0; font-size: 0.875rem; color: #6B7280;'>Supplier ID</p>
                            <p style='margin: 0; font-weight: 500; color: #111827;'>#{supplier['id']}</p>
                        </div>
                    </div>
                    <div>
                        <p style='margin: 0; font-size: 0.875rem; color: #6B7280;'>Products Supplied</p>
                        <p style='margin: 0.25rem 0 0 0; color: #111827;'>{supplier['products_supplied']}</p>
                    </div>
                </div>
            """, unsafe_allow_html=True)
    
    # Edit/Delete section (Admin only)
    if check_permission("edit_supplier") or check_permission("delete_supplier"):
        st.markdown("---")
        st.markdown("### Manage Suppliers")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            supplier_options = [f"{s['id']} - {s['name']}" for s in suppliers]
            selected_supplier = st.selectbox("Select Supplier", supplier_options)
        
        with col2:
            action = st.selectbox("Action", ["Edit", "Delete"])
        
        if selected_supplier:
            supplier_id = int(selected_supplier.split(" - ")[0])
            supplier = next((s for s in suppliers if s['id'] == supplier_id), None)
            
            if action == "Edit" and check_permission("edit_supplier"):
                with st.form("edit_supplier_form"):
                    st.markdown(f"#### Editing: {supplier['name']}")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        new_name = st.text_input("Supplier Name", value=supplier['name'])
                        new_contact = st.text_input("Contact Person", value=supplier['contact_person'])
                        new_email = st.text_input("Email", value=supplier['email'])
                    
                    with col2:
                        new_phone = st.text_input("Phone", value=supplier['phone'])
                        new_products = st.text_area(
                            "Products Supplied",
                            value=supplier['products_supplied'],
                            height=100
                        )
                    
                    update_submitted = st.form_submit_button("Update Supplier", use_container_width=True)
                    
                    if update_submitted:
                        if new_name and new_contact and new_email and new_phone and new_products:
                            success = db.update_supplier(
                                supplier_id=supplier_id,
                                name=new_name,
                                contact_person=new_contact,
                                email=new_email,
                                phone=new_phone,
                                products_supplied=new_products
                            )
                            
                            if success:
                                st.success("✓ Supplier updated successfully!")
                                st.rerun()
                            else:
                                st.error("❌ Failed to update supplier")
                        else:
                            st.error("❌ Please fill all required fields")
            
            elif action == "Delete" and check_permission("delete_supplier"):
                st.warning(f"⚠️ Are you sure you want to delete **{supplier['name']}**?")
                
                # Check if supplier has associated products
                products = db.get_all_products()
                associated_products = [p for p in products if p['supplier_id'] == supplier_id]
                
                if associated_products:
                    st.error(f"❌ Cannot delete supplier. {len(associated_products)} product(s) are associated with this supplier.")
                    st.info("Please reassign or delete the associated products first.")
                else:
                    st.markdown("This action cannot be undone.")
                    
                    col1, col2, col3 = st.columns([1, 1, 2])
                    
                    with col1:
                        if st.button("🗑️ Confirm Delete", type="primary", use_container_width=True):
                            success = db.delete_supplier(supplier_id)
                            if success:
                                st.success("✓ Supplier deleted successfully!")
                                st.rerun()
                            else:
                                st.error("❌ Failed to delete supplier")
                    
                    with col2:
                        if st.button("Cancel", use_container_width=True):
                            st.rerun()
else:
    st.info("No suppliers found. Add your first supplier to get started!")

st.markdown("---")

# Supplier-Product relationship
if suppliers:
    st.markdown("### Supplier-Product Overview")
    
    products = db.get_all_products()
    
    # Group products by supplier
    supplier_products = {}
    for product in products:
        if product['supplier_id']:
            if product['supplier_id'] not in supplier_products:
                supplier_products[product['supplier_id']] = []
            supplier_products[product['supplier_id']].append(product)
    
    if supplier_products:
        for supplier in suppliers:
            if supplier['id'] in supplier_products:
                products_list = supplier_products[supplier['id']]
                with st.expander(f"{supplier['name']} - {len(products_list)} product(s)"):
                    df = pd.DataFrame(products_list)
                    df_display = df[['name', 'category', 'quantity', 'price']].copy()
                    df_display.columns = ['Product', 'Category', 'Stock', 'Price']
                    df_display['Price'] = df_display['Price'].apply(lambda x: f"${x:.2f}")
                    st.dataframe(df_display, use_container_width=True, hide_index=True)
    else:
        st.info("No products are currently associated with suppliers")
