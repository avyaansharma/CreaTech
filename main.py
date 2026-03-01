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
st.set_page_config(page_title="CreaTech | Advanced Optimization", layout="wide")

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
    h1, h2, h3, h4 {
        color: #00d4ff;
    }
</style>
""", unsafe_allow_html=True)

st.title("🧠 CreaTech Advanced Architecture")
st.subheader("Structural Efficiency & Combinatorial Formwork Optimization")

# Setup session state for live updates
if 'regenerate' not in st.session_state:
    st.session_state.regenerate = False

def trigger_regeneration():
    st.session_state.regenerate = True

# Sidebar - Data Generation
with st.sidebar:
    st.header("Project Controls")
    num_floors = st.slider("Number of Floors", 5, 50, 15, on_change=trigger_regeneration)
    elements_per_floor = st.slider("Elements per Floor", 20, 100, 60, on_change=trigger_regeneration)
    
    st.markdown("---")
    st.header("Simulation Parameters")
    floor_cycle_weeks = st.number_input("Floor Cycle Time (Weeks)", value=2, min_value=1)
    overlap_factor = st.slider("Floor Overlap Factor (%)", 0, 100, 50) / 100.0
    cure_weeks = st.number_input("Formwork Cure/Reuse Delay (Weeks)", value=1, min_value=1)
    
    if st.button("🔄 Regenerate & Simulate") or st.session_state.regenerate:
        elements = generate_mock_bim_data(num_floors, elements_per_floor)
        save_to_csv(elements, "data/mock_bim_data.csv")
        st.cache_data.clear() # Clear cache to force UI refresh with new data
        if st.session_state.regenerate:
             st.session_state.regenerate = False
        else:
             st.success(f"Simulation Updated!")
        st.rerun() # Force immediate rerun to reflect new data

# Initialize Data
data_path = "data/mock_bim_data.csv"
if not os.path.exists(data_path):
    st.info("Initializing first-run data...")
    elements = generate_mock_bim_data(15, 60)
    save_to_csv(elements, data_path)

# Running Agents
@st.cache_data(show_spinner="Running Advanced AI Analytics & Combinatorial Combinations...")
def run_pipeline(path, f_cycle, f_overlap, c_weeks):
    # Agent 1: Parsing
    parser = DesignParsingAgent(path)
    boq_df = parser.generate_boq()
    
    # Agent 2: Advanced Analytics
    analytics = AnalyticsAgent(path)
    eff_metrics = analytics.run_efficiency_analysis()
    
    # Agent 3: Combinatorial Kit Optimization
    optimizer = OptimizationAgent(path)
    opt_results = optimizer.optimize_kits()
    
    # Agent 4: Advanced Demand
    demand_agent = DemandAgent(boq_df)
    demand_df = demand_agent.simulate_advanced_demand(floor_cycle_weeks=f_cycle, overlap_factor=f_overlap, cure_weeks=c_weeks)
    
    # Agent 5: Risk-Adjusted Inventory
    inv_agent = InventoryAgent(demand_df, eff_metrics)
    inv_metrics = inv_agent.calculate_risk_adjusted_metrics()
    
    return boq_df, eff_metrics, opt_results, demand_df, inv_metrics

boq_df, eff_metrics, opt_results, demand_df, inv_metrics = run_pipeline(data_path, floor_cycle_weeks, overlap_factor, cure_weeks)

# --- UI LAYOUT ---

# Top Metrics - Structural Efficiency Suite
st.markdown("### Structural Efficiency Metrics Suite")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Repetition Density", f"{eff_metrics['repetition_density']:.2%}", help="Proportion of elements belonging to dominant repetitive clusters.")
m2.metric("Kit Coverage Ratio", f"{opt_results['kit_coverage_ratio']:.2%}", help="Percentage of elements perfectly covered by standard library panels (<0.2m2 waste).")
m3.metric("Dimensional Entropy", f"{eff_metrics['overall_dimensional_entropy']:.2f}", help="Shannon Entropy of geometric variance. Lower is a more standardized design.")
m4.metric("SKU Complexity Score", f"{opt_results['optimized_sku_complexity']:.4f}", help="Unique Panel SKUs Required / Total Panels Required. Lower means higher standardisation.")

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["📊 Element Analytics", "🧩 Combinatorial Kit Optimization", "📈 Risk-Adjusted Schedule", "⚙️ Construction KPIs"])

with tab1:
    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown("### Dimensional Entropy by Element Type")
        entropy_data = [{"Element": k, "Entropy (bits)": v['entropy']} for k, v in eff_metrics['details'].items()]
        fig_entropy = px.bar(pd.DataFrame(entropy_data), x='Element', y='Entropy (bits)', color='Element', color_discrete_sequence=px.colors.sequential.Teal)
        st.plotly_chart(fig_entropy, use_container_width=True)
        st.caption("Higher entropy indicates high variability in dimensions, requiring customized formwork.")
    with col2:
        st.markdown("### Geometric Signatures")
        sig_data = [{"Element": k, "Unique Signatures": v['unique_geometric_signatures']} for k, v in eff_metrics['details'].items()]
        fig_sig = px.pie(pd.DataFrame(sig_data), values='Unique Signatures', names='Element', hole=.4, color_discrete_sequence=px.colors.sequential.Electric)
        st.plotly_chart(fig_sig, use_container_width=True)

with tab2:
    st.markdown("### Combinatorial Grid Packing (Agent 3)")
    st.write(f"Total Standard Library Panels optimized to build the project: **{opt_results['total_panels_required']:,} units** using just **{opt_results['global_unique_skus']} unique SKUs**.")
    
    # Create an expander for each element type showing the optimal kits
    for etype, data in opt_results['details'].items():
        with st.expander(f"{etype} Standardized Panel Kits (Top 5 Configs)"):
            if not data['optimized_kits']:
                st.write("No standardized kits formed.")
                continue
                
            for i, kit in enumerate(data['optimized_kits']):
                st.markdown(f"**Kit #{i+1}** (Used for {kit['element_count']} elements, {kit['signature_area']:.2f} m² each)")
                
                # Format the composition dictionary nicely
                comp_str = ", ".join([f"{sku} (x{count})" for sku, count in kit['kit_composition'].items()])
                
                k_col1, k_col2 = st.columns([3, 1])
                k_col1.info(f"**Panels Required:** {comp_str}")
                
                waste_color = "normal" if kit['overage_waste'] < 0.5 else "off"
                k_col2.metric("Overage Waste", f"{kit['overage_waste']:.2f} m²", delta_color=waste_color)
                st.markdown("---")

with tab3:
    st.markdown("### Active Peak Demand Simulation (Agent 4)")
    
    # Active curve
    curve_df = pd.DataFrame(inv_metrics['weekly_active_curve'])
    fig_active = px.area(curve_df, x='week', y='active_area', title="Net Active Formwork in Deployment (m²) Considering Curing Delays")
    fig_active.update_traces(line_color='#00d4ff', fillcolor='rgba(0, 212, 255, 0.2)')
    
    # Add peak line
    peak_demand = inv_metrics['peak_active_demand_m2']
    fig_active.add_hline(y=peak_demand, line_dash="dash", line_color="red", annotation_text=f"Peak: {peak_demand:.1f} m²")
    
    st.plotly_chart(fig_active, use_container_width=True)
    
    # Inventory Impact
    st.markdown("### Risk-Adjusted Safety Stock Optimization (Agent 5)")
    st.info(f"By standardizing panels across elements, we can pool inventory. The high Repetition Density allows a **{inv_metrics['inventory_reduction_pct']:.1f}% reduction** in risk-adjusted safety stock against lead-time variability.")
    
    inv_data = pd.DataFrame({
        "Mode": ["Siloed Baseline (Risk Adjusted)", "Pooled Optimized (Risk Adjusted)"],
        "Safety Stock (m2)": [inv_metrics['baseline_safety_stock'], inv_metrics['optimized_safety_stock']]
    })
    fig_inv = px.bar(inv_data, x='Mode', y='Safety Stock (m2)', color='Mode', color_discrete_map={"Siloed Baseline (Risk Adjusted)":"#3e444e", "Pooled Optimized (Risk Adjusted)":"#00d4ff"})
    st.plotly_chart(fig_inv, use_container_width=True)
    
    st.metric("Estimated Holding Cost Savings (Annual)", f"${inv_metrics['estimated_annual_saving']:,.0f}")

with tab4:
    st.markdown("### Core Construction Data")
    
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
