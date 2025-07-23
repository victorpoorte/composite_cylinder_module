import itertools

from dataclasses import dataclass
from classical_laminate_theory.config_utils.config import CLTConfig, LaminateConfig, _min_max_step_dict_to_array, Sweepable
from classical_laminate_theory.config_utils.config import SettingsConfig
from classical_laminate_theory.failure_criteria.factory import FailureCriteriaFactory
from classical_laminate_theory.failure_analysis.failure_strategy import FailureStrategyInitialiserFactory
from classical_laminate_theory.material_degraders.factory import MaterialDegraderFactory

from ..common import Load, LayeringStrategyFactory, TankGeometry
from classical_laminate_theory.failure_analysis.failure_analyser import FailureAnalyser
from ..strain_computers import PressureVesselStrainComputerAdapter, StrainComputerFactory





def expand_config_combinations(base_config: dict) -> list[dict]:
    sweep_values = {}
    static_values = {}

    for key, val in base_config.items():
        if isinstance(val, dict) and {"min", "max", "step"} <= set(val.keys()):
            sweep_values[key] = _min_max_step_dict_to_array(val)
        else:
            static_values[key] = val

    if not sweep_values:
        return [base_config]  # No sweep — return as-is

    keys = list(sweep_values.keys())
    combos = list(itertools.product(*sweep_values.values()))

    expanded = []
    for combo in combos:
        sweep_part = dict(zip(keys, combo))
        full = {**static_values, **sweep_part}
        expanded.append(full)

    return expanded


class Sweepable(Sweepable):
    initialiser: callable

    @property
    def values(self):
        return [
            self.initialiser(**flat_config)
            for cfg in self._config
            for flat_config in expand_config_combinations(cfg)
        ]

class GeometryConfig(Sweepable):
    initialiser = TankGeometry


class VesselLoadingConfig(Sweepable):
    initialiser = Load


@dataclass
class FigureSettings:
    axis: dict
    levels: list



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
    SHELLS = "shells"

    def __post_init__(self):
        # self._unpack_laminate()
        self._unpack_geometry()
        self._unpack_settings()
        self._unpack_material()
        self._unpack_plotting()

        if self.SHELLS in self._config:
            self.shells = ShellsConfig(self._config[self.SHELLS])
        else:
            self._unpack_laminate()
            self._unpack_loading()
        
        return None
    
    def _unpack_settings(self):

        factory_map = {
            "failure_criteria": FailureCriteriaFactory(),
            "layering_strategy": LayeringStrategyFactory(),
            "strain_computers": StrainComputerFactory(),
            "failure_strategies": FailureStrategyInitialiserFactory(),
            "material_degrader": MaterialDegraderFactory(),
        }

        self.settings = SettingsConfig(
            self._config.get(self.SETTINGS), factory_map=factory_map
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

# TODO: Good morning Victor :)
# * refactor the figure classes, make a FigureSettings class or something
# * refactor the Settings classes, should also be done in CLT
# * refactor the general config classes

# TODO: this here under needs complete reshaping, see chat

@dataclass
class ShellConfig:
    geometry: GeometryConfig
    laminate: LaminateConfig
    loading: VesselLoadingConfig

    @classmethod
    def from_dict(cls, config: dict):
        return cls(
            geometry=GeometryConfig(config.get("geometry", {})),
            loading=VesselLoadingConfig(config.get("loading", {})),
            laminate=LaminateConfig(config.get("laminate", {})),
        )


@dataclass
class ShellsConfig:
    _config: dict

    def __post_init__(self):
        self.inner = ShellConfig.from_dict(self._config.get("inner", {}))
        self.outer = ShellConfig.from_dict(self._config.get("outer", {}))

# End
        