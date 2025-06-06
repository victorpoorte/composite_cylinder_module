from abc import abstractmethod
from dataclasses import dataclass
from functools import partial
from typing import Protocol

import numpy as np
import pandas as pd


INTEGRATION_POINTS = 3


class Orientation(Protocol):
    def compute_global_strains(local_strain: np.ndarray) -> np.ndarray:
        ...


class OutputVariables:
    STRESS_11 = "S11"
    STRESS_22 = "S22"
    STRESS_33 = "S33"
    STRESS_12 = "S12"
    STRESS_13 = "S13"
    STRESS_23 = "S23"

    STRAIN_11: str
    STRAIN_22: str
    STRAIN_33: str
    STRAIN_12: str
    STRAIN_13: str
    STRAIN_23: str


class LinearOutputVariables(OutputVariables):
    STRAIN_11 = "E11"
    STRAIN_22 = "E22"
    STRAIN_33 = "E33"
    STRAIN_12 = "E12"
    STRAIN_13 = "E13"
    STRAIN_23 = "E23"


class NonLinearOutputVariables(OutputVariables):
    STRAIN_11 = "LE11"
    STRAIN_22 = "LE22"
    STRAIN_33 = "LE33"
    STRAIN_12 = "LE12"
    STRAIN_13 = "LE13"
    STRAIN_23 = "LE23"


class ComputedVariables:
    STRAIN_X = "LE_X"
    STRAIN_Y = "LE_Y"
    STRAIN_Z = "LE_Z"
    STRAIN_YZ = "LE_YZ"
    STRAIN_XZ = "LE_XZ"
    STRAIN_XY = "LE_XY"


class DataSchema:
    SET_NAME = "set_name"
    INTEGRATION_POINT = "integration_point"
    TIME = "time"
    ORIENTATION = "orientation"
    THICKNESS = "thickness"


class ExtractionSet:
    @abstractmethod
    def create_name(self, *args, **kwargs) -> str:
        pass


class CircumferentialExtractionSet(ExtractionSet):
    def create_name(self, index: str) -> str:
        return f"EXTRACT-CIRCUM-EL-{index}"


@dataclass
class FEData:
    _data: pd.DataFrame
    non_linear: bool = True

    def __post_init__(self):
        if self.non_linear:
            self.output_variables = NonLinearOutputVariables()
            return None
        self.output_variables = LinearOutputVariables()

    @property
    def sets(self) -> list[str]:
        return set(self._data[DataSchema.SET_NAME])

    @property
    def time_steps(self) -> list[float]:
        return sorted(list(set(self._data[DataSchema.TIME])))

    @property
    def integration_points(self) -> list[int]:
        return set(self._data[DataSchema.INTEGRATION_POINT])

    @property
    def _final_value(self) -> pd.DataFrame:
        mask = self._data[DataSchema.TIME] == 1.0
        return self._data[mask]

    @property
    def strain_variables(self) -> list[str]:
        return [
            self.output_variables.STRAIN_11,
            self.output_variables.STRAIN_22,
            self.output_variables.STRAIN_33,
            self.output_variables.STRAIN_13,
            self.output_variables.STRAIN_23,
            self.output_variables.STRAIN_12,
        ]

    def get_final_value(
        self, set_name: str, variable: str, integration_point: int
    ) -> float:
        mask = (self._data[DataSchema.SET_NAME] == set_name) & (
            self._data[DataSchema.INTEGRATION_POINT] == integration_point
        )
        return self._final_value.loc[mask][variable].iloc[0]

    def get_timestep_values(
        self, set_name: str, variable: str, integration_point: int
    ) -> list[float]:
        mask = (self._data[DataSchema.SET_NAME] == set_name) & (
            self._data[DataSchema.INTEGRATION_POINT] == integration_point
        )
        return self._data.loc[mask][variable].tolist()

    @property
    def inner_extraction_data(self):
        extraction_set = list(self.sets)[int(len(self.sets) / 2)]
        mask = (self._data[DataSchema.SET_NAME] == extraction_set) & (
            self._data[DataSchema.INTEGRATION_POINT] == 1
        )
        return self._data.loc[mask]

    @property
    def inner_tangential_strains(self) -> pd.DataFrame:
        return self.inner_extraction_data[ComputedVariables.STRAIN_Y]

    @property
    def inner_out_of_plane_strains(self) -> pd.DataFrame:
        return self.inner_extraction_data[self.output_variables.STRAIN_33]

    def inner_radius_change(self, initial_radius: float) -> list[float]:
        return initial_radius * self.inner_tangential_strains

    def set_layer_rotations(self, rotations: list[float]) -> pd.DataFrame:
        self._data[DataSchema.ORIENTATION] = self._data.apply(
            lambda x: rotations[
                (x[DataSchema.INTEGRATION_POINT] - 1) // INTEGRATION_POINTS
            ],
            axis=1,
        )
        return self._data[DataSchema.ORIENTATION]

    def set_layer_thicknesses(self, thicknesses: list[float]) -> pd.DataFrame:
        self._data[DataSchema.THICKNESS] = self._data.apply(
            lambda x: thicknesses[
                (x[DataSchema.INTEGRATION_POINT] - 1) // INTEGRATION_POINTS
            ],
            axis=1,
        )
        return self._data[DataSchema.ORIENTATION]

    def compute_global_strains(self) -> pd.DataFrame:
        global_strains_df = self._data.apply(
            partial(
                calculate_global_strains,
                output_variables=self.output_variables,
            ),
            axis=1,
        )
        self._data = pd.concat([self._data, global_strains_df], axis=1)
        return self._data

    def get_through_thickness_strain_vectors(
        self, set_name: str
    ) -> np.ndarray:
        return np.array(
            [
                [
                    self.get_final_value(
                        set_name,
                        variables,
                        ip,
                    )
                    for ip in self.integration_points
                ]
                for variables in self.strain_variables
            ]
        )


def calculate_global_strains(
    row: pd.DataFrame, output_variables: OutputVariables
):
    orientation = Orientation(row[DataSchema.ORIENTATION])
    local_strain = create_strain_vector(row, output_variables)
    global_strain = orientation.compute_global_strains(local_strain)
    return pd.Series(
        {
            ComputedVariables.STRAIN_X: global_strain[0],
            ComputedVariables.STRAIN_Y: global_strain[1],
            ComputedVariables.STRAIN_Z: global_strain[2],
            ComputedVariables.STRAIN_YZ: global_strain[3],
            ComputedVariables.STRAIN_XZ: global_strain[4],
            ComputedVariables.STRAIN_XY: global_strain[5],
        }
    )


def create_strain_vector(
    row: pd.DataFrame, output_variables: OutputVariables
) -> np.ndarray:
    return np.array(
        [
            row[output_variables.STRAIN_11],
            row[output_variables.STRAIN_22],
            row[output_variables.STRAIN_33],
            row[output_variables.STRAIN_23],
            row[output_variables.STRAIN_13],
            row[output_variables.STRAIN_12],
        ]
    )


def load_data(path: str, non_linear: bool = True) -> FEData:
    return FEData(pd.read_csv(path, delimiter=";"), non_linear=non_linear)


def main():
    pass


if __name__ == "__main__":
    main()


# End
