from __future__ import annotations
from dataclasses import dataclass

import numpy as np


@dataclass
class Load:
    inner_pressure: float = 0
    outer_pressure: float = 0
    axial_load: float = 0
    operating_temperature: float = 0
    reference_temperature: float = 0
    factor_tolerance = 1e-3

    def __post_init__(self):

        self.scale_attributes = [
            "inner_pressure",
            "outer_pressure",
            "axial_load",
            "operating_temperature",
            "reference_temperature",
        ]

    @property
    def temperature_delta(self):
        return self.operating_temperature - self.reference_temperature
        
    @property
    def pressure_difference(self) -> float:
        return self.inner_pressure - self.outer_pressure
    
    @property
    def magnitude(self):
        return np.linalg.norm(np.array([
            self.inner_pressure,
            self.outer_pressure,
            self.temperature_delta,
            self.axial_load,
        ]))
    
    def to_dict(self) -> dict:
        return {attr: getattr(self, attr) for attr in self.scale_attributes}

    def scale(self, factor: float) -> Load:
        return Load(
            **{attr: getattr(self, attr) * factor for attr in self.scale_attributes}
        )

    def determine_scaling_factor(self, other: Load) -> float:
        factors = [
            getattr(self, attr) / getattr(other, attr)
            for attr in self.scale_attributes
            if getattr(self, attr) != 0 and getattr(self, attr) is not None
        ]
        if len(factors) == 1:
            return factors[0]
        for factor in factors[1:]:
            if abs(factor - factors[0]) > self.factor_tolerance:
                raise ValueError("Something has gone wrong in the scaling...")
        return factors[0]


def main():
    pass


if __name__ == "__main__":
    main()


# End
