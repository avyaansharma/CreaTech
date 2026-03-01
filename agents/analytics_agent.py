import pandas as pd
import numpy as np
from sklearn.cluster import DBSCAN
from typing import Dict, Any

class AnalyticsAgent:
    """
    Agent 2: Repetition & Similarity Analytics Agent
    Measure design repetition and identify standardizable modules.
    """
    def __init__(self, data_path: str):
        self.df = pd.read_csv(data_path)

    def run_repetition_analysis(self, eps: float = 0.05, min_samples: int = 2) -> Dict[str, Any]:
        results = {}
        total_elements = len(self.df)
        dominant_cluster_elements = 0
        
        # Cluster for each element type
        for etype in self.df['element_type'].unique():
            subset = self.df[self.df['element_type'] == etype].copy()
            if len(subset) == 0: continue
            
            # Features for clustering: Dimensions, Area, Volume
            features = subset[['length', 'width', 'height', 'formwork_area', 'concrete_volume']]
            
            # Normalize features (simple scaling)
            normalized = (features - features.mean()) / (features.std() + 1e-6)
            
            # DBSCAN clustering
            clustering = DBSCAN(eps=eps, min_samples=min_samples).fit(normalized)
            subset['cluster'] = clustering.labels_
            
            # Elements in clusters (excluding noise -1)
            clustered_count = len(subset[subset['cluster'] != -1])
            dominant_cluster_elements += clustered_count
            
            # Standardization candidates: clusters with many elements
            cluster_sizes = subset[subset['cluster'] != -1]['cluster'].value_counts()
            candidates = []
            for cid, size in cluster_sizes.items():
                centroid = subset[subset['cluster'] == cid][['length', 'width', 'height']].mean().to_dict()
                candidates.append({
                    "element_type": etype,
                    "cluster_id": int(cid),
                    "count": int(size),
                    "dimensions": centroid
                })
            
            results[etype] = {
                "total": len(subset),
                "clustered": clustered_count,
                "candidates": candidates
            }

        repetition_index = dominant_cluster_elements / total_elements if total_elements > 0 else 0
        
        return {
            "repetition_index": repetition_index,
            "details": results
        }

if __name__ == "__main__":
    import os
    data_path = "data/mock_bim_data.csv"
    if not os.path.exists(data_path):
        # Fail gracefully if not run from root
        data_path = "../data/mock_bim_data.csv"
    agent = AnalyticsAgent(data_path)

    metrics = agent.run_repetition_analysis()
    print(f"Repetition Index: {metrics['repetition_index']}")
