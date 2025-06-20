
from src.composite_cylinder_module.interfaces.protocols import CompositeCylinderConfig, Load

def run_winding_angle_study(config: CompositeCylinderConfig, load: Load):

    analysers = config.create_analysers()
    angles = config.laminate.angles

    vessel_configurations = [
        config.settings.layering_strategy.create_complete_layers(
            angle,
            config.geometry.thickness,
            config.material.material,
            degrees=config.laminate.degrees,
        )
        for angle in angles
    ]

    results = {
        key: [
            analyser.analyse(layers, load).last_load.inner_pressure
            for layers in vessel_configurations
        ]
        for key, analyser in analysers.items()
    }

    return angles, results

def run_thickness_study(config_class: CompositeCylinderConfig, load: Load):
    analysers = config_class.create_analysers()
    thicknesses = config_class.geometry.thickness
    angles = config_class.laminate.angles

    results = {
        key: [
            max(
                analyser.analyse(
                    config_class.settings.layering_strategy.create_complete_layers(
                        angle,
                        thickness,
                        config_class.material.material,
                        degrees=config_class.laminate.degrees,
                    ),
                    load
                ).last_load.inner_pressure
            for angle in angles
        ) for thickness in thicknesses]
        for key, analyser in analysers.items()
    }

    return thicknesses, results

def run_thickness_winding_angle_study(config: CompositeCylinderConfig):
    
    analyser = config.create_analysers()[""]
    strategy = config.settings.layering_strategy
    load = config.loading.load

    results = [
        [
            analyser.compute_critical_factor(
                strategy.create_complete_layers(
                    angle,
                    thickness,
                    config.material.material,
                    config.laminate.degrees
                ),
                load
            )
            for thickness in config.geometry.thickness
        ]
        for angle in config.laminate.angles
    ]

    safety_factors = [
        [factor[0] for factor in row]
        for row in results
    ]

    failure_modes = [
        [factor[1] for factor in row]
        for row in results
    ]

    return config.geometry.thickness, config.laminate.angles, safety_factors, failure_modes

