import os

import numpy as np

from classical_laminate_theory import MaterialFactory
from plotting import SingleLine, SingleFigure, Axis
from strain_computers.computer_factory import StrainComputerFactory
from common import Load, LayeringStrategyFactory
from vessel_analysis.runner import run_from_yaml

PA2MPA = 1e-6


def main(config: dict) -> SingleFigure:

    original_radius = config["geometry"]["original_radius"]
    winding_angle = config["geometry"]["winding_angle"]
    degrees = config["geometry"]["degrees"]
    layer_thickness = config["geometry"]["layer_thickness"]
    material = config["geometry"]["material"]
    layering_strategy = config["geometry"]["layering_strategy"]

    # Define loading
    inner_pressure = config["loading"]["inner_pressure"]
    original_load = Load(**config["loading"])

    material_factory = MaterialFactory()
    layer_strategy_factory = LayeringStrategyFactory()
    layering_strategy = layer_strategy_factory.get_layering_strategy(layering_strategy)
    
    layers = layering_strategy.create_complete_layers(
        winding_angle,
        layer_thickness,
        material_factory.create_material(material),
        degrees
    )

    

    # Define computers
    computer_factory = StrainComputerFactory()
    nl_computer = computer_factory.create_strain_computer("thick_walled_non_linear")
    l_computer = computer_factory.create_strain_computer("thick_walled_linear")

    # Compute strains
    l_strains = np.zeros((2, 6, len(layers)))

    nl_strains = nl_computer.compute_global_step_strains(
        layers, original_load, original_radius
    )
    l_strains[1, :, :] = l_computer.compute_global_strains(
        layers, original_load, original_radius
    )


    extraction_layer = 0

    strain_labels = {"0": "z", "1": r"\theta", "2": "r", "5": r"z\theta"}
    figures = list()
    for strain_direction in strain_labels:
        strain_direction = int(strain_direction)
        label = strain_labels.get(str(strain_direction))
        non_linear_line = SingleLine(
            np.linspace(0, inner_pressure, nl_computer.steps + 1) * PA2MPA,
            nl_strains[:, strain_direction, extraction_layer],
            "Non-Linear",
            marker=None,
        )
        linear_line = SingleLine(
            np.array([0, inner_pressure]) * PA2MPA,
            # Take the average of the strain of the mid layers,as the strain of
            # the thick laminate layer is also taken in the middle
            (
                l_strains[:, strain_direction, 1]
                + l_strains[:, strain_direction, 2]
            )
            / 2,
            "Linear",
        )
        figures.append(SingleFigure(
            [linear_line, non_linear_line],
            Axis(None, None, None, "Inner Pressure [MPa]"),
            Axis(None, None, None, r"Strain ($\epsilon_{" + label + r"}$) [-]"),
        ))

    return figures


if __name__ == "__main__":
    base_path = os.path.dirname(os.path.abspath(__file__))
    run_from_yaml(main, base_path)

# End
