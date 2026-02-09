import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
import re

# ============================================================================
# CONFIGURATION & SETUP
# ============================================================================
st.set_page_config(
    page_title="BrickView: Real Estate Analytics Dashboard",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Get the absolute path to the database
import os
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, 'db', 'brickview.db')

# ============================================================================
# THREAD-SAFE DATABASE HELPER
# ============================================================================
def run_query(query, params=None):
    """
    Thread-safe database query helper.
    Creates a fresh connection per query to avoid SQLite thread errors.
    """
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    try:
        df = pd.read_sql(query, conn, params=params if params else [])
        # Parse date columns if present
        if not df.empty:
            if 'Listed_Date' in df.columns:
                df['Listed_Date'] = pd.to_datetime(df['Listed_Date'], errors='coerce')
            if 'Sale_Date' in df.columns:
                df['Sale_Date'] = pd.to_datetime(df['Sale_Date'], errors='coerce')
        return df
    finally:
        conn.close()

# ============================================================================
# DATA LOADING FUNCTIONS
# ============================================================================
@st.cache_data
def load_data(query, params=None):
    """Load data from database with caching (thread-safe)."""
    return run_query(query, params)

@st.cache_data
def load_base_listings():
    """Load the base listings dataframe without any filters."""
    return load_data("SELECT * FROM listings")

@st.cache_data
def load_base_agents():
    """Load the base agents dataframe."""
    return load_data("SELECT * FROM agents")

@st.cache_data
def load_base_buyers():
    """Load the base buyers dataframe."""
    return load_data("SELECT * FROM buyers")

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================
def render_filter_caption(city, property_type, date_range):
    """Display a caption showing the current filter context."""
    city_text = "All Cities" if city == "All" else city
    prop_text = "All Property Types" if property_type == "All" else property_type
    
    if date_range and len(date_range) == 2:
        date_text = f"{date_range[0]} to {date_range[1]}"
    else:
        date_text = "All Dates"
    
    caption = f"📊 **Showing results for:** {city_text} | {prop_text} | {date_text}"
    st.caption(caption)

def render_empty_state(message="No data found for the selected filters. Try widening the date range or selecting 'All'."):
    """Display a standardized empty state message with an icon."""
    st.info(f"📭 {message}")

def get_filtered_listings():
    """Get filtered listings dataframe using consistent logic."""
    base_df = load_base_listings()
    if base_df.empty:
        return base_df
    
    # Apply same filters as apply_filters function
    filtered = base_df.copy()
    
    if city_filter != "All":
        filtered = filtered[filtered['City'] == city_filter]
    
    if property_type_filter != "All":
        filtered = filtered[filtered['Property_Type'] == property_type_filter]
    
    if price_filter != (0, max_price_global):
        filtered = filtered[(filtered['Price'] >= price_filter[0]) & (filtered['Price'] <= price_filter[1])]
    
    if agent_filter != "All":
        filtered = filtered[filtered['Agent_ID'].isin(agent_ids)]
    
    if len(date_filter) == 2:
        start_date, end_date = date_filter
        filtered = filtered[(filtered['Listed_Date'] >= pd.to_datetime(start_date)) & 
                           (filtered['Listed_Date'] <= pd.to_datetime(end_date))]
    
    return filtered

def calculate_kpis():
    """Calculate KPI values for the Overview page."""
    filtered = get_filtered_listings()
    
    total_listings = len(filtered)
    total_cities = filtered['City'].nunique() if not filtered.empty else 0
    avg_price = filtered['Price'].mean() if not filtered.empty else 0
    
    return {
        'total_listings': total_listings,
        'total_cities': total_cities,
        'avg_price': avg_price
    }

