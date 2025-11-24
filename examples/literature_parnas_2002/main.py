import os
from src.composite_cylinder_module.common import Load
from src.composite_cylinder_module.config_utils import CompositeCylinderConfig
from src.composite_cylinder_module.vessel_analysis import plot_burst_pressure, run_thickness_study, run_winding_angle_study, run_from_yaml

def main(config: dict):


    config_class = CompositeCylinderConfig(config)


    analysers = config_class.create_analysers()
    layering_strategy = config_class.settings.layering_strategy_factory.create(
        config_class.laminate.get_sweep_layering_strategy()
    )
    angles = config_class.laminate.get_sweep_angles()

    material = config_class.material.get(
        config_class.laminate.get_sweep_material_name()
        )
    degrees = config_class.laminate.get_sweep_degrees()

    load = Load(inner_pressure=1.1, outer_pressure=0, axial_load=0, operating_temperature=0, reference_temperature=0)

    plotting_type_map = {
        "winding_angle": {
            "func": run_winding_angle_study,
            "args": [angles, config_class.laminate.default.layer_thicknesses[0], material, degrees, analysers, layering_strategy, load],
            "x": angles
        },
        "thickness": {
            "func": run_thickness_study,
            "args": [angles, config_class.laminate.get_sweep_thicknesses(), material, degrees, analysers, layering_strategy, load],
            "x": config_class.laminate.get_sweep_thicknesses()
        }
    }

    plot_type = config["plotting"]["type"]
    plot_info = plotting_type_map[plot_type]
    results = plot_info["func"](*plot_info["args"])

    plot_config = config_class.plotting.get_plot()
    return plot_burst_pressure(
        plot_info["x"],
        results,
        plot_config.x._config,
        plot_config.y._config,
    )

if __name__ == "__main__":
    base_path = os.path.dirname(os.path.abspath(__file__))
    run_from_yaml(main, base_path)

# End