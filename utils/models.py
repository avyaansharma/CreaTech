from dataclasses import dataclass
from typing import List, Optional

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

@dataclass
class DemandPoint:
    week: int
    element_type: str
    quantity: int
    formwork_area: float
    volume: float
