import numpy as np
from typing import Protocol, Any


class LayeringStrategy(Protocol):
    def create_complete_layers(self, angle: float, thickness: float, material: Any, degrees: int): ...

class Laminate(Protocol):
    angles: list[float]
    degrees: bool

class Geometry(Protocol):
    thickness: float

class Material(Protocol):
    material: Any

class Load(Protocol):
    inner_pressure: float

class Loading(Protocol):
    load: Load

class Settings(Protocol):
    layering_strategy: LayeringStrategy

class AnalysisResult(Protocol):
    last_load: Load

class Analyser(Protocol):
    def analyse(self, layers: Any, load: Any) -> AnalysisResult: ...
    def compute_critical_factor(self, layers: Any, load: Any) -> tuple[float, int]: ...

class CompositeCylinderConfig(Protocol):
    geometry: Geometry
    laminate: Laminate
    material: Material
    loading: Loading
    settings: Settings

    def create_analysers(self) -> dict[str, Analyser]: ...

class Layer: ...

class StrainComputer:
    def compute_global_strains(self, layers: list[Layer], load: Load) -> np.ndarray:
        ...
    