"""Main Streamlit application for Inventory Management System"""
import streamlit as st
import sys
from pathlib import Path

# Add the streamlit_app directory to Python path
app_dir = Path(__file__).parent
sys.path.insert(0, str(app_dir))

import config
from db_manager import DatabaseManager
from auth import logout

# Page configuration
st.set_page_config(
    page_title=config.APP_NAME,
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
    
    /* FORCE TEXT VISIBILITY */
    body, .stApp {
        color: #111827 !important;
        background-color: #F9FAFB !important;
    }

    h1, h2, h3, h4, h5, h6, p, span, label, div {
        color: #111827 !important;
    }

    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E5E7EB;
    }

    /* Card styling */
    .metric-card {
        background-color: white;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border: 1px solid #E5E7EB;
        box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
        color: #111827 !important;
    }

    /* Button styling */
    .stButton>button {
        background-color: #2563EB;
        color: white;
        border-radius: 0.375rem;
        border: none;
        padding: 0.5rem 1rem;
        font-weight: 500;
    }

    /* Input styling */
    input, select {
        color: #111827 !important;
    }

    </style>
""", unsafe_allow_html=True)

# Initialize database
@st.cache_resource
def get_database():
    return DatabaseManager()

db = get_database()

# Initialize session state
if "user" not in st.session_state:
    st.session_state.user = None

# Login page
if st.session_state.user is None:
    st.markdown("""
        <div style='text-align: center; padding: 2rem 0;'>
            <h1 style='font-size: 2.5rem; margin-bottom: 0.5rem;'>📦 Inventory Management System</h1>
            <p style='color: #6B7280; font-size: 1.1rem;'>Professional inventory tracking and management</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### Sign In")
        
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            submit = st.form_submit_button("Login", use_container_width=True)
            
            if submit:
                if username and password:
                    user = db.authenticate_user(username, password)
                    if user:
                        st.session_state.user = user
                        st.success(f"✓ Welcome back, {user['username']}!")
                        st.rerun()
                    else:
                        st.error("❌ Invalid username or password")
                else:
                    st.warning("⚠️ Please enter both username and password")
        
        st.markdown("---")
        st.info("""
            **Demo Credentials:**
            
            **Admin Access:**
            - Username: `admin`
            - Password: `admin123`
            
            **Staff Access:**
            - Username: `staff`
            - Password: `staff123`
        """)
    
    st.stop()

# Main application (after login)
st.sidebar.markdown(f"""
    <div style='text-align: center; padding: 1rem 0; border-bottom: 1px solid #E5E7EB; margin-bottom: 1rem;'>
        <h2 style='font-size: 1.5rem; margin: 0;'>📦 IMS</h2>
        <p style='color: #6B7280; font-size: 0.875rem; margin: 0.5rem 0 0 0;'>v{config.APP_VERSION}</p>
    </div>
""", unsafe_allow_html=True)

# User info in sidebar
st.sidebar.markdown(f"""
    <div style='background-color: #F3F4F6; padding: 0.75rem; border-radius: 0.375rem; margin-bottom: 1rem;'>
        <p style='margin: 0; font-size: 0.875rem; color: #6B7280;'>Logged in as</p>
        <p style='margin: 0; font-weight: 600; color: #111827;'>{st.session_state.user['username']}</p>
        <p style='margin: 0; font-size: 0.75rem; color: #2563EB;'>{st.session_state.user['role']}</p>
    </div>
""", unsafe_allow_html=True)

# Navigation
st.sidebar.markdown("### Navigation")
st.sidebar.info("👉 Use sidebar pages below")
# Logout button
if st.sidebar.button("🚪 Logout", use_container_width=True):
    logout()

# Main page content
st.title("Welcome to Inventory Management System")

st.markdown("""
    <div style='background-color: white; padding: 2rem; border-radius: 0.5rem; border: 1px solid #E5E7EB; margin: 2rem 0;'>
        <h3 style='margin-top: 0;'>Getting Started</h3>
        <p>Navigate through the system using the sidebar menu:</p>
        <ul>
            <li><strong>📊 Dashboard</strong> - View key metrics and analytics</li>
            <li><strong>📦 Products</strong> - Manage your product inventory</li>
            <li><strong>🛒 Orders</strong> - Process and track customer orders</li>
            <li><strong>🏭 Suppliers</strong> - Manage supplier information</li>
            <li><strong>⚙️ Settings</strong> - Configure system settings</li>
        </ul>
    </div>
""", unsafe_allow_html=True)

# Quick stats
st.markdown("### Quick Overview")
stats = db.get_dashboard_stats()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("""
        <div class='metric-card'>
            <p style='color: #6B7280; font-size: 0.875rem; margin: 0;'>Total Products</p>
            <p style='font-size: 2rem; font-weight: 600; margin: 0.5rem 0; color: #2563EB;'>{}</p>
        </div>
    """.format(stats['total_products']), unsafe_allow_html=True)

with col2:
    st.markdown("""
        <div class='metric-card'>
            <p style='color: #6B7280; font-size: 0.875rem; margin: 0;'>Low Stock Items</p>
            <p style='font-size: 2rem; font-weight: 600; margin: 0.5rem 0; color: #EF4444;'>{}</p>
        </div>
    """.format(stats['low_stock_count']), unsafe_allow_html=True)

with col3:
    st.markdown("""
        <div class='metric-card'>
            <p style='color: #6B7280; font-size: 0.875rem; margin: 0;'>Total Orders</p>
            <p style='font-size: 2rem; font-weight: 600; margin: 0.5rem 0; color: #10B981;'>{}</p>
        </div>
    """.format(stats['total_orders']), unsafe_allow_html=True)

with col4:
    st.markdown("""
        <div class='metric-card'>
            <p style='color: #6B7280; font-size: 0.875rem; margin: 0;'>Inventory Value</p>
            <p style='font-size: 2rem; font-weight: 600; margin: 0.5rem 0; color: #8B5CF6;'>₹{:,.2f}</p>
        </div>
    """.format(stats['total_value']), unsafe_allow_html=True)

st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: #6B7280; font-size: 0.875rem; padding: 2rem 0;'>
        <p>Made with Streamlit | Inventory Management System v{}</p>
    </div>
""".format(config.APP_VERSION), unsafe_allow_html=True)
