import pandas as pd
import numpy as np
from typing import List, Dict, Any
from utils.models import DemandPoint

class DemandAgent:
    """
    Agent 4: Schedule-Based Demand Simulation Agent
    Convert static BoQ into time-series demand.
    """
    def __init__(self, boq_df: pd.DataFrame):
        self.boq_df = boq_df

    def simulate_demand(self, cycle_time_per_floor: int = 2) -> pd.DataFrame:
        """
        Simulate demand over time.
        Each floor 'starts' at week (floor-1) * cycle_time.
        Demand for formwork is needed at the start of each floor's task.
        """
        demand_data = []
        
        for _, row in self.boq_df.iterrows():
            floor = int(row['Floor'])
            etype = row['Element_Type']
            start_week = (floor - 1) * cycle_time_per_floor + 1
            
            demand_data.append({
                "week": start_week,
                "element_type": etype,
                "quantity": row['Quantity'],
                "formwork_area": row['Formwork_Area'],
                "volume": row['Volume'],
                "floor": floor
            })
            
        df_demand = pd.DataFrame(demand_data)
        return df_demand

if __name__ == "__main__":
    # Mock BoQ for testing
    mock_boq = pd.DataFrame([
        {"Floor": 1, "Element_Type": "Column", "Quantity": 10, "Formwork_Area": 100, "Volume": 20},
        {"Floor": 2, "Element_Type": "Column", "Quantity": 10, "Formwork_Area": 100, "Volume": 20}
    ])
    agent = DemandAgent(mock_boq)
    print(agent.simulate_demand())
