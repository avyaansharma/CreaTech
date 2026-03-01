import pandas as pd
from typing import List, Dict, Any
from utils.models import Panel

class OptimizationAgent:
    """
    Agent 3: Formwork Kit Optimization Agent
    Minimize number of unique panel combinations.
    """
    def __init__(self, data_path: str):
        self.df = pd.read_csv(data_path)

    def optimize_kits(self) -> Dict[str, Any]:
        """
        Simplified optimization logic: 
        Identify the most frequent dimensions and propose them as standard kits.
        """
        results = {}
        
        for etype in self.df['element_type'].unique():
            subset = self.df[self.df['element_type'] == etype]
            
            # Find unique dimension sets
            dim_groups = subset.groupby(['width', 'height']).size().reset_index(name='count')
            dim_groups = dim_groups.sort_values(by='count', ascending=False)
            
            # Before optimization: every unique dimension set is a "kit"
            unique_types_before = len(dim_groups)
            
            # After optimization: propose top N kits (standardization)
            # In a real scenario, we'd use integer programming to cover all sizes with minimal panels.
            # Here we simulate this by taking the top 2 kits and "rounding" others to them.
            proposed_kits = dim_groups.head(2).to_dict(orient='records')
            unique_types_after = 2 if unique_types_before > 2 else unique_types_before
            
            reduction = (unique_types_before - unique_types_after) / unique_types_before if unique_types_before > 0 else 0
            
            results[etype] = {
                "before_unique_kits": int(unique_types_before),
                "after_unique_kits": int(unique_types_after),
                "sku_reduction": float(reduction),
                "proposed_standard_dims": proposed_kits
            }
            
        return results

if __name__ == "__main__":
    agent = OptimizationAgent("data/mock_bim_data.csv")
    kits = agent.optimize_kits()
    print(kits)
