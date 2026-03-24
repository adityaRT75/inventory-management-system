"""Dashboard page with analytics and visualizations"""
import streamlit as st
import sys
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Add parent directory to path
app_dir = Path(__file__).parent.parent
sys.path.insert(0, str(app_dir))

import config
from db_manager import DatabaseManager
from auth import check_permission
from analytics import get_sales_trends, predict_demand
st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")

# Check authentication
if "user" not in st.session_state or st.session_state.user is None:
    st.warning("⚠️ Please login first")
    st.stop()

if not check_permission("view_dashboard"):
    st.error("❌ You don't have permission to access this page")
    st.stop()

# Initialize database
db = DatabaseManager()

st.title("📊 Dashboard")
st.markdown("---")

# Get dashboard statistics
stats = db.get_dashboard_stats()

# Key Metrics Row
st.markdown("### Key Metrics")
col1, col2, col3, col4, col5, col6 = st.columns(6)

with col1:
    st.metric("Total Products", stats['total_products'])

with col2:
    st.metric("Low Stock Items", stats['low_stock_count'], delta=None, delta_color="inverse")

with col3:
    st.metric("Total Orders", stats['total_orders'])

with col4:
    st.metric("Total Suppliers", stats['total_suppliers'])

with col5:
    st.metric("Inventory Value", f"${stats['total_value']:,.2f}")

with col6:
    st.metric("Total Revenue", f"${stats['total_revenue']:,.2f}")

st.markdown("---")

# Charts Row 1
col1, col2 = st.columns(2)

with col1:
    st.markdown("### 📈 Sales Trend (Last 30 Days)")
    sales_data = db.get_sales_by_date(30)
    
    if sales_data:
        df_sales = pd.DataFrame(sales_data)
        
        fig = px.line(
            df_sales,
            x='date',
            y='total_sales',
            title='Daily Sales Revenue',
            labels={'date': 'Date', 'total_sales': 'Revenue ($)'},
            markers=True
        )
        fig.update_layout(
            plot_bgcolor='white',
            paper_bgcolor='white',
            font=dict(color='#111827'),
            xaxis=dict(showgrid=True, gridcolor='#E5E7EB'),
            yaxis=dict(showgrid=True, gridcolor='#E5E7EB')
        )
        fig.update_traces(line_color='#2563EB', marker=dict(size=8))
        st.plotly_chart(fig, use_container_width=True)
        
        # Sales trends analysis
        trends = get_sales_trends(sales_data)
        st.info(f"""
            **Sales Insights:**
            - Average Daily Sales: ${trends['avg_daily_sales']:,.2f}
            - Peak Sales Day: {trends['peak_day']} (${trends['peak_sales']:,.2f})
            - Trend: {trends['trend'].upper()}
        """)
    else:
        st.info("No sales data available yet")

