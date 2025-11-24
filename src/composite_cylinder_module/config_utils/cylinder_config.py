import itertools

from dataclasses import dataclass
from classical_laminate_theory.config_utils.config import CLTConfig, _min_max_step_dict_to_array, Sweepable, SettingsConfig, MaterialConfig
from classical_laminate_theory.material_degraders.degrader_protocol import MaterialDegrader

from ..common import Load, LayeringStrategyFactory, TankGeometry
from classical_laminate_theory.failure_analysis.failure_analyser import FailureAnalyser
from ..strain_computers import PressureVesselStrainComputerAdapter, StrainComputerFactory

from my_plotting import Axis


def _unpack_item(hoop_thickness):
    if isinstance(hoop_thickness, dict):
        hoop_thickness = _min_max_step_dict_to_array(hoop_thickness)
        return hoop_thickness

    return hoop_thickness



@dataclass
class GeometryConfig:
    _config: dict

    INNER_RADIUS = "inner_radius"
    THICKNESS = "thickness"
    HOOP_THICKNESS = "hoop_thickness"

    def __post_init__(self):
        self._unpack_radius()

    def _unpack_radius(self):
        self.inner_radius = _unpack_item(self._config.get(self.INNER_RADIUS))

        return self.inner_radius


@dataclass
class VesselLoadingConfig(Sweepable):
    _config: dict

    def __post_init__(self):
        super().__post_init__()
        self.loads = [Load(**cfg) for cfg in self._config if cfg is not None]

    @property
    def values(self):
        return self.loads


@dataclass
class AxisConfig:
    _config: dict

    def to_axis(self) -> Axis:
        return Axis(**self._config)


@dataclass
class PlotConfig:
    title: str
    x: AxisConfig
    y: AxisConfig
    levels: list[float] | None = None
    display_failure_colours: bool = False
    display_failure_transitions: bool = False
    linewidth: float | None = None  # Line width for plot lines (default uses matplotlib default)


@dataclass
class PlottingConfig(Sweepable):
    _config: list[dict]

    AXIS = "axis"
    X = "x"
    Y = "y"
    LEVELS = "levels"
    DISPLAY_FAILURE_COLOURS = "display_failure_colours"
    DISPLAY_FAILURE_TRANSITIONS = "display_failure_transitions"

    def __post_init__(self):
        super().__post_init__()

        if self._config is None:
            return None

        self.plots = [self._parse_plot(plot) for plot in self._config]

    @property
    def values(self) -> list[PlotConfig]:
        return self.plots

    def _parse_plot(self, plot: dict) -> PlotConfig:
        if plot is None: return None

        axis: dict = plot.get(self.AXIS)
        return PlotConfig(
            plot.get("title", ""),
            AxisConfig(axis.get(self.X)),
            AxisConfig(axis.get(self.Y)),
            levels = plot.get(self.LEVELS),
            display_failure_colours=plot.get(self.DISPLAY_FAILURE_COLOURS, False),
            display_failure_transitions=plot.get(self.DISPLAY_FAILURE_TRANSITIONS, False),
        )

    def get_plot(self, index: int = 0) -> PlotConfig:
        return self.plots[index]



class CompositeCylinderConfig(CLTConfig):
    GEOMETRY = "geometry"
    PLOTTING = "plotting"
    SHELLS = "shells"

    def __post_init__(self):
        super().__post_init__()
        self._unpack_geometry()
        self._unpack_settings()
        self._unpack_material()
        self._unpack_plotting()
        self._unpack_loading()

        return None

    def _unpack_settings(self):
        self.settings = SettingsConfig(
            self._config.get(self.SETTINGS),
            layering_strategy_factory=LayeringStrategyFactory(),
            strain_computer_factory=StrainComputerFactory(),
        )

        return  self.settings

    def _unpack_geometry(self):
        self.geometry = GeometryConfig(self._config.get(self.GEOMETRY))

        return self.geometry

    def _unpack_plotting(self):
        self.plotting = PlottingConfig(self._config.get(self.PLOTTING))

        return self.plotting

    def _unpack_loading(self):
        self.loading = VesselLoadingConfig(self._config.get(self.LOADING))

        return self.loading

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

    def get_analyser(self):
        analysers = self.create_analysers()
        if len(analysers) != 1: raise ValueError("Length analysers != 1, get method invalid")
        return analysers[""]


@dataclass
class TwoVesselConfig:
    _config: dict

    SHELLS = "shells"
    INNER = "inner"
    OUTER = "outer"
    MATERIAL = "material"

    def __post_init__(self):
        self._unpack_material()
        self._unpack_outer_shell()
        self._unpack_inner_shell()
        self._unpack_plotting()

    def _unpack_plotting(self):
        self.plotting = PlottingConfig(self._config["plotting"])

    def _unpack_shell(self, shell: str) -> CompositeCylinderConfig:
        return CompositeCylinderConfig(
            {**self._config[self.SHELLS][shell], self.MATERIAL: self.material}
        )

    def _unpack_inner_shell(self) -> CompositeCylinderConfig:
        self.outer = self._unpack_shell(self.OUTER)

        return self.outer

    def _unpack_outer_shell(self) -> CompositeCylinderConfig:
        self.inner = self._unpack_shell(self.INNER)

        return self.inner

    def _unpack_material(self) -> dict:
        self.material = self._config[self.MATERIAL]

        return self.material

    def get_shell(self, shell: str) -> CompositeCylinderConfig:
        return getattr(self, shell)

# End
