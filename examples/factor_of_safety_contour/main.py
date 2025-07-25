import os

from src.composite_cylinder_module.config_utils import CompositeCylinderConfig
from src.composite_cylinder_module.vessel_analysis import plot_winding_angle_thickness_contour, run_from_yaml, run_thickness_winding_angle_study

def main(config: dict):

    config: CompositeCylinderConfig = CompositeCylinderConfig(config)

    analyser = config.create_analysers()[""]
    strategy = config.settings.layering_strategy_factory.create(
        config.laminate.get_sweep_layering_strategy()
    )
    angles = config.laminate.get_sweep_angles()
    thicknesses = config.laminate.get_sweep_thicknesses()
    material = config.material.get(
        config.laminate.get_sweep_material_name()
        )
    degrees = config.laminate.get_sweep_degrees()
    load = config.loading.default

    factors, modes = run_thickness_winding_angle_study(angles, thicknesses, material, degrees, analyser, strategy, load)

    fig = plot_winding_angle_thickness_contour(
        factors,
        thicknesses,
        angles,
        config.plotting.x,
        config.plotting.y,
        config.plotting.levels,
        display_failure_colours=config.plotting.display_failure_colours,
        display_failure_transitions=config.plotting.display_failure_transitions,
        modes=modes
    )

    return fig

if __name__ == "__main__":
    base_path = os.path.dirname(os.path.abspath(__file__))
    run_from_yaml(main, base_path)

# End
        