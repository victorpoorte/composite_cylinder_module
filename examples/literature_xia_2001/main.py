"""Create a script to analyse the pressure state of a thick cylinder"""
import os
import numpy as np

from classical_laminate_theory.layer import create_complete_layers, layer_to_laminate_layer
from src.composite_cylinder_module.config_utils import CompositeCylinderConfig
from my_plotting import SingleLine, SingleFigure, Axis

from src.composite_cylinder_module.strain_computers.thick_walled import VesselFactory
from src.composite_cylinder_module.vessel_analysis import run_from_yaml


def main(config_dict: str):

    config = CompositeCylinderConfig(config_dict)

    # Define vessel loading
    loading = config.loading.default

    vessel_factory = VesselFactory()

    # This could be a location to include the layering strategy
    laminate = config.laminate.default

    layers = create_complete_layers(
        laminate.angles,
        config.geometry.default.thickness,
        config.material.default,
        laminate.degrees,
    )
    tube = vessel_factory.create_vessel(config.geometry.default.inner_radius, layers)

    # Range for radius plotting and data point sampling
    solution = tube.compute_solution_vector(loading)

    line_initialiser = SingleLine
    figure_initialiser = SingleFigure

    radii = np.linspace(tube.inner_radius, tube.outer_radius, num=100)

    laminate_layers = [layer_to_laminate_layer(layer) for layer in layers]

    # Compute the stresses and strains through the thickness of the tube
    global_stresses = np.zeros((6, len(radii)))
    for j, radius in enumerate(radii):
        i, tube_layer = tube.get_layers(radius)
        laminate_layer = laminate_layers[i]
        global_strain = tube_layer.compute_global_strain_vector(
            radius, i, solution, config.loading.default.temperature_delta
        )

        global_stresses[:, j] = (
            np.dot(laminate_layer.C_bar, global_strain) * 1e-6
        )

    # Plotting
    x_values = (radii - tube.inner_radius) / (
        tube.outer_radius - tube.inner_radius
    )
    stress_labels = [
        r"$\sigma_{\theta}$",
        r"$\sigma_{r}$",
        r"$\sigma_{z}$",
        r"$\tau_{dunno1}$",
        r"$\tau_{dunno2}$",
        r"$\tau_{z\theta}$",
    ]
    stress_lines = [
        line_initialiser(x_values, global_stresses[index, :], label)
        for index, label in enumerate(stress_labels)
    ]

    x_axis = Axis(0, 1, 0.2, "R [-]")
    figure_1 = figure_initialiser(
        stress_lines[:2],
        x_axis,
        Axis(0, 500, 100,"Stress [MPa]")
    )
    figure_2 = figure_initialiser(
        [stress_lines[-1]],
        x_axis,
        Axis(-300, 400, 100, "Stress [MPa]")
    )
    figure_3 = figure_initialiser(
        [stress_lines[2]],
        x_axis,
        Axis(-15, 1, 5, "Stress [MPa]")
    )

    return [figure_1, figure_2, figure_3]


if __name__ == "__main__":
    base_path = os.path.dirname(os.path.abspath(__file__))
    run_from_yaml(main, base_path)

# End
