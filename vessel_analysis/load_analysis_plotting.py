from typing import Protocol
import numpy as np

from classical_laminate_theory.clt.failure_criteria.failure_criterion_protocol import FailureMode, FailureType
from plotting import SingleFigure, Axis, SingleLine

import matplotlib.pyplot as plt

from plotting.plotting.figures import ContourFig, ContourLine
from plotting.plotting.plot_style import MyCycler


class Lamina(Protocol):
    ...

class LayeringStrategy(Protocol):
    ...

class FailureCriterion(Protocol):
    ...

class StrainComputer(Protocol):
    ...

class Load(Protocol):
    ...


def plot_burst_pressure(
    x_vals: np.ndarray,
    results: dict,
    x_axis: dict,
    y_axis: dict,
):

    lines = [
        SingleLine(x_vals, val, key)
        for key, val in results.items()
    ]
    fig = SingleFigure(lines, Axis(**x_axis), Axis(**y_axis))

    return fig


def add_failure_mode_shades(fig: ContourFig, failure_modes: list[FailureMode], display_colours: bool, display_transitions: bool):
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap, BoundaryNorm
    from matplotlib.patches import Patch

    # Get color cycler
    color_cycle = plt.rcParams['axes.prop_cycle'].by_key()['color']

    # Get failure types
    failure_types = FailureType.types()

    # Failure Coding
    failure_coding = {fail: i for i, fail in enumerate(failure_types, 1)}

    # Create color coding
    required_colours = color_cycle[:len(failure_types)]
    mode_colors = {i: color for i, color in enumerate(required_colours, 1)}

    my_integers = np.vectorize(lambda f: failure_coding[f.type])(failure_modes)

    # Create a colormap and a normalization
    values = sorted(mode_colors.keys())
    colors = [mode_colors[val] for val in values]

    cmap = ListedColormap(colors)
    norm = BoundaryNorm(boundaries=np.arange(0.5, len(values)+1.5), ncolors=len(colors))

    # Create legend patches
    mode_labels = {
        code: ''.join(part[0].upper() for part in mode.value.split('_'))
        for mode, code in failure_coding.items()
    }
    legend_elements = [
        Patch(facecolor=mode_colors[k], label=mode_labels[k]) for k in values
    ]

    extent = [fig.x_axis.min, fig.x_axis.max, fig.y_axis.min, fig.y_axis.max]

    if display_colours:
        fig.ax1.imshow(my_integers, cmap=cmap, norm=norm, origin="lower", extent=extent, alpha=0.6, aspect='auto')
        fig.ax1.legend(
            handles=legend_elements,
            loc='upper center',
            bbox_to_anchor=(0.5, -0.2),  # move below plot
            ncol=4,                      # number of columns
        )

        fig.fig.tight_layout()

    """This part is new for the line plotting"""

    if not display_transitions:

        return fig

    # Example failure_modes: each row corresponds to an angle (along y-axis)
    # We'll find rows where the mode changes
    prev_row = failure_modes[0]
    mode_names = [mode_labels[failure_coding[prev_row[0].type]]]
    boundaries = []

    for i, row in enumerate(failure_modes[1:], start=1):
        if row[0].type != prev_row[0].type:
            boundaries.append(i)
            mode_names.append(mode_labels[failure_coding[row[0].type]])
        # if not np.array_equal(row, prev_row):
            # boundaries.append(i)
        prev_row = row

    # Convert row index to actual angle value (assuming you have angle array)
    angles = fig.data[0].y
    for i in boundaries:
        angle_value = angles[i]  # or whatever your y-axis array is
        fig.ax1.axhline(angle_value, linestyle='--', color='black', linewidth=1.0)

    for i in range(len(boundaries) + 1):
        if i == 0:
            y_min = angles[0]
            y_max = angles[boundaries[i]]
        elif i == len(boundaries):
            y_min = angles[boundaries[i-1]]
            y_max = angles[-1]
        else:
            y_min = angles[boundaries[i-1]]
            y_max = angles[boundaries[i]]
        
        y_mid = 0.5 * (y_min + y_max)
        mode = mode_names[i]  # supply the correct mode label
        xvals = fig.data[0].x
        xmid = (np.average(xvals) + xvals[-1]) / 2 / fig.x_axis.scale
        fig.ax1.text(xmid, y_mid, mode, ha='center', va='center', fontsize=9)



    return fig


def plot_winding_angle_thickness_contour(
    factors: np.ndarray,
    thicknesses: np.ndarray,
    orientations: np.ndarray,
    x_axis: dict,
    y_axis: dict,
    levels: list,
    modes: None | np.ndarray = None,
    display_failure_colours: bool = False,
    display_failure_transitions: bool = False,
):

    label = ""
    inline_label = True
    color = MyCycler().colors[0]

    below_1 = [lvl for lvl in levels if lvl < 1]
    above_eq_1 = [lvl for lvl in levels if lvl >= 1]

    line1 = ContourLine(
        thicknesses,
        orientations,
        factors,
        label,
        inline_label=inline_label,
        levels=below_1,
        color=color,
        linestyles="dashed",
    )
    line2 = ContourLine(
        thicknesses,
        orientations,
        factors,
        label,
        inline_label=inline_label,
        levels=above_eq_1,
        color=color,
        linestyles="solid",
    )
    lines = [line1, line2]

    x_axis: Axis = Axis(**x_axis)
    y_axis: Axis = Axis(**y_axis)

    fig = ContourFig(lines, x_axis, y_axis)

    plt.tight_layout()

    # if modes is None:
    #     return fig
    
    add_failure_mode_shades(fig, modes, display_failure_colours, display_failure_transitions)
    
    return fig


def main():
    pass


if __name__ == "__main__":
    main()


# End
    