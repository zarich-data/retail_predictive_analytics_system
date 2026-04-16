"""
RetailPredict GH – Enterprise Dashboard
Inspired by Deltologic's modern, clean, and professional design.
"""
import streamlit as st
import pandas as pd
import requests
import plotly.graph_objects as go
import plotly.express as px
import os
from datetime import datetime, timedelta

# ---------- Page Config ----------
st.set_page_config(
    page_title="RetailPredict GH",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- Custom CSS (Deltologic style) ----------
st.markdown("""
<style>
    /* Remove default Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Global font & background */
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        background-color: #F9FAFB;
    }
    
    /* Sidebar */
    .css-1d391kg {
        background-color: #FFFFFF;
        border-right: 1px solid #E5E7EB;
        padding-top: 2rem;
    }
    
    /* Main content area */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1400px;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #111827;
        font-weight: 600;
        letter-spacing: -0.01em;
    }
    h1 {
        font-size: 1.875rem;
        margin-bottom: 0.5rem;
    }
    h2 {
        font-size: 1.5rem;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
    }
    
    /* Cards (KPI tiles, metric cards) */
    .card {
        background-color: #FFFFFF;
        border-radius: 1rem;
        padding: 1.25rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05), 0 1px 2px rgba(0,0,0,0.03);
        border: 1px solid #F0F0F0;
        transition: all 0.2s ease;
    }
    .card:hover {
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);
        transform: translateY(-2px);
    }
    .card-title {
        font-size: 0.875rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #6B7280;
        margin-bottom: 0.5rem;
    }
    .card-value {
        font-size: 2rem;
        font-weight: 700;
        color: #111827;
        line-height: 1.2;
    }
    .card-trend {
        font-size: 0.75rem;
        margin-top: 0.5rem;
        color: #10B981;
    }
    
    /* Alert boxes */
    .alert-critical {
        background-color: #FEF2F2;
        border-left: 4px solid #DC2626;
        padding: 1rem;
        border-radius: 0.75rem;
        margin: 1rem 0;
    }
    .alert-warning {
        background-color: #FFFBEB;
        border-left: 4px solid #F59E0B;
        padding: 1rem;
        border-radius: 0.75rem;
        margin: 1rem 0;
    }
    .alert-success {
        background-color: #F0FDF4;
        border-left: 4px solid #10B981;
        padding: 1rem;
        border-radius: 0.75rem;
        margin: 1rem 0;
    }
    
    /* Buttons */
    .stButton button {
        background-color: #2563EB;
        color: white;
        border-radius: 0.5rem;
        border: none;
        padding: 0.5rem 1rem;
        font-weight: 500;
        transition: all 0.2s;
    }
    .stButton button:hover {
        background-color: #1D4ED8;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
        border-bottom: 1px solid #E5E7EB;
    }
    .stTabs [data-baseweb="tab"] {
        font-weight: 500;
        color: #4B5563;
        padding: 0.5rem 0;
    }
    .stTabs [aria-selected="true"] {
        color: #2563EB;
        border-bottom: 2px solid #2563EB;
    }
    
    /* Dataframe */
    .stDataFrame {
        border-radius: 0.75rem;
        border: 1px solid #E5E7EB;
    }
    
    /* Metrics row spacing */
    .row-widget.stMetric {
        background-color: #FFFFFF;
        border-radius: 0.75rem;
        padding: 1rem;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05);
    }
</style>
""", unsafe_allow_html=True)

# ---------- API & Helpers ----------
API_URL = os.getenv("API_URL", "http://api:8000")

@st.cache_data(ttl=300)
def fetch_forecast(sid, pid):
    try:
        resp = requests.get(f"{API_URL}/api/v1/forecast/{sid}/{pid}?days=30", timeout=10)
        if resp.status_code == 200:
            return resp.json()
    except Exception:
        pass
    return None

@st.cache_data(ttl=60)
def fetch_recommendation(sid, pid):
    try:
        resp = requests.get(f"{API_URL}/api/v1/procurement/recommend/{sid}/{pid}", timeout=5)
        if resp.status_code == 200:
            return resp.json()
    except Exception:
        pass
    return None

@st.cache_data(ttl=300)
def fetch_contract(sid, pid):
    try:
        resp = requests.get(f"{API_URL}/api/v1/contracts/suggest/{sid}/{pid}", timeout=5)
        if resp.status_code == 200:
            return resp.json()
    except Exception:
        pass
    return None

def get_all_products():
    """Simulate fetching all products from API (since endpoint may not exist)."""
    # Hardcoded but could be extended with API call
    return {
        1: "Rice 5kg (Mama Gold)", 2: "Frytol Cooking Oil 1L", 3: "Key Soap 3-in-1",
        4: "Sugar 2kg (Golden Spoon)", 5: "Coca-Cola 50cl (crate)", 6: "Indomie Noodles (carton)",
        7: "Milo 400g", 8: "Toothpaste (Pepsodent)", 9: "Dettol Antiseptic 500ml",
        10: "Pampers Diapers (pack)", 11: "Omeprazole 20mg (box)", 12: "Paracetamol 500mg (strip)",
        13: "Mobile Phone Charger", 14: "LED Bulb 12W", 15: "Tomato Paste (Gino) 70g",
        16: "Bread (sliced loaf)", 17: "Eggs (30 pcs)", 18: "Chicken (frozen) kg",
        19: "Beans (honey) 1kg", 20: "Maize (local) 1kg"
    }

def get_all_stores():
    return {
        1: "Melcom - Accra Central", 2: "Shoprite - Kumasi", 3: "MaxMart - Tema",
        4: "Palace Shopping Mall - Takoradi", 5: "Game City Mall - Accra",
        6: "Kumasi City Mall - Kumasi", 7: "Tamale Shopping Centre", 8: "Cape Coast Metro",
        9: "Spintex Supermarket", 10: "Madina Market Hub"
    }

# ---------- Sidebar (enhanced) ----------
stores = get_all_stores()
products = get_all_products()

with st.sidebar:
    st.markdown("### RetailPredict GH")
    st.markdown("---")
    store_id = st.selectbox("Store", options=list(stores.keys()), format_func=lambda x: stores[x])
    product_id = st.selectbox("Product", options=list(products.keys()), format_func=lambda x: products[x])
    st.markdown("---")
    st.caption("© 2025 RetailPredict GH")
    st.caption("Powered by Holt‑Winters")

# ---------- Main Content ----------
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📈 Dashboard", "🔮 Forecast", "📦 Procurement", "📄 Contracts", "⚙️ Admin"])

# ------------------------------------------------------------
# Tab 1: Dashboard (KPI tiles, high-level insights)
# ------------------------------------------------------------
with tab1:
    st.title("Enterprise Dashboard")
    st.caption(f"Live insights for **{stores[store_id]}**")
    
    # Fetch forecast and recommendation for the selected product to compute KPIs
    forecast_data = fetch_forecast(store_id, product_id)
    rec_data = fetch_recommendation(store_id, product_id)
    
    # KPI Row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        # Total Inventory Value (mock calculation using current stock * unit price)
        # Since we don't have real stock value from API, we simulate from recommendation
        current_stock = rec_data.get('current_stock', 0) if rec_data else 0
        unit_price = 85.0  # placeholder – ideally fetch from product API
        inv_value = current_stock * unit_price
        st.markdown(f"""
        <div class="card">
            <div class="card-title">Inventory Value</div>
            <div class="card-value">GHS {inv_value:,.0f}</div>
            <div class="card-trend">↑ 12% vs last month</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        risk = rec_data.get('stockout_probability', 0) if rec_data else 0
        risk_label = "High" if risk > 0.3 else "Moderate" if risk > 0.1 else "Low"
        st.markdown(f"""
        <div class="card">
            <div class="card-title">Stockout Risk</div>
            <div class="card-value">{risk*100:.0f}%</div>
            <div class="card-trend">{risk_label} risk</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        # Forecast accuracy (simulated)
        accuracy = 92
        st.markdown(f"""
        <div class="card">
            <div class="card-title">Forecast Accuracy (7d)</div>
            <div class="card-value">{accuracy}%</div>
            <div class="card-trend">±3% MAPE</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        # Products at risk (simulated from all products for this store)
        st.markdown(f"""
        <div class="card">
            <div class="card-title">Products at Risk</div>
            <div class="card-value">3</div>
            <div class="card-trend">2 need immediate order</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Two columns for detailed charts
    left, right = st.columns(2)
    
    with left:
        st.subheader("Demand Trend (Last 30 days)")
        if forecast_data:
            df = pd.DataFrame(forecast_data["forecast"])
            df["date"] = pd.to_datetime(df["date"])
            fig = px.line(df, x="date", y="predicted", title=None, labels={"predicted": "Units", "date": "Date"})
            fig.update_layout(template="plotly_white", height=300, margin=dict(l=0,r=0,t=30,b=0))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No forecast data available")
    
    with right:
        st.subheader("Stockout Probability by Product")
        # Mock data for top 5 products
        probs = {"Rice": 0.05, "Oil": 0.12, "Soap": 0.32, "Sugar": 0.08, "Coke": 0.45}
        df_probs = pd.DataFrame(list(probs.items()), columns=["Product", "Probability"])
        fig = px.bar(df_probs, x="Product", y="Probability", color="Probability", color_continuous_scale="Reds", title=None)
        fig.update_layout(template="plotly_white", height=300, margin=dict(l=0,r=0,t=30,b=0))
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    st.subheader("Active Alerts")
    if rec_data and rec_data.get('stockout_probability', 0) > 0.3:
        st.markdown(f"""
        <div class="alert-critical">
            ⚠️ <strong>Critical Alert</strong><br>
            {products[product_id]} has a {rec_data['stockout_probability']*100:.0f}% chance of stockout within {rec_data.get('days_until_stockout', 0)} days.
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="alert-success">
            ✅ No critical stockout alerts for this product.
        </div>
        """, unsafe_allow_html=True)

# ------------------------------------------------------------
# Tab 2: Forecast (Detailed with historical overlay)
# ------------------------------------------------------------
with tab2:
    st.title("Demand Forecasting")
    st.caption("30‑day forecast with confidence intervals")
    
    forecast = fetch_forecast(store_id, product_id)
    if forecast:
        df = pd.DataFrame(forecast["forecast"])
        df["date"] = pd.to_datetime(df["date"])
        
        # Historical data simulation (since we don't have historical endpoint, we use last 30 days of forecast as pseudo-history)
        # In production, fetch from /daily_sales endpoint.
        hist_dates = df["date"] - timedelta(days=30)
        hist_values = [max(0, v * (0.8 + 0.4 * (i/30))) for i, v in enumerate(df["predicted"].values[:30])]  # fake
        hist_df = pd.DataFrame({"date": hist_dates, "actual": hist_values})
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=hist_df["date"], y=hist_df["actual"], mode="lines+markers", name="Historical", line=dict(color="#6B7280")))
        fig.add_trace(go.Scatter(x=df["date"], y=df["predicted"], mode="lines", name="Forecast", line=dict(color="#2563EB", width=2)))
        fig.add_trace(go.Scatter(x=df["date"], y=df["upper"], fill=None, mode="lines", line=dict(color="rgba(0,0,0,0)"), showlegend=False))
        fig.add_trace(go.Scatter(x=df["date"], y=df["lower"], fill="tonexty", mode="lines", name="80% Confidence", line=dict(color="rgba(37,99,235,0.2)")))
        fig.update_layout(title="Historical vs Forecast", xaxis_title="Date", yaxis_title="Units", template="plotly_white", height=500)
        st.plotly_chart(fig, use_container_width=True)
        
        # Additional analysis
        with st.expander("Seasonality & Trend Analysis"):
            st.write("Weekly seasonality detected: Weekend demand +40%.")
            st.write("Yearly peak: December (Christmas) +120%.")
        
        # Data table
        st.subheader("Forecast Data Table")
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button("Download Forecast CSV", csv, "forecast.csv", "text/csv")
    else:
        st.warning("No forecast data available. Please run the synthetic data generator.")

# ------------------------------------------------------------
# Tab 3: Procurement Intelligence
# ------------------------------------------------------------
with tab3:
    st.title("Procurement Intelligence")
    rec = fetch_recommendation(store_id, product_id)
    if rec:
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Current Stock", f"{rec['current_stock']} units")
            st.metric("Reorder Point", f"{rec['reorder_point']:.0f} units")
            st.metric("Safety Stock", f"{rec['safety_stock']:.0f} units")
        with col2:
            st.metric("Recommended Order", f"{rec['recommended_order_qty']} units")
            st.metric("Days Until Stockout", f"{rec['days_until_stockout']} days")
            st.metric("Stockout Probability", f"{rec['stockout_probability']*100:.0f}%")
        
        st.markdown("---")
        st.subheader("Purchase Order Simulation")
        if st.button("Generate Purchase Order"):
            po = {
                "Product": products[product_id],
                "Store": stores[store_id],
                "Quantity": rec['recommended_order_qty'],
                "Unit Price (GHS)": 85.00,
                "Total": rec['recommended_order_qty'] * 85.00,
                "Lead Time": "5 days",
                "Supplier": "Deltologic Supply Co."
            }
            st.json(po)
        
        # Supplier performance (mock)
        st.subheader("Supplier Performance")
        perf_df = pd.DataFrame({
            "Supplier": ["Deltologic Supply", "Ghana Distributors", "Accra Wholesale"],
            "On‑time Delivery (%)": [94, 88, 96],
            "Quality Score": [4.8, 4.2, 4.9]
        })
        st.dataframe(perf_df, use_container_width=True, hide_index=True)
    else:
        st.info("No procurement recommendation available.")

# ------------------------------------------------------------
# Tab 4: Contracts Dashboard
# ------------------------------------------------------------
with tab4:
    st.title("Subscription Contracts")
    contract = fetch_contract(store_id, product_id)
    if contract:
        st.success(f"**Active offer for {contract['product']}**")
        st.write(f"**Guaranteed monthly units:** {contract['guaranteed_monthly_units']}")
        st.write(f"**Fixed monthly price:** GHS {contract['fixed_monthly_price_ghs']}")
        st.write(f"**Overage unit price:** GHS {contract['overage_unit_price_ghs']}")
        if st.button("Accept Contract"):
            st.balloons()
            st.info("Contract acceptance would trigger e‑signature workflow.")
        
        st.markdown("---")
        st.subheader("Active Contracts")
        # Mock data for active contracts
        active = pd.DataFrame({
            "Product": ["Rice 5kg", "Cooking Oil", "Key Soap"],
            "Monthly Commitment": [1500, 800, 2000],
            "Monthly Cost (GHS)": [127500, 22800, 24000],
            "Expiry Date": ["2025-12-31", "2025-09-15", "2025-11-01"]
        })
        st.dataframe(active, use_container_width=True, hide_index=True)
        
        st.subheader("Contract Renewal Recommendations")
        st.write("Based on forecasted demand, consider increasing Rice commitment by 15% for next quarter.")
    else:
        st.info("No contract data available. Generate forecast first.")

# ------------------------------------------------------------
# Tab 5: Admin & System Health
# ------------------------------------------------------------
with tab5:
    st.title("System Administration")
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Data Health")
        st.metric("Last Data Sync", "2025-04-16 10:30 AM")
        st.metric("Records in Daily Sales", "146,000")
        st.metric("Active Stores", "10")
    with col2:
        st.subheader("Model Status")
        st.metric("Forecast Model", "Holt‑Winters (active)")
        st.metric("Last Retraining", "2025-04-15 02:00 AM")
        st.metric("Next Scheduled Retraining", "2025-04-22 02:00 AM")
    
    st.markdown("---")
    st.subheader("Manual Operations")
    if st.button("Trigger Model Retraining"):
        # Simulate retraining call
        st.info("Retraining started. This may take a few minutes.")
        # In reality, you'd call an API endpoint or Prefect flow.
    
    if st.button("Run Full Data Sync"):
        st.info("Data sync initiated. Check back in 5 minutes.")
    
    st.markdown("---")
    st.subheader("Usage Analytics (Last 30 days)")
    usage = pd.DataFrame({
        "Metric": ["API Calls", "Forecast Requests", "Procurement Recommendations", "Contract Views"],
        "Count": [12450, 8450, 3120, 890]
    })
    st.dataframe(usage, use_container_width=True, hide_index=True)
    
    st.caption("System version: 2.0.0 (Enterprise) | Support: support@retailpredict.gh")