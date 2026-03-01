import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

from agents.design_parsing_agent import DesignParsingAgent
from agents.analytics_agent import AnalyticsAgent
from agents.optimization_agent import OptimizationAgent
from agents.demand_agent import DemandAgent
from agents.inventory_agent import InventoryAgent
from utils.data_generator import generate_mock_bim_data, save_to_csv

# Page Config
st.set_page_config(page_title="CreaTech | Formwork Optimization", layout="wide")

# Custom CSS for Premium Look
st.markdown("""
<style>
    .main {
        background-color: #0e1117;
        color: #e0e0e0;
    }
    .stMetric {
        background-color: #1e2227;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #3e444e;
    }
    h1, h2, h3 {
        color: #00d4ff;
    }
</style>
""", unsafe_allow_html=True)

st.title("🧠 CreaTech System Architecture")
st.subheader("Automated Formwork Kitting & BoQ Optimization")

# Sidebar - Data Generation
with st.sidebar:
    st.header("Project Controls")
    num_floors = st.slider("Number of Floors", 5, 50, 10)
    elements_per_floor = st.slider("Elements per Floor", 20, 100, 50)
    
    if st.button("🔄 Regenerate Project Data"):
        elements = generate_mock_bim_data(num_floors, elements_per_floor)
        save_to_csv(elements, "data/mock_bim_data.csv")
        st.cache_data.clear() # Clear cache to force UI refresh with new data
        st.success(f"Data Regenerated: {num_floors} Floors, {elements_per_floor} Elements/Floor!")
        st.rerun() # Force immediate rerun to reflect new data

# Initialize Data
data_path = "data/mock_bim_data.csv"
if not os.path.exists(data_path):
    st.info("Initializing first-run data...")
    elements = generate_mock_bim_data(10, 50)
    save_to_csv(elements, data_path)

# Running Agents
@st.cache_data(show_spinner="Running AI Analytics Agents...")
def run_pipeline(path):
    # Agent 1: Parsing
    parser = DesignParsingAgent(path)
    boq_df = parser.generate_boq()
    
    # Agent 2: Analytics
    analytics = AnalyticsAgent(path)
    rep_metrics = analytics.run_repetition_analysis()
    
    # Agent 3: Optimization
    optimizer = OptimizationAgent(path)
    opt_results = optimizer.optimize_kits()
    
    # Agent 4: Demand
    demand_agent = DemandAgent(boq_df)
    demand_df = demand_agent.simulate_demand()
    
    # Agent 5: Inventory
    inv_agent = InventoryAgent(demand_df, rep_metrics['repetition_index'])
    inv_metrics = inv_agent.calculate_metrics()
    
    return boq_df, rep_metrics, opt_results, demand_df, inv_metrics

boq_df, rep_metrics, opt_results, demand_df, inv_metrics = run_pipeline(data_path)

# --- UI LAYOUT ---

# Top Metrics
m1, m2, m3, m4 = st.columns(4)
m1.metric("Repetition Index", f"{rep_metrics['repetition_index']:.2f}", help="Portion of elements in dominant clusters")
m2.metric("Inventory Reduction", f"{inv_metrics['inventory_reduction_pct']:.1f}%", help="Reduction in safety stock")
m3.metric("Est. Annual Savings", f"${inv_metrics['estimated_annual_saving']:,.0f}", help="Based on $50/m2 carrying cost")
m4.metric("Safety Stock (m2)", f"{inv_metrics['optimized_safety_stock']:.1f}", delta=f"-{(inv_metrics['baseline_safety_stock'] - inv_metrics['optimized_safety_stock']):.1f}m²", delta_color="inverse")

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["📊 Analytics & BoQ", "🏗️ Kit Optimization", "📈 Demand & Inventory", "⚙️ Construction KPIs"])

