import pandas as pd
from typing import List, Dict
from utils.models import BIMElement, BoQEntry

class DesignParsingAgent:
    """
    Agent 1: Design Parsing Agent
    Transform BIM-like structural data into structured BoQ.
    """
    def __init__(self, data_path: str):
        self.data_path = data_path
        self.df = pd.read_csv(data_path)

    def generate_boq(self) -> pd.DataFrame:
        # Group by Floor and Element_Type
        boq = self.df.groupby(['floor', 'element_type']).agg({
            'element_id': 'count',
            'formwork_area': 'sum',
            'concrete_volume': 'sum'
        }).reset_index()
        
        boq.columns = ['Floor', 'Element_Type', 'Quantity', 'Formwork_Area', 'Volume']
        return boq

if __name__ == "__main__":
    import os
    data_path = "data/mock_bim_data.csv"
    if not os.path.exists(data_path):
        data_path = "../data/mock_bim_data.csv"
    agent = DesignParsingAgent(data_path)

    boq = agent.generate_boq()
    print(boq.head())
