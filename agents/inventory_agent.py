import pandas as pd
import numpy as np
from typing import Dict, Any

class InventoryAgent:
    """
    Agent 5: Risk-Adjusted Inventory & Cost Optimization Agent
    Calculates dynamic active inventory pooling and risk-adjusted safety stock.
    """
    def __init__(self, demand_df: pd.DataFrame, metrics: Dict[str, Any]):
        self.demand_df = demand_df
        # Extract new metrics
        self.repetition_density = metrics.get('repetition_density', 0.5)
        self.sku_complexity = metrics.get('sku_complexity_baseline', 1.0)
        
    def calculate_risk_adjusted_metrics(self, z_score: float = 1.65, lead_time_mean: np.int32 = 2, lead_time_std: float = 1.5) -> Dict[str, Any]:
        """
        Calculates Net Active Demand week over week.
        Net Active Area = sum(Area of floors currently active/curing)
        """
        max_week = self.demand_df['release_week'].max()
        
        weekly_active = []
        for week in range(1, max_week + 1):
            # Active if started and hasn't released yet
            active = self.demand_df[(self.demand_df['start_week'] <= week) & (self.demand_df['release_week'] > week)]
            active_area = active['formwork_area'].sum()
            weekly_active.append({"week": week, "active_area": active_area})
            
        df_weekly = pd.DataFrame(weekly_active)
        
        # Peak Area requires full coverage
        peak_demand_area = df_weekly['active_area'].max() if not df_weekly.empty else 100.0
        
        # Baseline Safety Stock includes risk of lead time delay
        # If panels are held up, we need buffer.
        # Variance of lead time demand = (avg_demand * std_lead_time^2) + (avg_lead_time * std_demand^2)
        avg_weekly_demand = df_weekly['active_area'].mean() if not df_weekly.empty else 10.0
        std_weekly_demand = df_weekly['active_area'].std() if not df_weekly.empty and len(df_weekly) > 1 else avg_weekly_demand * 0.2
        
        variance_of_lead_time_demand = (avg_weekly_demand * (lead_time_std**2)) + (lead_time_mean * (std_weekly_demand**2))
        std_lead_time_demand = np.sqrt(variance_of_lead_time_demand)
        
        baseline_safety_stock = z_score * std_lead_time_demand
        
        # Optimization: High Repetition Density means we can pool safety stock across element types.
        # If every element uses standard panels (Low SKU Complexity), variance is smoothed linearly across the project.
        pooling_factor = self.repetition_density * (1 - self.sku_complexity) 
        # Cap pooling benefit at 60% reduction
        pooling_factor = min(max(pooling_factor, 0.0), 0.6) 
        
        optimized_safety_stock = baseline_safety_stock * (1 - pooling_factor)
        
        inventory_reduction = (baseline_safety_stock - optimized_safety_stock) / (baseline_safety_stock + 1e-6)
        
        carrying_cost_per_unit = 50 # $/m2 per year
        cost_reduction = (baseline_safety_stock - optimized_safety_stock) * carrying_cost_per_unit
        
        # Save weekly curve for UI
        weekly_curve = df_weekly.to_dict(orient='records')
        
        return {
            "peak_active_demand_m2": float(peak_demand_area),
            "baseline_safety_stock": float(baseline_safety_stock),
            "optimized_safety_stock": float(optimized_safety_stock),
            "inventory_reduction_pct": float(inventory_reduction * 100),
            "estimated_annual_saving": float(cost_reduction),
            "weekly_active_curve": weekly_curve
        }

if __name__ == "__main__":
    # Mock data
    mock_demand = pd.DataFrame({
        "floor": [1, 2],
        "start_week": [1, 2],
        "release_week": [4, 5],
        "formwork_area": [100, 100]
    })
    agent = InventoryAgent(mock_demand, {"repetition_density": 0.8, "sku_complexity_baseline": 0.2})
    print(agent.calculate_risk_adjusted_metrics())
