"""Settings and user management page"""
import streamlit as st
import sys
from pathlib import Path
import pandas as pd

# Add parent directory to path
app_dir = Path(__file__).parent.parent
sys.path.insert(0, str(app_dir))

import config
from db_manager import DatabaseManager
from auth import check_permission

st.set_page_config(page_title="Settings", page_icon="⚙️", layout="wide")

# Check authentication
if "user" not in st.session_state or st.session_state.user is None:
    st.warning("⚠️ Please login first")
    st.stop()

if not check_permission("view_settings"):
    st.error("❌ You don't have permission to access this page")
    st.stop()

# Initialize database
db = DatabaseManager()

st.title("⚙️ Settings")
st.markdown("---")

# System Information
st.markdown("### System Information")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
        <div style='background-color: white; padding: 1.5rem; border-radius: 0.5rem; border: 1px solid #E5E7EB;'>
            <p style='margin: 0; font-size: 0.875rem; color: #6B7280;'>Application</p>
            <p style='margin: 0.5rem 0 0 0; font-weight: 600; color: #111827;'>{}</p>
        </div>
    """.format(config.APP_NAME), unsafe_allow_html=True)

with col2:
    st.markdown("""
        <div style='background-color: white; padding: 1.5rem; border-radius: 0.5rem; border: 1px solid #E5E7EB;'>
            <p style='margin: 0; font-size: 0.875rem; color: #6B7280;'>Version</p>
            <p style='margin: 0.5rem 0 0 0; font-weight: 600; color: #111827;'>{}</p>
        </div>
    """.format(config.APP_VERSION), unsafe_allow_html=True)

with col3:
    st.markdown("""
        <div style='background-color: white; padding: 1.5rem; border-radius: 0.5rem; border: 1px solid #E5E7EB;'>
            <p style='margin: 0; font-size: 0.875rem; color: #6B7280;'>Database</p>
            <p style='margin: 0.5rem 0 0 0; font-weight: 600; color: #111827;'>SQLite</p>
        </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# User Management (Admin only)
if check_permission("manage_users"):
    st.markdown("### User Management")
    
    # Add new user
    with st.expander("➕ Add New User", expanded=False):
        with st.form("add_user_form"):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                new_username = st.text_input("Username*")
            
            with col2:
                new_password = st.text_input("Password*", type="password")
            
            with col3:
                new_role = st.selectbox("Role*", [config.ROLE_ADMIN, config.ROLE_STAFF])
            
            add_user_btn = st.form_submit_button("Add User", use_container_width=True)
            
            if add_user_btn:
                if new_username and new_password and new_role:
                    success = db.create_user(new_username, new_password, new_role)
                    if success:
                        st.success(f"✓ User '{new_username}' created successfully!")
                        st.rerun()
                    else:
                        st.error("❌ Username already exists")
                else:
                    st.error("❌ Please fill all fields")
    
    st.markdown("")
    
    # Display users
    users = db.get_all_users()
    
    if users:
        df_users = pd.DataFrame(users)
        df_users['created_at'] = pd.to_datetime(df_users['created_at']).dt.strftime('%Y-%m-%d')
        df_users.columns = ['ID', 'Username', 'Role', 'Created Date']
        
        st.dataframe(df_users, use_container_width=True, hide_index=True)
        
        # Delete user
        st.markdown("")
        st.markdown("#### Remove User")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            # Don't allow deleting current user or admin
            deletable_users = [u for u in users if u['id'] != st.session_state.user['id'] and u['username'] != 'admin']
            if deletable_users:
                user_options = [f"{u['id']} - {u['username']} ({u['role']})" for u in deletable_users]
                selected_user = st.selectbox("Select User to Remove", user_options)
                
                if selected_user:
                    user_id = int(selected_user.split(" - ")[0])
                    
                    col1, col2 = st.columns([1, 3])
                    with col1:
                        if st.button("🗑️ Remove User", type="primary", use_container_width=True):
                            success = db.delete_user(user_id)
                            if success:
                                st.success("✓ User removed successfully!")
                                st.rerun()
                            else:
                                st.error("❌ Failed to remove user")
            else:
                st.info("No users available to remove (cannot remove admin or yourself)")
    
    st.markdown("---")

