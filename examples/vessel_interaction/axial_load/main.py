import os



from src.composite_cylinder_module.common import Load
from src.composite_cylinder_module.vessel_analysis.vessel_interaction import compute_axial_load
from src.composite_cylinder_module.vessel_analysis.runner import run_from_yaml
from src.composite_cylinder_module.config_utils.cylinder_config import TwoVesselConfig

from classical_laminate_theory.material_degraders.tsai_wu import MaterialDegrader

from my_plotting import SingleLine, SingleFigure


def main(config: dict):

    config_class = TwoVesselConfig(config)

    inner_shell = config_class.inner
    outer_shell = config_class.outer

    material_degrader = MaterialDegrader()

    inner_shell.degrade_materials_transverse(list(inner_shell.material.all.keys()), material_degrader)

    inner_analyser = inner_shell.get_analyser()
    inner_strain_computer = inner_analyser.strain_computer
    outer_analyser = outer_shell.get_analyser()
    outer_strain_computer = outer_analyser.strain_computer

    inner_layers = inner_shell.layers_builder.build()
    outer_layers = outer_shell.layers_builder.build()

    inner_load = inner_shell.loading.default
    outer_load = outer_shell.loading.default

    axial_loads = [
        compute_axial_load(inner_load, outer_load, inner_strain_computer, outer_strain_computer, layer_stack, outer_layers)
        for layer_stack in inner_layers
    ]

    inner_loads = [
        Load(**{**inner_load.to_dict(), "axial_load": axial_load})
        for axial_load in axial_loads
    ]

    inner_failures = [
        inner_analyser.compute_critical_factor(laminate, load)
        for load, laminate in zip(inner_loads, inner_layers) 
    ]
    inner_FoS = [fail[0] for fail in inner_failures]

    for i, y_data in enumerate([axial_loads, inner_FoS]):
        plot = config_class.plotting.get_plot(i)
        line = SingleLine(inner_shell.laminate.get_sweep_angles(), y_data, plot.title)
        fig = SingleFigure([line], plot.x.to_axis(), plot.y.to_axis())

    fig.show()


if __name__ == "__main__":
    base_path = os.path.dirname(os.path.abspath(__file__))
    run_from_yaml(main, base_path)

# End