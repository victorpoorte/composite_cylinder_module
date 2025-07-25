
from typing import Protocol

class Lamina(Protocol): ...

class Analyser(Protocol):
    def analyse(self): ...

    def compute_critical_factor(self): ...

class Strategy(Protocol):
    def create_complete_layers(self): ...

class Load(Protocol): ...


def run_winding_angle_study(angles: list[float], thickness: float, material: Lamina, degrees: bool, analysers: dict[str, Analyser], layering_strategy: Strategy, load: Load):

    results = {
        key: [
            analyser.analyse(
                layering_strategy.create_complete_layers(
                    angle,
                    [thickness],
                    [material],
                    degrees=degrees,
                ),
                load
            ).last_load.inner_pressure
            for angle in angles
        ]
        for key, analyser in analysers.items()
    }

    return results

def run_thickness_study(angles: list[float], thicknesses: list[float], material: Lamina, degrees: bool, analysers: dict[str, Analyser], layering_strategy: Strategy, load: Load):

    results = {
        key: [
            max(
                analyser.analyse(
                    layering_strategy.create_complete_layers(
                        angle,
                        [thickness],
                        [material],
                        degrees=degrees,
                    ),
                    load
                ).last_load.inner_pressure
            for angle in angles
        ) for thickness in thicknesses]
        for key, analyser in analysers.items()
    }

    return results


def run_thickness_winding_angle_study(angles: list[float], thicknesses: list[float], material: Lamina, degrees: bool, analyser: Analyser, layering_strategy: Strategy, load: Load) -> tuple[list[list[float]], list[list[float]]]:

    results = [
        [
            analyser.compute_critical_factor(
                layering_strategy.create_complete_layers(
                    angle,
                    [thickness],
                    [material],
                    degrees,
                ),
                load
            )
            for thickness in thicknesses
        ]
        for angle in angles
    ]

    safety_factors = [
        [factor[0] for factor in row]
        for row in results
    ]

    failure_modes = [
        [factor[1] for factor in row]
        for row in results
    ]

    return safety_factors, failure_modes



