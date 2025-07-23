from dataclasses import dataclass
from typing import Optional

@dataclass
class TankDimensions:
    radius: float
    length: float

@dataclass
class TankGeometry:
    inner_radius: Optional[float] = None
    thickness: Optional[float] = None
    length: Optional[float] = None
    vacuum_spacing: Optional[float] = None