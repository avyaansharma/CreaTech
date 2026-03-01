import pandas as pd
import numpy as np
from typing import Dict, Any

class InventoryAgent:
    """
    Agent 5: Inventory & Cost Optimization Agent
    Computes safety stock and cost reductions based on repetition.
    """
    def __init__(self, demand_df: pd.DataFrame, repetition_index: float):
        self.demand_df = demand_df
        self.repetition_index = repetition_index

    def calculate_metrics(self, z_score: float = 1.65) -> Dict[str, Any]:
        """
        Baseline safety stock is based on the variance of demand.
        Standardization (repetition) reduces this variance.
        """
        # Weekly aggregate demand (total area)
        weekly_demand = self.demand_df.groupby('week')['formwork_area'].sum()
        
        baseline_sigma = weekly_demand.std() if len(weekly_demand) > 1 else weekly_demand.mean() * 0.2
        baseline_safety_stock = z_score * baseline_sigma
        
        # Optimized sigma: reduced by the repetition index
        # Assumption: 1 unit of repetition reduces variance by 30% (simulated)
        reduction_factor = 1 - (self.repetition_index * 0.3)
        optimized_sigma = baseline_sigma * reduction_factor
        optimized_safety_stock = z_score * optimized_sigma
        
        inventory_reduction = (baseline_safety_stock - optimized_safety_stock) / (baseline_safety_stock + 1e-6)
        
        # Hypothetical costs
        carrying_cost_per_unit = 50 # $/m2 per year
        cost_reduction = (baseline_safety_stock - optimized_safety_stock) * carrying_cost_per_unit
        
        return {
            "baseline_safety_stock": float(baseline_safety_stock),
            "optimized_safety_stock": float(optimized_safety_stock),
            "inventory_reduction_pct": float(inventory_reduction * 100),
            "estimated_annual_saving": float(cost_reduction),
            "repetition_index": self.repetition_index
        }

if __name__ == "__main__":
    # Mock data for testing
    mock_demand = pd.DataFrame({
        "week": [1, 1, 3, 3, 5, 5],
        "formwork_area": [100, 150, 120, 140, 110, 130]
    })
    agent = InventoryAgent(mock_demand, repetition_index=0.75)
    print(agent.calculate_metrics())
