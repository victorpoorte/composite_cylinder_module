import os
from common.load import Load
from config_utils.cylinder_config import CompositeCylinderConfig
from vessel_analysis.runner import run_from_yaml

from vessel_analysis.load_analysis_plotting import plot_burst_pressure
from vessel_analysis.sweep_analysis import run_thickness_study, run_winding_angle_study

def main(config: dict):


    config_class = CompositeCylinderConfig(config)

    load = Load(inner_pressure=1.1, outer_pressure=0, axial_load=0, operating_temperature=0, reference_temperature=0)

    plot_type = config["plotting"]["type"]
    analysis_func = run_winding_angle_study if plot_type == "winding_angle" else run_thickness_study

    x_vals, results = analysis_func(config_class, load)

    
    return plot_burst_pressure(
        x_vals,
        results,
        config_class.plotting.x,
        config_class.plotting.y,
    )

if __name__ == "__main__":
    base_path = os.path.dirname(os.path.abspath(__file__))
    run_from_yaml(main, base_path)

# End