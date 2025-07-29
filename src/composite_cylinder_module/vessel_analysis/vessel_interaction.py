
import scipy

from src.composite_cylinder_module.common import Load
from src.composite_cylinder_module.interfaces.protocols import StrainComputer, Layer


def compute_axial_load(inner_load: Load, outer_load: Load, inner_strain_computer: StrainComputer, outer_strain_computer: StrainComputer, inner_layers: list[Layer], outer_layers: list[Layer], lower_bound: float = -1e9, upper_bound: float = 1e9):
    def strain_difference(axial_load: float):

        inner_load.axial_load = axial_load
        outer_load.axial_load = -axial_load

        inner_strains = inner_strain_computer.compute_global_strains(inner_layers,  inner_load)
        outer_strains = outer_strain_computer.compute_global_strains(outer_layers,  outer_load)

        inner_axial_strain = inner_strains[0, 0]
        outer_axial_strain = outer_strains[0, 0]

        return outer_axial_strain - inner_axial_strain

    return scipy.optimize.brentq(strain_difference, lower_bound, upper_bound)
