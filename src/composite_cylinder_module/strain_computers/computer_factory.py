from abc import abstractmethod
from typing import Protocol

from classical_laminate_theory.strain_computers import ClassicalLaminateTheoryComputer, StrainComputerFactory
from .thick_walled import (
    LinearThickWalledStrainComputer,
    NonLinearThickWalledStrainComputer,
)
from .thin_walled.strain_computer import ThinWalledVesselStrainComputer

class Load(Protocol):
    ...

class Layer(Protocol):
    ...

class StrainComputer(Protocol):
    @abstractmethod
    def compute_global_strains(
        self,
        layers: list[Layer],
        load: Load,
        radius: float,
    ):
        ...


class StrainComputerFactory(StrainComputerFactory):
    _strain_computers = {
        "thin_walled_linear": ThinWalledVesselStrainComputer(),
        "thick_walled_linear": LinearThickWalledStrainComputer(),
        "thick_walled_non_linear": NonLinearThickWalledStrainComputer(),
        "classical_laminate": ClassicalLaminateTheoryComputer()
    }