# User Profile
st.markdown("### My Profile")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
        <div style='background-color: white; padding: 1.5rem; border-radius: 0.5rem; border: 1px solid #E5E7EB;'>
            <h4 style='margin: 0 0 1rem 0;'>Account Information</h4>
            <p style='margin: 0; font-size: 0.875rem; color: #6B7280;'>Username</p>
            <p style='margin: 0.25rem 0 1rem 0; font-weight: 600; color: #111827;'>{}</p>
            <p style='margin: 0; font-size: 0.875rem; color: #6B7280;'>Role</p>
            <p style='margin: 0.25rem 0 1rem 0; font-weight: 600; color: #2563EB;'>{}</p>
            <p style='margin: 0; font-size: 0.875rem; color: #6B7280;'>User ID</p>
            <p style='margin: 0.25rem 0 0 0; font-weight: 600; color: #111827;'>#{}</p>
        </div>
    """.format(
        st.session_state.user['username'],
        st.session_state.user['role'],
        st.session_state.user['id']
    ), unsafe_allow_html=True)

with col2:
    st.markdown("""
        <div style='background-color: white; padding: 1.5rem; border-radius: 0.5rem; border: 1px solid #E5E7EB;'>
            <h4 style='margin: 0 0 1rem 0;'>Permissions</h4>
        </div>
    """, unsafe_allow_html=True)
    
    user_permissions = config.PERMISSIONS.get(st.session_state.user['role'], [])
    
    # Display permissions in a nice format
    for perm in user_permissions:
        perm_display = perm.replace('_', ' ').title()
        st.markdown(f"✓ {perm_display}")

st.markdown("---")

# Application Settings
st.markdown("### Application Settings")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
        <div style='background-color: white; padding: 1.5rem; border-radius: 0.5rem; border: 1px solid #E5E7EB;'>
            <h4 style='margin: 0 0 1rem 0;'>Default Settings</h4>
            <p style='margin: 0; font-size: 0.875rem; color: #6B7280;'>Default Low Stock Threshold</p>
            <p style='margin: 0.25rem 0 1rem 0; font-weight: 600; color: #111827;'>{} units</p>
            <p style='margin: 0; font-size: 0.875rem; color: #6B7280;'>Database Location</p>
            <p style='margin: 0.25rem 0 0 0; font-weight: 500; color: #111827; font-size: 0.75rem;'>{}</p>
        </div>
    """.format(config.DEFAULT_LOW_STOCK_THRESHOLD, config.DATABASE_PATH), unsafe_allow_html=True)

with col2:
    st.markdown("""
        <div style='background-color: white; padding: 1.5rem; border-radius: 0.5rem; border: 1px solid #E5E7EB;'>
            <h4 style='margin: 0 0 1rem 0;'>Theme Colors</h4>
            <p style='margin: 0; font-size: 0.875rem; color: #6B7280;'>Primary Color</p>
            <p style='margin: 0.25rem 0 1rem 0; font-weight: 600;'><span style='display: inline-block; width: 20px; height: 20px; background-color: {}; border: 1px solid #E5E7EB; border-radius: 4px; vertical-align: middle;'></span> {}</p>
            <p style='margin: 0; font-size: 0.875rem; color: #6B7280;'>Background Color</p>
            <p style='margin: 0.25rem 0 0 0; font-weight: 600;'><span style='display: inline-block; width: 20px; height: 20px; background-color: {}; border: 1px solid #E5E7EB; border-radius: 4px; vertical-align: middle;'></span> {}</p>
        </div>
    """.format(
        config.PRIMARY_COLOR, config.PRIMARY_COLOR,
        config.BACKGROUND_COLOR, config.BACKGROUND_COLOR
    ), unsafe_allow_html=True)

st.markdown("---")

# Database Statistics
st.markdown("### Database Statistics")

stats = db.get_dashboard_stats()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Products", stats['total_products'])

with col2:
    st.metric("Total Orders", stats['total_orders'])

with col3:
    st.metric("Total Suppliers", stats['total_suppliers'])

with col4:
    total_users = len(db.get_all_users())
    st.metric("Total Users", total_users)

st.markdown("---")

# Help & Documentation
st.markdown("### Help & Documentation")

with st.expander("📚 User Guide"):
    st.markdown("""
        #### Getting Started
        
        **Dashboard**
        - View key metrics and analytics
        - Monitor sales trends and inventory value
        - Track low stock alerts
        
        **Products**
        - Add, edit, and delete products
        - Set custom low stock thresholds per product
        - Search and filter products
        - Export product data to CSV
        
        **Orders**
        - Create customer orders
        - Automatic stock reduction
        - View order history and analytics
        - Cancel orders (restores stock)
        
        **Suppliers**
        - Manage supplier information
        - Track supplier-product relationships
        - View products by supplier
        
        **Settings**
        - Manage users (Admin only)
        - View system information
        - Check permissions
    """)

with st.expander("🔑 Role Permissions"):
    st.markdown("""
        #### Admin Role
        - Full access to all features
        - Can add, edit, and delete products
        - Can create and cancel orders
        - Can manage suppliers
        - Can export data
        - Can manage users
        
        #### Staff Role
        - View dashboard and analytics
        - View products (read-only)
        - Create orders
        - View suppliers (read-only)
        - Limited permissions
    """)

st.markdown("---")

st.markdown("""
    <div style='text-align: center; color: #6B7280; font-size: 0.875rem; padding: 2rem 0;'>
        <p>Inventory Management System v{} | Built with Streamlit</p>
        <p style='margin-top: 0.5rem;'>For support or issues, please contact your system administrator</p>
    </div>
""".format(config.APP_VERSION), unsafe_allow_html=True)
