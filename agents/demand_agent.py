import pandas as pd
import numpy as np

class DemandAgent:
    """
    Agent 4: Schedule-Based Demand Simulation Agent (Advanced)
    Includes overlapping floor execution, curing delays, and active inventory pooling.
    """
    def __init__(self, boq_df: pd.DataFrame):
        self.boq_df = boq_df

    def simulate_advanced_demand(self, floor_cycle_weeks: int = 2, overlap_factor: float = 0.5, cure_weeks: int = 1) -> pd.DataFrame:
        """
        Simulate demand considering that Floor N starts before Floor N-1 is finished (overlap factor).
        Panels from Floor N-1 are locked for `cure_weeks` before they can be reused on Floor N+...
        """
        demand_data = []
        
        for _, row in self.boq_df.iterrows():
            floor = int(row['Floor'])
            etype = row['Element_Type']
            
            # Floor 1 starts at week 1
            # Floor 2 starts at week 1 + (cycle * overlap)
            stagger = floor_cycle_weeks * overlap_factor
            start_week_float = 1 + (floor - 1) * stagger
            start_week = int(np.floor(start_week_float))
            
            # Lock period = cycle working time + curing time
            release_week = start_week + floor_cycle_weeks + cure_weeks
            
            demand_data.append({
                "floor": floor,
                "element_type": etype,
                "start_week": start_week,
                "release_week": release_week,
                "required_panels_est": int(row['Quantity']) * 2, # Rough estimate for simulation scale
                "formwork_area": row['Formwork_Area']
            })
            
        df_demand = pd.DataFrame(demand_data)
        return df_demand

if __name__ == "__main__":
    mock_boq = pd.DataFrame([
        {"Floor": 1, "Element_Type": "Column", "Quantity": 10, "Formwork_Area": 100, "Volume": 20},
        {"Floor": 2, "Element_Type": "Column", "Quantity": 10, "Formwork_Area": 100, "Volume": 20}
    ])
    agent = DemandAgent(mock_boq)
    print(agent.simulate_advanced_demand())
