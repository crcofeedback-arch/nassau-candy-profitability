import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import os

# Page configuration
st.set_page_config(
    page_title="Nassau Candy Profitability Analytics",
    page_icon="🍬",
    layout="wide"
)

# Title
st.title("🍬 Nassau Candy Distributor - Profitability Analytics Dashboard")
st.markdown("---")

# Load data function
@st.cache_data
def load_data():
    # Get the current directory where this script is running
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Look for the CSV file in the same directory
    csv_path = os.path.join(current_dir, "Nassau Candy Distributor.csv")
    
    # Check if file exists
    if not os.path.exists(csv_path):
        st.error(f"❌ File not found: {csv_path}")
        st.info("Please make sure 'Nassau Candy Distributor.csv' is in the same folder as app.py")
        
        # Show what files are in the current directory
        st.write("Files found in current directory:")
        for file in os.listdir(current_dir):
            st.write(f"  - {file}")
        return None
    
    # Load the CSV file
    df = pd.read_csv(csv_path)
    st.success(f"✅ Data loaded successfully! Shape: {df.shape}")
    
    # Convert date columns - handle day-first format
    if 'Order Date' in df.columns:
        df['Order Date'] = pd.to_datetime(df['Order Date'], dayfirst=True, errors='coerce')
    if 'Ship Date' in df.columns:
        df['Ship Date'] = pd.to_datetime(df['Ship Date'], dayfirst=True, errors='coerce')
    
    # Calculate additional metrics
    if 'Gross Profit' in df.columns and 'Sales' in df.columns:
        df['Gross_Margin_Pct'] = (df['Gross Profit'] / df['Sales']) * 100
        if 'Units' in df.columns and df['Units'].sum() > 0:
            df['Profit_per_Unit'] = df['Gross Profit'] / df['Units']
        if 'Cost' in df.columns and 'Units' in df.columns:
            df['Cost_per_Unit'] = df['Cost'] / df['Units']
    
    return df

# Load data
df = load_data()

if df is None:
    st.stop()

# Show data preview
with st.expander("📊 View Raw Data Preview"):
    st.dataframe(df.head(10))
    st.write(f"Total Records: {len(df)}")
    st.write("**Column Names:**", df.columns.tolist())

# Sidebar filters
st.sidebar.header("🔍 Filters")

# Division filter
if 'Division' in df.columns:
    divisions = ['All'] + sorted(df['Division'].unique().tolist())
    selected_division = st.sidebar.selectbox("Select Division", divisions)
else:
    selected_division = 'All'

# Margin threshold
if 'Gross_Margin_Pct' in df.columns:
    margin_threshold = st.sidebar.slider(
        "Minimum Gross Margin (%)",
        min_value=0.0,
        max_value=100.0,
        value=20.0,
        step=5.0
    )
else:
    margin_threshold = 0

# Product search
if 'Product Name' in df.columns:
    product_search = st.sidebar.text_input("Search Product", "")
else:
    product_search = ""

# Apply filters
filtered_df = df.copy()

if selected_division != 'All' and 'Division' in df.columns:
    filtered_df = filtered_df[filtered_df['Division'] == selected_division]

if margin_threshold > 0 and 'Gross_Margin_Pct' in df.columns:
    filtered_df = filtered_df[filtered_df['Gross_Margin_Pct'] >= margin_threshold]

if product_search and 'Product Name' in df.columns:
    filtered_df = filtered_df[
        filtered_df['Product Name'].str.contains(product_search, case=False, na=False)
    ]

# Display filter info
st.sidebar.markdown("---")
st.sidebar.info(f"Showing {len(filtered_df)} of {len(df)} records")

# Create tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Product Profitability",
    "🏭 Division Performance", 
    "💰 Cost vs Margin Diagnostics",
    "🎯 Profit Concentration",
    "📈 Insights & Recommendations"
])

