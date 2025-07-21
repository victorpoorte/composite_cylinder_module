from dataclasses import dataclass
from classical_laminate_theory.config_utils.config import CLTConfig, _min_max_step_dict_to_array
from classical_laminate_theory.config_utils.config import SettingsConfig

from ..common import Load, LayeringStrategyFactory
from classical_laminate_theory.failure_analysis.failure_analyser import FailureAnalyser
from ..strain_computers import PressureVesselStrainComputerAdapter, StrainComputerFactory

@dataclass
class GeometryConfig:
    _config: dict

    INNER_RADIUS = "inner_radius"
    THICKNESS = "thickness"
    HOOP_THICKNESS = "hoop_thickness"

    def __post_init__(self):
        self._unpack_radius()
        self._unpack_thickness()
        self._unpack_hoop_thickness()

    def _unpack_radius(self):
        self.inner_radius = self._config.get(self.INNER_RADIUS)

        return self.inner_radius

    def _unpack_thickness(self):
        self.thickness = self._config.get(self.THICKNESS)

        if isinstance(self.thickness, float):
            return self.thickness
        
        if isinstance(self.thickness, dict):
            self.thickness = _min_max_step_dict_to_array(self.thickness)

            return self.thickness
        
    def _unpack_hoop_thickness(self):
        self.hoop_thickness = self._config.get(self.HOOP_THICKNESS)

        if isinstance(self.hoop_thickness, float):
            return self.hoop_thickness
        
        if isinstance(self.hoop_thickness, dict):
            self.hoop_thickness = _min_max_step_dict_to_array(self.hoop_thickness)

            return self.hoop_thickness
        
@dataclass
class VesselLoadingConfig:
    _config: dict

    # Sometimes the loads for the inner and outer vessel are defined
    INNER = "inner"
    OUTER = "outer"

    def __post_init__(self):

        if self._is_inner_and_outer_loads():
            self._unpack_inner_and_outer_loads()

            return None
        
        self._unpack_single_load()

    def _unpack_single_load(self):
        if self._config is not None:
            self.load = Load(**self._config)

    def _unpack_inner_and_outer_loads(self):
        self.inner = Load(**self._config[self.INNER])
        self.outer = Load(**self._config[self.OUTER])

    def _is_inner_and_outer_loads(self):
        return self.INNER in self._config and self.OUTER in self._config

@dataclass
class PlottingConfig:
    _config: dict

    AXIS = "axis"
    X = "x"
    Y = "y"
    LEVELS = "levels"
    DISPLAY_FAILURE_COLOURS = "display_failure_colours"
    DISPLAY_FAILURE_TRANSITIONS = "display_failure_transitions"

    def __post_init__(self):
        if self._config is None:
            return None

        self.axis: dict = self._config.get(self.AXIS, {})
        self.x = self.axis.get(self.X)
        self.y = self.axis.get(self.Y)
        self.levels = self._config.get(self.LEVELS)
        self.display_failure_colours = self._config.get(self.DISPLAY_FAILURE_COLOURS, False)
        self.display_failure_transitions = self._config.get(self.DISPLAY_FAILURE_TRANSITIONS, False)

class CompositeCylinderConfig(CLTConfig):
    GEOMETRY = "geometry"
    PLOTTING = "plotting"

    def __post_init__(self):
        super().__post_init__()

        self._unpack_geometry()
        self._unpack_plotting()
        return None
    
    def _unpack_settings(self):

        self.settings = SettingsConfig(
            self._config.get(self.SETTINGS),
            layering_factory=LayeringStrategyFactory(),
            strain_computer_factory=StrainComputerFactory()
        )
        return 
    
    def _unpack_geometry(self):
        self.geometry = GeometryConfig(self._config.get(self.GEOMETRY))

        return self.geometry
    
    def _unpack_plotting(self):
        self.plotting = PlottingConfig(self._config.get(self.PLOTTING))

    def create_analysers(self)  -> dict[str, FailureAnalyser]:
        return {
            self.settings._create_analyser_labels(
                computer.__str__(), criterion.__str__(), failure_strategy.__str__()
            ): FailureAnalyser(
                PressureVesselStrainComputerAdapter(
                    computer, self.geometry.inner_radius
                ),
                criterion,
                failure_strategy,
            )
            for criterion in self.settings.failure_criteria
            for computer in self.settings.strain_computers
            for failure_strategy in self.settings.failure_strategies
        }
    
    def _unpack_loading(self):
        self.loading = VesselLoadingConfig(self._config.get(self.LOADING))

# End
        