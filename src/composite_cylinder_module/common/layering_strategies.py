

from typing import Protocol

from classical_laminate_theory.layer import Layer
from classical_laminate_theory.layering_strategies import LaminateLayerStrategy, LayeringStrategy, LayeringStrategyFactory


class Lamina(Protocol):
    ...

class WindingStrategy:
    layering_pattern = [1, -1, -1, 1]

    @property
    def layers_per_winding_angle(self):
        return len(self.layering_pattern)

    def create_complete_layers(self, rotations: list[float], layer_thicknesses: list[float], materials: list[Lamina], degrees: bool):
        # thicknesses = [
        #     thickness / self.layers_per_winding_angle
        #     for thickness in self._item_to_list(layer_thicknesses)
        #     for _ in self.layering_pattern
        # ]
        return [
            Layer(material, thickness / self.layers_per_winding_angle, pattern * rotation, degrees=degrees)
            for rotation, thickness, material in zip(rotations, layer_thicknesses, materials)
            for pattern in self.layering_pattern 
        ]

    # @staticmethod
    # def _item_to_list(item):
    #     return [item] if not isinstance(item, list) else item
    
    # def _complete_rotations(self, item) -> list:
    #     return [
    #         sign * item for item in self._item_to_list(item) for sign in self.layering_pattern
    #     ]   
    
    # def _complete_layers(self, item) -> list:
    #     return [
    #         item for item in self._item_to_list(item) for _ in self.layering_pattern
    #     ]
    
class MultiAngleWoundStrategy():

    def create_complete_layers(self, rotations: list[float], thicknesses: list[float], materials: Lamina, degrees: bool):
        layers = list()
        for rotation, thickness, material in zip(rotations, thicknesses, materials):
            layers += WindingStrategy().create_complete_layers(rotation, thickness, material, degrees)

        return layers
    
class LayeringStrategyFactory(LayeringStrategyFactory):
    _strategies = {
        "Wound": WindingStrategy(),
        # "Filament-Wound": FilamentWoundStrategy(),
        "Laminated": LaminateLayerStrategy(),
        "Multi-Angle-Filament-Wound": MultiAngleWoundStrategy(),
    }

    @property
    def available(self):
        return " ,".join(self._strategies.keys())

    def create(self, strategy: str) -> LayeringStrategy:
        strat = self._strategies.get(strategy)
        if strat is None:
            raise ValueError(
                f"\n{strategy} is an invalid layering strategy...\n"
                + f"Available strategies are: {self.available}"
            )
        return strat