import os

from src.composite_cylinder_module.vessel_analysis.runner import run_from_yaml
from src.composite_cylinder_module.config_utils.cylinder_config import TwoVesselConfig, CompositeCylinderConfig

from my_plotting import SingleLine, SingleFigure

def main(config: dict):
    
    shell_to_analyse: str = config["shell_to_analyse"]

    config: TwoVesselConfig = TwoVesselConfig(config)

    shell: CompositeCylinderConfig = config.get_shell(shell_to_analyse)

    layers = shell.layers_builder.build()
    analyser = shell.get_analyser()

    load = shell.loading.default

    axial_strains = [
        analyser.strain_computer.compute_global_strains(layup, load)[0, 0]
        for layup in layers
    ]

    plot = config.plotting.default

    line = SingleLine(shell.laminate.get_sweep_angles(), axial_strains, f"{shell_to_analyse.capitalize()} Shell")
    fig = SingleFigure([line], plot.x.to_axis(), plot.y.to_axis())

    fig.show()


if __name__ == "__main__":
    base_path = os.path.dirname(os.path.abspath(__file__))
    run_from_yaml(main, base_path)

# End