# Tab 1: Product Profitability
with tab1:
    st.header("Product-Level Profitability Analysis")
    
    if 'Product Name' in filtered_df.columns and 'Gross Profit' in filtered_df.columns:
        product_metrics = filtered_df.groupby(['Product Name', 'Division']).agg({
            'Sales': 'sum',
            'Gross Profit': 'sum',
            'Units': 'sum',
            'Gross_Margin_Pct': 'mean'
        }).reset_index()
        
        product_metrics = product_metrics.sort_values('Gross Profit', ascending=False)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🏆 Top 10 Products by Profit")
            top_profit = product_metrics.head(10)
            fig = px.bar(top_profit, x='Product Name', y='Gross Profit', 
                         color='Division', title="Top Profit Contributors")
            fig.update_layout(xaxis_tickangle=-45, height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("📈 Top 10 Products by Margin %")
            top_margin = product_metrics.nlargest(10, 'Gross_Margin_Pct')
            fig = px.bar(top_margin, x='Product Name', y='Gross_Margin_Pct', 
                         color='Division', title="Highest Margin Products")
            fig.update_layout(xaxis_tickangle=-45, height=400)
            st.plotly_chart(fig, use_container_width=True)

# Tab 2: Division Performance
with tab2:
    st.header("Division Performance Analysis")
    
    if 'Division' in filtered_df.columns and 'Gross Profit' in filtered_df.columns:
        division_stats = filtered_df.groupby('Division').agg({
            'Sales': 'sum',
            'Gross Profit': 'sum',
            'Gross_Margin_Pct': 'mean',
            'Units': 'sum'
        }).reset_index()
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = make_subplots(rows=1, cols=2, 
                                subplot_titles=("Revenue by Division", "Profit by Division"))
            fig.add_trace(go.Bar(x=division_stats['Division'], y=division_stats['Sales'], 
                                name='Revenue', marker_color='blue'), row=1, col=1)
            fig.add_trace(go.Bar(x=division_stats['Division'], y=division_stats['Gross Profit'], 
                                name='Profit', marker_color='green'), row=1, col=2)
            fig.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.pie(division_stats, values='Gross Profit', names='Division', 
                        title="Profit Distribution by Division")
            st.plotly_chart(fig, use_container_width=True)
        
        st.subheader("Division Performance Matrix")
        division_stats['Margin_vs_Avg'] = division_stats['Gross_Margin_Pct'] - division_stats['Gross_Margin_Pct'].mean()
        st.dataframe(division_stats.style.format({
            'Sales': '${:,.0f}',
            'Gross Profit': '${:,.0f}',
            'Gross_Margin_Pct': '{:.1f}%',
            'Margin_vs_Avg': '{:+.1f}%'
        }))

# Tab 3: Cost vs Margin Diagnostics
with tab3:
    st.header("Cost Structure Analysis")
    
    if 'Cost' in filtered_df.columns and 'Sales' in filtered_df.columns:
        plot_df = filtered_df.sample(min(1000, len(filtered_df)))
        fig = px.scatter(plot_df, x='Cost', y='Sales', 
                         color='Division' if 'Division' in plot_df.columns else None,
                         title="Cost vs Sales Analysis")
        st.plotly_chart(fig, use_container_width=True)

# Tab 4: Profit Concentration
with tab4:
    st.header("Pareto Analysis - 80/20 Rule")
    
    if 'Gross Profit' in filtered_df.columns and 'Product Name' in filtered_df.columns:
        product_profit = filtered_df.groupby('Product Name')['Gross Profit'].sum().sort_values(ascending=False)
        cumulative_pct = (product_profit.cumsum() / product_profit.sum() * 100).reset_index()
        cumulative_pct.columns = ['Product', 'Cumulative Profit %']
        cumulative_pct['Product %'] = (cumulative_pct.index + 1) / len(cumulative_pct) * 100
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=cumulative_pct['Product %'], 
                                y=cumulative_pct['Cumulative Profit %'],
                                mode='lines+markers', name='Profit Concentration'))
        fig.add_hline(y=80, line_dash="dash", line_color="red", annotation_text="80% of Profit")
        fig.add_vline(x=20, line_dash="dash", line_color="red", annotation_text="20% of Products")
        fig.update_layout(title="Pareto Chart", xaxis_title="Percentage of Products (%)",
                         yaxis_title="Cumulative Profit (%)")
        st.plotly_chart(fig, use_container_width=True)

# Tab 5: Insights
with tab5:
    st.header("Key Insights & Recommendations")
    
    if 'Gross Profit' in filtered_df.columns:
        total_profit = filtered_df['Gross Profit'].sum()
        total_sales = filtered_df['Sales'].sum() if 'Sales' in filtered_df.columns else 0
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Profit", f"${total_profit:,.0f}")
        with col2:
            st.metric("Total Sales", f"${total_sales:,.0f}")
        with col3:
            margin = (total_profit/total_sales*100) if total_sales>0 else 0
            st.metric("Overall Margin", f"{margin:.1f}%")
        with col4:
            st.metric("Transactions", len(filtered_df))
        
        st.subheader("💡 Strategic Recommendations")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.info("🎯 Focus on top 20% profit products")
        with col2:
            st.info("💰 Increase prices on low-margin items")
        with col3:
            st.info("🏭 Renegotiate costs for margin-poor products")

st.markdown("---")
st.caption("📊 Nassau Candy Profitability Analytics Dashboard")