def apply_filters(query, table_alias="l"):
    """
    Apply current filters to a SQL query.
    Inserts WHERE clauses BEFORE GROUP BY/ORDER BY for correct SQL syntax.
    """
    conditions = []
    params = []
    
    if city_filter and city_filter != "All":
        conditions.append(f"{table_alias}.City = ?")
        params.append(city_filter)
    
    if property_type_filter and property_type_filter != "All":
        conditions.append(f"{table_alias}.Property_Type = ?")
        params.append(property_type_filter)
    
    if price_filter != (0, max_price_global):
        conditions.append(f"{table_alias}.Price BETWEEN ? AND ?")
        params.extend(price_filter)
    
    if agent_filter and agent_filter != "All":
        conditions.append(f"{table_alias}.Agent_ID IN (SELECT Agent_ID FROM agents WHERE Name = ?)")
        params.append(agent_filter)
    
    if len(date_filter) == 2:
        conditions.append(f"{table_alias}.Listed_Date BETWEEN ? AND ?")
        params.extend([str(d) for d in date_filter])
    
    if conditions:
        where_clause = " AND ".join(conditions)
        
        # Check if WHERE already exists in the query at the top level
        # We need to find WHERE that is not inside a subquery
        if re.search(r'\bWHERE\b', query, re.IGNORECASE):
            # WHERE exists - append with AND before GROUP BY/ORDER BY/LIMIT
            # Find the position of GROUP BY, ORDER BY, or LIMIT
            match = re.search(r'(\s+(?:GROUP\s+BY|ORDER\s+BY|LIMIT))', query, re.IGNORECASE)
            if match:
                insert_pos = match.start()
                query = query[:insert_pos] + " AND " + where_clause + query[insert_pos:]
            else:
                # No GROUP BY/ORDER BY/LIMIT, append at end
                query = query.rstrip() + " AND " + where_clause
        else:
            # No WHERE - insert before GROUP BY/ORDER BY/LIMIT
            match = re.search(r'(\s+(?:GROUP\s+BY|ORDER\s+BY|LIMIT))', query, re.IGNORECASE)
            if match:
                insert_pos = match.start()
                query = query[:insert_pos] + " WHERE " + where_clause + query[insert_pos:]
            else:
                # No GROUP BY/ORDER BY/LIMIT, append at end
                query = query.rstrip() + " WHERE " + where_clause
    
    return query, params

# ============================================================================
# LOAD BASE DATA FOR FILTERS
# ============================================================================
df_listings_base = load_base_listings()
df_agents_base = load_base_agents()

if df_listings_base.empty:
    st.error("No data found in the database. Please run data generation and database setup first.")
    st.stop()

# Get global max price for slider
max_price_global = int(df_listings_base['Price'].max())

# ============================================================================
# SIDEBAR FILTERS
# ============================================================================
st.sidebar.header("🏠 Filters")

# City filter - built from BASE listings (always unfiltered)
city_options = ["All"] + sorted(df_listings_base["City"].unique().tolist())
st.sidebar.write(f"📍 **{len(city_options)-1} cities available**")
city_filter = st.sidebar.selectbox("City", options=city_options, index=0, key="city_select")

# Property Type filter
property_options = ["All"] + sorted(df_listings_base["Property_Type"].unique().tolist())
property_type_filter = st.sidebar.selectbox("Property Type", options=property_options, key="property_select")

# Price Range slider
price_filter = st.sidebar.slider(
    "Price Range ($)",
    min_value=0,
    max_value=max_price_global,
    value=(0, max_price_global),
    key="price_select"
)

# Agent filter - get agent names and IDs
agent_names = ["All"] + sorted(df_agents_base["Name"].unique().tolist())
agent_filter = st.sidebar.selectbox("Agent", options=agent_names, key="agent_select")
agent_ids = df_agents_base[df_agents_base["Name"] == agent_filter]["Agent_ID"].tolist() if agent_filter != "All" else []

# Date Range
min_date = pd.to_datetime(df_listings_base['Listed_Date'].min()).date()
max_date = pd.to_datetime(df_listings_base['Listed_Date'].max()).date()
date_filter = st.sidebar.date_input(
    "Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
    key="date_select"
)

# ============================================================================
# PAGE NAVIGATION
# ============================================================================
st.sidebar.markdown("---")
page = st.sidebar.selectbox(
    "📑 Navigation",
    ["Overview", "Property & Pricing", "Sales & Market", "Agent Performance", "Buyer Insights"]
)

# ============================================================================
# MAIN DASHBOARD
# ============================================================================
st.title("🏠 BrickView: Real Estate Analytics Dashboard")

