import os

import scipy

from src.composite_cylinder_module.vessel_analysis.runner import run_from_yaml
from src.composite_cylinder_module.config_utils.cylinder_config import CompositeCylinderConfig, ShellConfig
from src.composite_cylinder_module.strain_computers.computer_adapter import PressureVesselStrainComputerAdapter

from my_plotting import SingleLine, SingleFigure, Axis

def main(config: dict):
    
    config_class = CompositeCylinderConfig(config)

    layering_strategy = config_class.settings.layering_strategy


    inner_shell = config_class.shells.inner
    outer_shell = config_class.shells.outer

    inner_strain_computer = PressureVesselStrainComputerAdapter(
        config_class.settings.strain_computers[0],
        inner_shell.geometry.inner_radius
    )
    outer_strain_computer = PressureVesselStrainComputerAdapter(
        config_class.settings.strain_computers[0],
        outer_shell.geometry.inner_radius
    )

    outer_angles = [65]

    inner_load = inner_shell.loading.load
    outer_load = outer_shell.loading.load

    axial_loads = list()
    for inner_angles in inner_shell.laminate.angles:
        def strain_difference(axial_load):

            inner_load.axial_load = axial_load
            outer_load.axial_load = -axial_load

            inner_layers = layering_strategy.create_complete_layers(
                inner_angles,
                inner_shell.geometry.thickness,
                config_class.material.material,
                inner_shell.laminate.degrees,
            )
            inner_strain = inner_strain_computer.compute_global_strains(inner_layers,  inner_load)[0,0]
            
            
            outer_layers = layering_strategy.create_complete_layers(
                outer_angles,
                outer_shell.geometry.thickness,
                config_class.material.material,
                outer_shell.laminate.degrees,
            )
            outer_strain = outer_strain_computer.compute_global_strains(outer_layers,  outer_load)[0,0]

            return outer_strain - inner_strain

        lower_bound = -1e8
        upper_bound = 1e8
        axial_load = scipy.optimize.brentq(strain_difference, lower_bound, upper_bound)
        axial_loads.append(axial_load)

    

    line = SingleLine(inner_shell.laminate.angles, axial_loads, f"Axial Load")
    fig = SingleFigure([line], Axis(**config_class.plotting.x), Axis(**config_class.plotting.y))
    fig.show()


if __name__ == "__main__":
    base_path = os.path.dirname(os.path.abspath(__file__))
    run_from_yaml(main, base_path)

# End