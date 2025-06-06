
from typing import Protocol
from classical_laminate_theory import create_complete_layers, Lamina

from classical_laminate_theory.clt.layering_strategies import LaminateLayerStrategy
from strain_computers.thick_walled.tubes.layering_strategies import FilamentWoundStrategy


class LayeringStrategy(Protocol):
     def create_complete_layers(self, rotation: float | list[float], layer_thickness: float, material: Lamina, degrees: bool):
        ...


class WindingStrategy:
    layering_pattern = [1, -1, -1, 1]

    @property
    def layers_per_winding_angle(self):
        return len(self.layering_pattern)

    def create_complete_layers(self, rotation: float | list[float], layer_thickness: float, material: Lamina, degrees: bool):
        thicknesses = [
            thickness / self.layers_per_winding_angle
            for thickness in self._item_to_list(layer_thickness)
            for _ in self.layering_pattern
        ]
        return create_complete_layers(
            self._complete_rotations(rotation),
            thicknesses,
            self._complete_layers(material),
            self._complete_layers(degrees)
        )

    @staticmethod
    def _item_to_list(item):
        return [item] if not isinstance(item, list) else item
    
    def _complete_rotations(self, item) -> list:
        return [
            sign * item for item in self._item_to_list(item) for sign in self.layering_pattern
        ]   
    
    def _complete_layers(self, item) -> list:
        return [
            item for item in self._item_to_list(item) for _ in self.layering_pattern
        ]
    
class MultiAngleWoundStrategy():

    def create_complete_layers(self, rotations: list[float], thicknesses: list[float], materials: Lamina, degrees: bool):
        layers = list()
        for rotation, thickness, material in zip(rotations, thicknesses, materials):
            layers += WindingStrategy().create_complete_layers(rotation, thickness, material, degrees)

        return layers
    
class LayeringStrategyFactory():
    _strategies = {
        "Wound": WindingStrategy(),
        "Filament-Wound": FilamentWoundStrategy(),
        "Laminated": LaminateLayerStrategy(),
        "Multi-Angle-Filament-Wound": MultiAngleWoundStrategy(),
    }

    @property
    def available(self):
        return " ,".join(self._strategies.keys())

    def get_layering_strategy(self, strategy: str) -> LayeringStrategy:
        strat = self._strategies.get(strategy)
        if strat is None:
            raise ValueError(
                f"\n{strategy} is an invalid layering strategy...\n"
                + f"Available strategies are: {self.available}"
            )
        return strat