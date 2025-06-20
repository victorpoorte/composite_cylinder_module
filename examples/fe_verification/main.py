"""Create a script to analyse the pressure state of a thick cylinder"""

import os

from classical_laminate_theory.layer import create_complete_layers, layer_to_laminate_layer
from src.composite_cylinder_module.config_utils import CompositeCylinderConfig
from src.composite_cylinder_module.vessel_analysis import run_from_yaml
from src.composite_cylinder_module.strain_computers.thick_walled import compute_through_thickness_strains, VesselFactory
from my_plotting import SingleLine, SingleFigure, Axis
from src.composite_cylinder_module.strain_computers.thick_walled.plot_strains import (
    add_fe_data_to_plot,
    plot_through_thickness_strains,
)
from .process_fe_data import CircumferentialExtractionSet, load_data


def main(config_dict: dict):

    config = CompositeCylinderConfig(config_dict)

    layers = create_complete_layers(
        config.laminate.angles,
        config.geometry.thickness,
        config.material.material,
        config.laminate.degrees
    )

    # Define loading
    loading = config.loading.load

    # Create vessel
    vessel_factory = VesselFactory()
    tube = vessel_factory.create_vessel(config.geometry.inner_radius, layers)

    # Solution of the system of equations
    solution = tube.compute_solution_vector(loading)

    # Create laminate layers, for global to local conversion
    laminate_layers = [layer_to_laminate_layer(layer) for layer in layers]

    # Compute local strains 
    local_strains, x_values = compute_through_thickness_strains(
        solution, tube, loading.temperature_delta, laminate_layers
    )

    # Create figure with analytical model results
    figure = plot_through_thickness_strains(
        x_values,
        local_strains,
        SingleLine,
        SingleFigure,
        Axis(**config.plotting.x),
        Axis(**config.plotting.y),
    )

    # Read FE data for verification and add to plot
    fe_path = config_dict["fe_simulation"]["path"]
    file_name = "results.csv"
    data_folder = "data"
    base_path = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(base_path, data_folder, fe_path, file_name)
    fe_data = load_data(file_path, non_linear=False)
    fe_strains = fe_data.get_through_thickness_strain_vectors(
        CircumferentialExtractionSet().create_name(10)
    )

    figure: SingleFigure = add_fe_data_to_plot(
        fe_strains,
        config.laminate.angles,
        figure,
        SingleLine,
    )

    return figure


if __name__ == "__main__":
    base_path = os.path.dirname(os.path.abspath(__file__))
    run_from_yaml(main, base_path)

# End