# Add CSS for better styling
st.markdown("""
<style>
    .stMetric {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 15px;
    }
    .kpi-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        padding: 20px;
        text-align: center;
        margin: 5px;
    }
    .kpi-value {
        font-size: 2em;
        font-weight: bold;
    }
    .kpi-label {
        font-size: 0.9em;
        opacity: 0.9;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# PAGE: OVERVIEW
# ============================================================================
if page == "Overview":
    st.header("📊 Overview Dashboard")
    
    # --- KPI Cards ---
    kpis = calculate_kpis()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="kpi-card" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
            <div class="kpi-value">{kpis['total_listings']:,}</div>
            <div class="kpi-label">📋 Total Listings</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="kpi-card" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
            <div class="kpi-value">{kpis['total_cities']}</div>
            <div class="kpi-label">🏙️ Total Cities</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="kpi-card" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
            <div class="kpi-value">${kpis['avg_price']:,.0f}</div>
            <div class="kpi-label">💰 Avg. Listing Price</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # --- Context Caption ---
    render_filter_caption(city_filter, property_type_filter, date_filter)
    st.markdown("---")
    
    # --- Chart 1: Property Listings by City ---
    st.subheader("📍 Property Listings by City")
    query = """
        SELECT l.City, COUNT(*) as Count 
        FROM listings l 
        JOIN agents a ON l.Agent_ID = a.Agent_ID
        GROUP BY l.City
    """
    query, params = apply_filters(query)
    city_counts = load_data(query, params)
    
    if city_counts.empty:
        render_empty_state()
    else:
        fig = px.bar(
            city_counts, 
            x="City", 
            y="Count", 
            title="Property Listings by City",
            labels={"Count": "Number of Listings"},
            color="Count",
            color_continuous_scale="Viridis",
            hover_data=["City", "Count"]
        )
        fig.update_layout(xaxis_title="City", yaxis_title="Number of Listings")
        st.plotly_chart(fig, use_container_width=True)
    
    # --- Chart 2: Average Price by City ---
    st.subheader("💵 Average Price by City")
    query = """
        SELECT l.City, AVG(l.Price) as Average_Price 
        FROM listings l 
        JOIN agents a ON l.Agent_ID = a.Agent_ID
        GROUP BY l.City
    """
    query, params = apply_filters(query)
    avg_price_by_city = load_data(query, params)
    
    if avg_price_by_city.empty:
        render_empty_state()
    else:
        fig = px.bar(
            avg_price_by_city, 
            x="City", 
            y="Average_Price", 
            title="Average Listing Price by City",
            labels={"Average_Price": "Average Price ($)"},
            color="Average_Price",
            color_continuous_scale="RdYlGn",
            hover_data=["City", "Average_Price"]
        )
        fig.update_layout(xaxis_title="City", yaxis_title="Average Price ($)")
        st.plotly_chart(fig, use_container_width=True)
    
    # --- Chart 3: Property Type Distribution ---
    st.subheader("🏗️ Property Type Distribution")
    query = """
        SELECT l.Property_Type, COUNT(*) as Count 
        FROM listings l 
        JOIN agents a ON l.Agent_ID = a.Agent_ID
        GROUP BY l.Property_Type
    """
    query, params = apply_filters(query)
    property_type_distribution = load_data(query, params)
    
    if property_type_distribution.empty:
        render_empty_state()
    else:
        fig = px.pie(
            property_type_distribution, 
            values="Count", 
            names="Property_Type", 
            title="Property Type Distribution",
            hover_data=["Count"],
            color_discrete_sequence=px.colors.qualitative.Bold
        )
        fig.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig, use_container_width=True)
    
    # --- Chart 4: Monthly Sales Trend ---
    st.subheader("📈 Monthly Sales Trend")
    query = """
        SELECT strftime('%Y-%m', s.Sale_Date) as Month, COUNT(*) as Sales 
        FROM sales s 
        JOIN listings l ON s.Listing_ID = l.Listing_ID 
        JOIN agents a ON l.Agent_ID = a.Agent_ID
        GROUP BY Month
        ORDER BY Month
    """
    query, params = apply_filters(query)
    monthly_sales = load_data(query, params)
    
    if monthly_sales.empty:
        render_empty_state()
    else:
        fig = px.line(
            monthly_sales, 
            x="Month", 
            y="Sales", 
            title="Monthly Sales Trend",
            labels={"Sales": "Number of Sales"},
            markers=True,
            line_shape="spline"
        )
        fig.update_layout(xaxis_title="Month", yaxis_title="Number of Sales")
        st.plotly_chart(fig, use_container_width=True)

# ============================================================================
# PAGE: PROPERTY & PRICING
# ============================================================================
elif page == "Property & Pricing":
    st.header("💰 Property & Pricing Insights")
    
    # Context Caption
    render_filter_caption(city_filter, property_type_filter, date_filter)
    st.markdown("---")
    
    # Chart 1: Average Listing Price by City
    st.subheader("📊 Average Listing Price by City")
    query = """
        SELECT l.City, AVG(l.Price) AS Average_Listing_Price 
        FROM listings l 
        JOIN agents a ON l.Agent_ID = a.Agent_ID
    """
    query, params = apply_filters(query)
    query += " GROUP BY l.City"
    df = load_data(query, params)
    
    if df.empty:
        render_empty_state()
    else:
        fig = px.bar(
            df,
            x="City",
            y="Average_Listing_Price",
            title="Average Listing Price by City",
            color="Average_Listing_Price",
            color_continuous_scale="Blues",
            hover_data=["City", "Average_Listing_Price"]
        )
        fig.update_layout(yaxis_tickformat='$,.0f')
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(df.style.format({"Average_Listing_Price": "${:,.2f}"}), use_container_width=True)
    
    # Chart 2: Average Price per Sqft by Property Type
    st.subheader("📐 Average Price per Sqft by Property Type")
    query = """
        SELECT l.Property_Type, AVG(l.Price / l.Area_sqft) AS Average_Price_per_Sqft 
        FROM listings l 
        JOIN agents a ON l.Agent_ID = a.Agent_ID
    """
    query, params = apply_filters(query)
    query += " GROUP BY l.Property_Type"
    df = load_data(query, params)
    
    if df.empty:
        render_empty_state()
    else:
        fig = px.bar(
            df,
            x="Property_Type",
            y="Average_Price_per_Sqft",
            title="Average Price per Square Foot by Property Type",
            color="Average_Price_per_Sqft",
            color_continuous_scale="Greens"
        )
        fig.update_layout(yaxis_tickformat='$,.2f')
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(df.style.format({"Average_Price_per_Sqft": "${:,.2f}"}), use_container_width=True)
    
    # Chart 3: Furnishing Status vs Price
    st.subheader("🛋️ Furnishing Status vs Price")
    query = """
        SELECT pa.Furnishing_Status, AVG(l.Price) AS Average_Price 
        FROM property_attributes pa 
        JOIN listings l ON pa.Listing_ID = l.Listing_ID 
        JOIN agents a ON l.Agent_ID = a.Agent_ID
    """
    query, params = apply_filters(query)
    query += " GROUP BY pa.Furnishing_Status"
    df = load_data(query, params)
    
    if df.empty:
        render_empty_state()
    else:
        fig = px.bar(
            df,
            x="Furnishing_Status",
            y="Average_Price",
            title="Average Price by Furnishing Status",
            color="Average_Price",
            color_continuous_scale="Oranges"
        )
        fig.update_layout(yaxis_tickformat='$,.0f')
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(df.style.format({"Average_Price": "${:,.2f}"}), use_container_width=True)
    
    # Chart 4: Price Distribution by City (Box Plot)
    st.subheader("📊 Price Distribution by City")
    query = """
        SELECT l.City, l.Price 
        FROM listings l 
        JOIN agents a ON l.Agent_ID = a.Agent_ID
    """
    query, params = apply_filters(query)
    df = load_data(query, params)
    
    if df.empty:
        render_empty_state()
    else:
        fig = px.box(
            df,
            x="City",
            y="Price",
            title="Price Distribution by City",
            color="City",
            points="outliers"
        )
        fig.update_layout(yaxis_tickformat='$,.0f')
        st.plotly_chart(fig, use_container_width=True)

# ============================================================================
# PAGE: SALES & MARKET
# ============================================================================
elif page == "Sales & Market":
    st.header("📈 Sales & Market Insights")
    
    # Context Caption
    render_filter_caption(city_filter, property_type_filter, date_filter)
    st.markdown("---")
    
    # Metric: Average Days on Market by City
    st.subheader("⏱️ Average Days on Market by City")
    query = """
        SELECT l.City, AVG(s.Days_On_Market) AS Average_Days_On_Market 
        FROM sales s 
        JOIN listings l ON s.Listing_ID = l.Listing_ID 
        JOIN agents a ON l.Agent_ID = a.Agent_ID
    """
    query, params = apply_filters(query)
    query += " GROUP BY l.City"
    df = load_data(query, params)
    
    if df.empty:
        render_empty_state()
    else:
        fig = px.bar(
            df,
            x="City",
            y="Average_Days_On_Market",
            title="Average Days on Market by City",
            color="Average_Days_On_Market",
            color_continuous_scale="RdYlBu_r"
        )
        fig.update_layout(yaxis_title="Average Days")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(df.style.format({"Average_Days_On_Market": "{:.1f} days"}), use_container_width=True)
    
    # Chart: Monthly Sales Trend
    st.subheader("📅 Monthly Sales Trend")
    query = """
        SELECT strftime('%Y-%m', s.Sale_Date) as Month, COUNT(*) as Sales 
        FROM sales s 
        JOIN listings l ON s.Listing_ID = l.Listing_ID 
        JOIN agents a ON l.Agent_ID = a.Agent_ID
        GROUP BY Month
        ORDER BY Month
    """
    query, params = apply_filters(query)
    monthly_sales = load_data(query, params)
    
    if monthly_sales.empty:
        render_empty_state()
    else:
        fig = px.line(
            monthly_sales,
            x="Month",
            y="Sales",
            title="Monthly Sales Trend",
            markers=True,
            line_shape="spline"
        )
        # FIX: Use line=dict() for Scatter traces instead of top-level width parameter
        fig.update_traces(line=dict(color='#667eea', width=3))
        st.plotly_chart(fig, use_container_width=True)
    
    # Metric: Sale-to-List Price Ratio
    st.subheader("💹 Sale-to-List Price Ratio by City")
    query = """
        SELECT l.City, AVG(s.Sale_Price / l.Price) AS Sale_to_List_Ratio 
        FROM sales s 
        JOIN listings l ON s.Listing_ID = l.Listing_ID 
        JOIN agents a ON l.Agent_ID = a.Agent_ID
    """
    query, params = apply_filters(query)
    query += " GROUP BY l.City"
    df = load_data(query, params)
    
    if df.empty:
        render_empty_state()
    else:
        fig = px.bar(
            df,
            x="City",
            y="Sale_to_List_Ratio",
            title="Sale-to-List Price Ratio by City",
            color="Sale_to_List_Ratio",
            color_continuous_scale="Viridis"
        )
        fig.update_layout(yaxis_tickformat='.2f')
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(df.style.format({"Sale_to_List_Ratio": "{:.3f}"}), use_container_width=True)
    
    # Metric: Unsold Listings
    st.subheader("🏠 Unsold Listings")
    query = """
        SELECT COUNT(*) AS Unsold_Listings 
        FROM listings l 
        JOIN agents a ON l.Agent_ID = a.Agent_ID 
        WHERE l.Listing_ID NOT IN (SELECT s.Listing_ID FROM sales s)
    """
    query, params = apply_filters(query)
    unsold = load_data(query, params)
    
    if unsold.empty or unsold.iloc[0, 0] == 0:
        st.success("✅ All listings have been sold!")
    else:
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Unsold Listings", unsold.iloc[0, 0])
        with col2:
            total_listings = len(get_filtered_listings())
            if total_listings > 0:
                unsold_pct = (unsold.iloc[0, 0] / total_listings) * 100
                st.metric("Unsold Percentage", f"{unsold_pct:.1f}%")

# ============================================================================
# PAGE: AGENT PERFORMANCE
# ============================================================================
elif page == "Agent Performance":
    st.header("👥 Agent Performance Insights")
    
    # Context Caption
    render_filter_caption(city_filter, property_type_filter, date_filter)
    st.markdown("---")
    
    # Get filtered sales data
    query = """
        SELECT a.Name, a.Agent_ID, s.Sale_ID, s.Sale_Price, s.Days_On_Market 
        FROM listings l 
        JOIN sales s ON l.Listing_ID = s.Listing_ID 
        JOIN agents a ON l.Agent_ID = a.Agent_ID
    """
    query, params = apply_filters(query)
    filtered_df = load_data(query, params)
    
    if filtered_df.empty:
        render_empty_state()
    else:
        # Chart 1: Top Agents by Deals Closed
        st.subheader("🏆 Top Agents by Deals Closed")
        deals_df = (
            filtered_df.groupby(['Name', 'Agent_ID'])['Sale_ID']
            .count()
            .reset_index()
            .rename(columns={'Sale_ID': 'Deals_Closed'})
            .sort_values('Deals_Closed', ascending=False)
            .head(10)
        )
        
        if not deals_df.empty:
            fig = px.bar(
                deals_df,
                x="Deals_Closed",
                y="Name",
                orientation='h',
                title="Top 10 Agents by Deals Closed",
                color="Deals_Closed",
                color_continuous_scale="Blues"
            )
            fig.update_layout(yaxis_title="Agent Name", xaxis_title="Deals Closed")
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(deals_df, use_container_width=True)
        
        # Chart 2: Top Agents by Total Revenue
        st.subheader("💰 Top Agents by Total Revenue")
        revenue_df = (
            filtered_df.groupby(['Name', 'Agent_ID'])['Sale_Price']
            .sum()
            .reset_index()
            .rename(columns={'Sale_Price': 'Total_Revenue'})
            .sort_values('Total_Revenue', ascending=False)
            .head(10)
        )
        
        if not revenue_df.empty:
            fig = px.bar(
                revenue_df,
                x="Total_Revenue",
                y="Name",
                orientation='h',
                title="Top 10 Agents by Total Revenue",
                color="Total_Revenue",
                color_continuous_scale="Greens"
            )
            fig.update_layout(yaxis_title="Agent Name", xaxis_title="Total Revenue ($)")
            fig.update_xaxes(tickformat='$,.0f')
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(revenue_df.style.format({"Total_Revenue": "${:,.2f}"}), use_container_width=True)
        
        # Chart 3: Fastest Closing Agents
        st.subheader("⚡ Fastest Closing Agents")
        closing_df = (
            filtered_df.groupby(['Name', 'Agent_ID'])['Days_On_Market']
            .mean()
            .reset_index()
            .rename(columns={'Days_On_Market': 'Average_Closing_Days'})
            .sort_values('Average_Closing_Days')
            .head(10)
        )
        
        if not closing_df.empty:
            fig = px.bar(
                closing_df,
                x="Average_Closing_Days",
                y="Name",
                orientation='h',
                title="Top 10 Fastest Closing Agents",
                color="Average_Closing_Days",
                color_continuous_scale="Reds_r"
            )
            fig.update_layout(yaxis_title="Agent Name", xaxis_title="Average Days to Close")
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(closing_df.style.format({"Average_Closing_Days": "{:.1f} days"}), use_container_width=True)

# ============================================================================
# PAGE: BUYER INSIGHTS
# ============================================================================
elif page == "Buyer Insights":
    st.header("🛒 Buyer Insights")
    
    # Context Caption
    render_filter_caption(city_filter, property_type_filter, date_filter)
    st.markdown("---")
    
    # Get filtered listing IDs to use for buyer analysis
    filtered_listings = get_filtered_listings()
    
    if filtered_listings.empty:
        render_empty_state()
    else:
        filtered_listing_ids = filtered_listings['Listing_ID'].tolist()
        placeholders = ','.join(['?'] * len(filtered_listing_ids))
        
        # Chart 1: Investor vs End User %
        st.subheader("📊 Investor vs End User Distribution")
        query = f"""
            SELECT Buyer_Type, COUNT(*) * 100.0 / 
                (SELECT COUNT(*) FROM buyers 
                 WHERE Sale_ID IN (SELECT Sale_ID FROM sales WHERE Listing_ID IN ({placeholders}))) 
            AS Percentage 
            FROM buyers 
            WHERE Sale_ID IN (SELECT Sale_ID FROM sales WHERE Listing_ID IN ({placeholders}))
            GROUP BY Buyer_Type
        """
        buyer_type = load_data(query, filtered_listing_ids + filtered_listing_ids)
        
        if buyer_type.empty:
            render_empty_state()
        else:
            fig = px.pie(
                buyer_type,
                values="Percentage",
                names="Buyer_Type",
                title="Buyer Type Distribution",
                color_discrete_sequence=px.colors.qualitative.Set2
            )
            fig.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig, use_container_width=True)
        
        # Chart 2: Average Loan Amount by Buyer Type
        st.subheader("💵 Average Loan Amount by Buyer Type")
        query = f"""
            SELECT Buyer_Type, AVG(Loan_Amount) AS Average_Loan_Amount 
            FROM buyers 
            WHERE Sale_ID IN (SELECT Sale_ID FROM sales WHERE Listing_ID IN ({placeholders}))
            GROUP BY Buyer_Type
        """
        loan_amount = load_data(query, filtered_listing_ids)
        
        if loan_amount.empty:
            render_empty_state()
        else:
            fig = px.bar(
                loan_amount,
                x="Buyer_Type",
                y="Average_Loan_Amount",
                title="Average Loan Amount by Buyer Type",
                color="Buyer_Type",
                color_discrete_sequence=px.colors.qualitative.Bold
            )
            fig.update_layout(yaxis_tickformat='$,.0f')
            st.plotly_chart(fig, use_container_width=True)
            # FIX: Handle NULL/NaN values before formatting currency
            loan_amount["Average_Loan_Amount"] = loan_amount["Average_Loan_Amount"].fillna(0)
            st.dataframe(loan_amount.style.format({"Average_Loan_Amount": "${:,.2f}"}), use_container_width=True)
        
        # Chart 3: Payment Mode Distribution
        st.subheader("💳 Payment Mode Distribution")
        query = f"""
            SELECT Payment_Mode, COUNT(*) AS Count 
            FROM buyers 
            WHERE Sale_ID IN (SELECT Sale_ID FROM sales WHERE Listing_ID IN ({placeholders}))
            GROUP BY Payment_Mode 
            ORDER BY Count DESC
        """
        payment_mode = load_data(query, filtered_listing_ids)
        
        if payment_mode.empty:
            render_empty_state()
        else:
            fig = px.bar(
                payment_mode,
                x="Payment_Mode",
                y="Count",
                title="Payment Mode Distribution",
                color="Count",
                color_continuous_scale="Purples"
            )
            fig.update_layout(xaxis_title="Payment Mode", yaxis_title="Count")
            st.plotly_chart(fig, use_container_width=True)
        
        # Chart 4: Loan-backed vs Non-loan Closing Time
        st.subheader("⏱️ Closing Time: Loan vs Cash Buyers")
        query = f"""
            SELECT b.Loan_Taken, AVG(s.Days_On_Market) AS Average_Closing_Time 
            FROM buyers b 
            JOIN sales s ON b.Sale_ID = s.Sale_ID 
            WHERE s.Listing_ID IN ({placeholders})
            GROUP BY b.Loan_Taken
        """
        closing_time = load_data(query, filtered_listing_ids)
        
        if closing_time.empty:
            render_empty_state()
        else:
            closing_time['Loan_Taken'] = closing_time['Loan_Taken'].map({1: 'Loan', 0: 'Cash'})
            fig = px.bar(
                closing_time,
                x="Loan_Taken",
                y="Average_Closing_Time",
                title="Average Closing Time by Payment Type",
                color="Loan_Taken",
                color_discrete_sequence=px.colors.qualitative.Pastel
            )
            fig.update_layout(xaxis_title="Payment Type", yaxis_title="Average Days")
            st.plotly_chart(fig, use_container_width=True)

# ============================================================================
# FOOTER
# ============================================================================
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666; font-size: 0.8em;'>
        🏠 BrickView Real Estate Analytics Dashboard | Built with Streamlit & Plotly
    </div>
    """,
    unsafe_allow_html=True
)

# ============================================================================
# DATABASE CONNECTION CLEANUP
# ============================================================================
# Note: We keep the connection open for the session
# In production, you might want to implement connection pooling

