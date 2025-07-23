import os

from src.composite_cylinder_module.vessel_analysis.runner import run_from_yaml
from src.composite_cylinder_module.config_utils.cylinder_config import CompositeCylinderConfig, ShellConfig
from src.composite_cylinder_module.strain_computers.computer_adapter import PressureVesselStrainComputerAdapter

from my_plotting import SingleLine, SingleFigure, Axis

def main(config: dict):
    
    config_class = CompositeCylinderConfig(config)

    shell_to_analyse: str = config["shell_to_analyse"]

    layering_strategy = config_class.laminate.values[0].layering_strategy

    shell: ShellConfig = getattr(config_class.shells, shell_to_analyse)

    inner_strain_computer = PressureVesselStrainComputerAdapter(
        config_class.settings.strain_computers[0],
        shell.geometry.inner_radius
    )

    strains = list()
    for angle in shell.laminate.angles:
        inner_layers = layering_strategy.create_complete_layers(
            angle,
            shell.geometry.thickness,
            config_class.material.material,
            shell.laminate.degrees,
        )
        strains.append(
            inner_strain_computer.compute_global_strains(inner_layers,  shell.loading.load)[0,0]
        )

    line = SingleLine(shell.laminate.angles, strains, f"{shell_to_analyse.capitalize()} Shell")
    fig = SingleFigure([line], Axis(**config_class.plotting.x), Axis(**config_class.plotting.y))

    fig.show()


if __name__ == "__main__":
    base_path = os.path.dirname(os.path.abspath(__file__))
    run_from_yaml(main, base_path)

# End