with col2:
    st.markdown("### 🏆 Top Selling Products")
    top_products = db.get_top_selling_products(10)
    
    if top_products:
        df_top = pd.DataFrame(top_products)
        
        fig = px.bar(
            df_top.head(5),
            x='total_sold',
            y='name',
            orientation='h',
            title='Top 5 Products by Units Sold',
            labels={'total_sold': 'Units Sold', 'name': 'Product'},
            color='total_sold',
            color_continuous_scale='Blues'
        )
        fig.update_layout(
            plot_bgcolor='white',
            paper_bgcolor='white',
            font=dict(color='#111827'),
            showlegend=False,
            xaxis=dict(showgrid=True, gridcolor='#E5E7EB'),
            yaxis=dict(showgrid=False)
        )
        st.plotly_chart(fig, use_container_width=True)
        
        st.dataframe(
            df_top[['name', 'category', 'total_sold', 'total_revenue']],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No product sales data available yet")

st.markdown("---")

# Charts Row 2
col1, col2 = st.columns(2)

with col1:
    st.markdown("### 📦 Inventory by Category")
    category_data = db.get_category_distribution()
    
    if category_data:
        df_cat = pd.DataFrame(category_data)
        
        fig = px.pie(
            df_cat,
            values='count',
            names='category',
            title='Product Distribution by Category',
            color_discrete_sequence=px.colors.sequential.Blues_r
        )
        fig.update_layout(
            plot_bgcolor='white',
            paper_bgcolor='white',
            font=dict(color='#111827')
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No category data available yet")

with col2:
    st.markdown("### 🔴 Low Stock Alerts")
    low_stock = db.get_low_stock_products()
    
    if low_stock:
        df_low = pd.DataFrame(low_stock)
        
        # Create alert visualization
        fig = go.Figure()
        
        for idx, row in df_low.head(10).iterrows():
            fig.add_trace(go.Bar(
                x=[row['quantity']],
                y=[row['name']],
                orientation='h',
                name=row['name'],
                marker=dict(
                    color='#EF4444' if row['quantity'] < 5 else '#F59E0B'
                ),
                showlegend=False
            ))
        
        fig.update_layout(
            title='Products Below Stock Threshold',
            xaxis_title='Current Stock',
            yaxis_title='Product',
            plot_bgcolor='white',
            paper_bgcolor='white',
            font=dict(color='#111827'),
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)
        
        st.warning(f"⚠️ {len(low_stock)} products need restocking")
    else:
        st.success("✓ All products have sufficient stock!")

st.markdown("---")

# Demand Prediction Section
st.markdown("### 🔮 Demand Prediction & Analytics")

products = db.get_all_products()
if products:
    product_names = [p['name'] for p in products]
    selected_product = st.selectbox("Select Product for Demand Analysis", product_names)
    
    if selected_product:
        # Find product ID
        product = next((p for p in products if p['name'] == selected_product), None)
        
        if product:
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### Current Product Info")
                st.write(f"**Category:** {product['category']}")
                st.write(f"**Current Stock:** {product['quantity']} units")
                st.write(f"**Price:** ${product['price']:.2f}")
                st.write(f"**Low Stock Threshold:** {product['low_stock_threshold']} units")
                
                if product['quantity'] < product['low_stock_threshold']:
                    st.error("⚠️ Stock below threshold - Reorder recommended")
                else:
                    st.success("✓ Stock level is healthy")
            
            with col2:
                st.markdown("#### Demand Forecast")
                
                # Get sales history for this product
                sales_by_date = db.get_sales_by_date(30)
                
                if sales_by_date and len(sales_by_date) >= 2:
                    prediction = predict_demand(sales_by_date, 30)
                    
                    st.metric(
                        "Predicted Demand (30 days)",
                        f"{prediction['predicted_demand']:.0f} units",
                        delta=f"Trend: {prediction['trend']}"
                    )
                    
                    st.progress(min(prediction['confidence'] / 100, 1.0))
                    st.caption(f"Confidence: {prediction['confidence']:.1f}%")
                    
                    # Recommendation
                    if prediction['trend'] == 'increasing':
                        st.info("📈 Demand is growing - Consider increasing stock levels")
                    elif prediction['trend'] == 'decreasing':
                        st.warning("📉 Demand is declining - Monitor closely")
                    else:
                        st.info("➡️ Demand is stable - Maintain current levels")
                else:
                    st.info("Need more sales data for accurate predictions (minimum 2 data points)")
else:
    st.info("No products available. Add products to see demand predictions.")

st.markdown("---")

# Recent Activity
st.markdown("### 📋 Recent Stock Changes")
stock_history = db.get_stock_history()

if stock_history:
    df_history = pd.DataFrame(stock_history[:20])  # Last 20 changes
    
    # Format the dataframe
    df_display = df_history[['product_name', 'change_type', 'quantity_change', 'timestamp', 'notes']]
    df_display.columns = ['Product', 'Change Type', 'Quantity', 'Timestamp', 'Notes']
    
    st.dataframe(df_display, use_container_width=True, hide_index=True)
else:
    st.info("No stock changes recorded yet")
