import os

from config_utils.cylinder_config import CompositeCylinderConfig
from vessel_analysis.load_analysis_plotting import plot_winding_angle_thickness_contour
from vessel_analysis.runner import run_from_yaml
from vessel_analysis.sweep_analysis import run_thickness_winding_angle_study

def main(config: dict):

    config: CompositeCylinderConfig = CompositeCylinderConfig(config)

    thicknesses, angles, factors, modes = run_thickness_winding_angle_study(config)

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
        