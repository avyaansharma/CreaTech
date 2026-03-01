from dataclasses import dataclass, field
from typing import List, Optional, Tuple

@dataclass
class BIMElement:
    element_id: str
    element_type: str  # Slab, Beam, Column, Wall
    floor: int
    length: float
    width: float
    height: float
    concrete_volume: float
    formwork_area: float

@dataclass
class BoQEntry:
    floor: int
    element_type: str
    quantity: int
    formwork_area: float
    volume: float

@dataclass
class Panel:
    width: float
    height: float
    sku: str
    area: float = 0.0
    
    def __post_init__(self):
        self.area = self.width * self.height

# Standard Panel Library (e.g., PERI or Doka standard metric sizes)
STANDARD_PANEL_LIBRARY = [
    Panel(2.4, 1.2, "P-24-12"),
    Panel(2.4, 0.6, "P-24-06"),
    Panel(1.2, 1.2, "P-12-12"),
    Panel(1.2, 0.6, "P-12-06"),
    Panel(0.6, 0.6, "P-06-06"),
    Panel(2.4, 0.3, "P-24-03"),
    Panel(1.2, 0.3, "P-12-03")
]

@dataclass
class DemandPoint:
    week: int
    element_type: str
    quantity: int
    formwork_area: float
    volume: float