with tab1:
    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown("### Structural BoQ Table")
        st.dataframe(boq_df, use_container_width=True)
    with col2:
        st.markdown("### Element Distribution")
        # Fixed Plotly color scale
        fig = px.pie(boq_df, values='Quantity', names='Element_Type', hole=.4, color_discrete_sequence=px.colors.sequential.Teal)
        st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.markdown("### Formwork Kit Standardization (Agent 3)")
    
    # Display Optimization Results
    types = list(opt_results.keys())
    before = [opt_results[t]['before_unique_kits'] for t in types]
    after = [opt_results[t]['after_unique_kits'] for t in types]
    
    fig_opt = go.Figure(data=[
        go.Bar(name='Original Unique Kits', x=types, y=before, marker_color='#3e444e'),
        go.Bar(name='Standardized Kits', x=types, y=after, marker_color='#00d4ff')
    ])
    fig_opt.update_layout(barmode='group', title="SKU Reduction by Element Type")
    st.plotly_chart(fig_opt, use_container_width=True)
    
    st.markdown("#### Suggested Standard Candidates")
    for etype, details in rep_metrics['details'].items():
        if details['candidates']:
            with st.expander(f"Standard {etype} Modules (Top Candidates)"):
                # Format candidate output more cleanly
                clean_candidates = []
                for idx, cand in enumerate(details['candidates'][:3]):
                    dims = cand['dimensions']
                    clean_candidates.append({
                        "Rank": idx + 1,
                        "Count": cand['count'],
                        "Length (m)": f"{dims['length']:.2f}",
                        "Width (m)": f"{dims['width']:.2f}",
                        "Height (m)": f"{dims['height']:.2f}"
                    })
                st.dataframe(pd.DataFrame(clean_candidates), use_container_width=True)

with tab3:
    st.markdown("### Schedule-Based Demand Simulation (Agent 4)")
    
    # Demand Curve
    weekly_agg = demand_df.groupby('week')['formwork_area'].sum().reset_index()
    fig_demand = px.line(weekly_agg, x='week', y='formwork_area', title="Weekly Formwork Area Demand (m2)", markers=True)
    fig_demand.update_traces(line_color='#00d4ff')
    st.plotly_chart(fig_demand, use_container_width=True)
    
    # Inventory Impact
    st.markdown("### Inventory Carry Cost Reduction (Agent 5)")
    st.info(f"By increasing standardization to a Repetition Index of **{inv_metrics['repetition_index']:.2f}**, we reduce the demand variance (σ) linearly, requiring less safety stock buffer.")
    
    inv_data = pd.DataFrame({
        "Mode": ["Baseline (High Variance)", "Optimized (Low Variance)"],
        "Safety Stock (m2)": [inv_metrics['baseline_safety_stock'], inv_metrics['optimized_safety_stock']]
    })
    fig_inv = px.bar(inv_data, x='Mode', y='Safety Stock (m2)', color='Mode', color_discrete_map={"Baseline (High Variance)":"#3e444e", "Optimized (Low Variance)":"#00d4ff"})
    st.plotly_chart(fig_inv, use_container_width=True)

with tab4:
    st.markdown("### Advanced Construction KPIs")
    
    total_volume = boq_df['Volume'].sum()
    total_area = boq_df['Formwork_Area'].sum()
    
    k1, k2 = st.columns(2)
    with k1:
        st.metric("Total Concrete Volume", f"{total_volume:,.1f} m³")
        st.metric("Total Formwork Area", f"{total_area:,.1f} m²")
    with k2:
        # Formwork to Concrete ratio (efficiency metric)
        fc_ratio = total_area / (total_volume + 1e-6)
        st.metric("Formwork/Concrete Ratio", f"{fc_ratio:.2f} m²/m³", help="Lower usually means more efficient monolithic design")
        
    st.markdown("#### Standardization vs. Customization Cost Split (Estimated)")
    # Assume standardized elements are 30% cheaper to form
    rep_idx = rep_metrics['repetition_index']
    stand_cost = total_area * rep_idx * 20 # $20/m2 for standard
    cust_cost = total_area * (1 - rep_idx) * 35 # $35/m2 for custom
    
    fig_cost = px.pie(values=[stand_cost, cust_cost], names=['Standardized Cost', 'Custom Formwork Cost'], hole=0.5, color_discrete_sequence=['#00d4ff', '#ff4b4b'])
    st.plotly_chart(fig_cost, use_container_width=True)

st.divider()
st.caption("🚀 **CreaTech Insight:** Every 0.1 increase in Repetition Index reduces carrying costs by approximately 3-5% through SKU rationalization.")

