import random
import pandas as pd
from typing import List
from utils.models import BIMElement

def generate_mock_bim_data(num_floors: int = 10, elements_per_floor: int = 50) -> List[BIMElement]:
    elements = []
    types = ["Slab", "Beam", "Column", "Wall"]
    
    # We want some repetition, so we'll define a set of "standard" sizes
    standard_sizes = {
        "Column": [(0.4, 0.4, 3.0), (0.5, 0.5, 3.0), (0.6, 0.6, 3.0)],
        "Beam": [(0.3, 0.6, 6.0), (0.4, 0.7, 5.0), (0.3, 0.5, 4.0)],
        "Slab": [(5.0, 5.0, 0.2), (6.0, 4.0, 0.2), (4.0, 4.0, 0.2)],
        "Wall": [(0.2, 3.0, 5.0), (0.2, 3.0, 8.0)]
    }

    for floor in range(1, num_floors + 1):
        for i in range(elements_per_floor):
            etype = random.choice(types)
            # 80% chance to pick a standard size, 20% for a random variation
            if random.random() < 0.8:
                w, h, l = random.choice(standard_sizes[etype])
            else:
                base_w, base_h, base_l = random.choice(standard_sizes[etype])
                w = round(base_w + random.uniform(-0.05, 0.05), 2)
                h = round(base_h + random.uniform(-0.05, 0.05), 2)
                l = round(base_l + random.uniform(-0.2, 0.2), 2)
            
            # Calculate volume and area based on type
            # Simplified formulas
            if etype == "Column":
                volume = w * h * l
                area = 2 * (w + h) * l
            elif etype == "Beam":
                volume = w * h * l
                area = (w + 2 * h) * l # Bottom + 2 sides
            elif etype == "Slab":
                volume = w * h * l
                area = w * h # Bottom face only for BoQ usually
            else: # Wall
                volume = w * h * l
                area = 2 * (h * l) # Two faces
                
            elements.append(BIMElement(
                element_id=f"E-{floor}-{etype}-{i}",
                element_type=etype,
                floor=floor,
                length=l,
                width=w,
                height=h,
                concrete_volume=round(volume, 2),
                formwork_area=round(area, 2)
            ))
    return elements

def save_to_csv(elements: List[BIMElement], path: str):
    import os
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df = pd.DataFrame([e.__dict__ for e in elements])

    df.to_csv(path, index=False)
    print(f"Generated {len(df)} elements and saved to {path}")

if __name__ == "__main__":
    elements = generate_mock_bim_data()
    save_to_csv(elements, "data/mock_bim_data.csv")
