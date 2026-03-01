import pandas as pd
import numpy as np
from typing import List, Dict, Any, Tuple
from utils.models import STANDARD_PANEL_LIBRARY, Panel

class OptimizationAgent:
    """
    Agent 3: Panel Library Combinatorial Optimization Agent
    Minimizes unique SKUs by selecting the optimal combination of standard panels to form an element.
    """
    def __init__(self, data_path: str):
        self.df = pd.read_csv(data_path)
        # Sort library by area descending (largest first for greedy coverage)
        self.panels = sorted(STANDARD_PANEL_LIBRARY, key=lambda x: x.area, reverse=True)

    def greedy_panel_coverage(self, target_area: float) -> Tuple[List[str], float]:
        """
        Simplistic 1D area-based greedy bin-packing for formwork panels.
        In reality, this would be a 2D cutting-stock problem including dimensions.
        Returns: list of panel SKUs used, and the overage area (waste/overlap).
        """
        remaining_area = target_area
        used_panels = []
        
        # If the target is tiny, use the smallest panel
        if target_area <= 0:
            return [], 0.0
            
        while remaining_area > 0.1: # 0.1m2 tolerance
            # Find the largest panel that fits, or if none fit, the smallest panel that completely covers the remainder
            fitting_panels = [p for p in self.panels if p.area <= remaining_area]
            
            if fitting_panels:
                chosen = fitting_panels[0] # Largest that fits
            else:
                # No panel is smaller than the remaining area. Pick the smallest panel to over-cover it.
                chosen = self.panels[-1] 
                
            used_panels.append(chosen.sku)
            remaining_area -= chosen.area
            
        overage = abs(remaining_area) if remaining_area < 0 else 0.0
        return used_panels, overage

    def optimize_kits(self) -> Dict[str, Any]:
        results = {}
        global_sku_usage = set()
        total_panels_needed = 0
        total_elements = 0
        perfect_coverage_elements = 0 # No overage
        
        for etype in self.df['element_type'].unique():
            subset = self.df[self.df['element_type'] == etype]
            type_total_panels = 0
            type_skus = set()
            
            dim_groups = subset.groupby(['length', 'width', 'height', 'formwork_area']).size().reset_index(name='count')
            
            optimized_kits = []
            
            for _, row in dim_groups.iterrows():
                area = row['formwork_area']
                count = row['count']
                
                # Combinatorial optimization for this dimension signature
                used_skus, overage = self.greedy_panel_coverage(area)
                
                if overage <= 0.2: # 0.2m2 waste tolerance for "perfect" fit
                    perfect_coverage_elements += count
                    
                type_skus.update(used_skus)
                global_sku_usage.update(used_skus)
                
                panels_for_this_type = len(used_skus) * count
                type_total_panels += panels_for_this_type
                total_panels_needed += panels_for_this_type
                total_elements += count
                
                # Format kit string
                kit_composition = {}
                for sku in used_skus:
                    kit_composition[sku] = kit_composition.get(sku, 0) + 1
                    
                optimized_kits.append({
                    "signature_area": float(area),
                    "element_count": int(count),
                    "kit_composition": kit_composition,
                    "overage_waste": float(overage)
                })
            
            results[etype] = {
                "unique_skus_required": len(type_skus),
                "total_panels": type_total_panels,
                "optimized_kits": sorted(optimized_kits, key=lambda x: x['element_count'], reverse=True)[:5] # Top 5 kits
            }
            
        kit_coverage_ratio = perfect_coverage_elements / total_elements if total_elements > 0 else 0
        
        # Optimized SKU Complexity Score
        optimized_sku_complexity = len(global_sku_usage) / total_panels_needed if total_panels_needed > 0 else 1.0
            
        return {
            "global_unique_skus": len(global_sku_usage),
            "kit_coverage_ratio": float(kit_coverage_ratio),
            "optimized_sku_complexity": float(optimized_sku_complexity),
            "total_panels_required": total_panels_needed,
            "details": results
        }

if __name__ == "__main__":
    import os
    data_path = "data/mock_bim_data.csv"
    if not os.path.exists(data_path):
        data_path = "../data/mock_bim_data.csv"
    agent = OptimizationAgent(data_path)
    kits = agent.optimize_kits()
    print(f"Global SKUs used: {kits['global_unique_skus']}")
    print(f"Kit Coverage Ratio: {kits['kit_coverage_ratio']:.2%}")
    print(f"Optimized SKU Complexity: {kits['optimized_sku_complexity']:.4f}")
