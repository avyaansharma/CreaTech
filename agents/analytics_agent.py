import pandas as pd
import numpy as np
from sklearn.cluster import DBSCAN
from typing import Dict, Any

class AnalyticsAgent:
    """
    Agent 2: Structural Efficiency Metrics Suite
    Replaces basic repetition index with Advanced Metrics.
    """
    def __init__(self, data_path: str):
        self.df = pd.read_csv(data_path)

    def calculate_entropy(self, series: pd.Series, bins: int = 10) -> float:
        """Shannon entropy of a dimensional distribution."""
        counts = np.histogram(series, bins=bins)[0]
        probs = counts / counts.sum()
        probs = probs[probs > 0] # Filter 0s
        return -np.sum(probs * np.log2(probs))

    def run_efficiency_analysis(self, eps: float = 0.05, min_samples: int = 2) -> Dict[str, Any]:
        results = {}
        total_elements = len(self.df)
        dominant_cluster_elements = 0
        total_unique_dims = 0
        
        # Calculate overall dimensional entropy (Length, Width, Height combined)
        # Using volume as a proxy for multi-dimensional variance entropy
        overall_entropy = self.calculate_entropy(self.df['concrete_volume'])
        
        for etype in self.df['element_type'].unique():
            subset = self.df[self.df['element_type'] == etype].copy()
            if len(subset) == 0: continue
            
            # Count unique dimension sets for SKU complexity baseline
            unique_dims = len(subset.groupby(['length', 'width', 'height']))
            total_unique_dims += unique_dims
            
            # Clustering for Repetition Density
            features = subset[['length', 'width', 'height', 'formwork_area']]
            normalized = (features - features.mean()) / (features.std() + 1e-6)
            
            clustering = DBSCAN(eps=eps, min_samples=min_samples).fit(normalized)
            subset['cluster'] = clustering.labels_
            
            clustered_count = len(subset[subset['cluster'] != -1])
            dominant_cluster_elements += clustered_count
            
            # Element Specific Entropy
            etype_entropy = self.calculate_entropy(subset['concrete_volume'])
            
            # Candidates extraction
            cluster_sizes = subset[subset['cluster'] != -1]['cluster'].value_counts()
            candidates = []
            for cid, size in cluster_sizes.items():
                centroid = subset[subset['cluster'] == cid][['length', 'width', 'height']].mean().to_dict()
                candidates.append({
                    "cluster_id": int(cid),
                    "count": int(size),
                    "dimensions": centroid
                })
            
            results[etype] = {
                "total": len(subset),
                "clustered": clustered_count,
                "entropy": float(etype_entropy),
                "unique_geometric_signatures": unique_dims,
                "candidates": candidates
            }

        repetition_density = dominant_cluster_elements / total_elements if total_elements > 0 else 0
        
        # SKU Complexity Score (Baseline): unique geometric signatures / total elements
        # Lower is better (means fewer SKUs service more elements)
        sku_complexity_score = total_unique_dims / total_elements if total_elements > 0 else 1.0
        
        return {
            "repetition_density": repetition_density,
            "overall_dimensional_entropy": float(overall_entropy),
            "sku_complexity_baseline": sku_complexity_score,
            "total_elements": total_elements,
            "details": results
        }

if __name__ == "__main__":
    import os
    data_path = "data/mock_bim_data.csv"
    if not os.path.exists(data_path):
        data_path = "../data/mock_bim_data.csv"
    agent = AnalyticsAgent(data_path)
    metrics = agent.run_efficiency_analysis()
    print(f"Repetition Density: {metrics['repetition_density']}")
    print(f"Dimensional Entropy: {metrics['overall_dimensional_entropy']}")
    print(f"SKU Complexity Baseline: {metrics['sku_complexity_baseline']}")
