import argparse
import os
import glob

from classical_laminate_theory.clt.config_utils.yaml_loader import load_config

def parse_args():
    parser = argparse.ArgumentParser(description="Composite Analysis Runner")
    parser.add_argument("config", nargs="*", help="Path(s) to YAML config file(s)")
    parser.add_argument("--show", action="store_true", help="Show plot interactively")
    parser.add_argument("--save", action="store_true", help="Save plot to file")
    parser.add_argument("--format", type=str, default="eps", help="Plot file format (e.g., eps, png, pdf)")
    return parser.parse_args()

def run_from_yaml(main_func, base_path):
    args = parse_args()

    if not args.config:
        print("\nNo .yaml files provided.")
        print("Suggested usage: python script.py config.yaml [--show] [--save]")
        print("Now proceeding to execute all .yaml files in script directory...\n")

        if os.path.exists(os.path.join(base_path, "config")):
            base_path = os.path.join(base_path, "config")

        args.config = (glob.glob(os.path.join(base_path, "*.yaml"))
                      + glob.glob(os.path.join(base_path, "*.yml"))
        )


    for config_path in args.config:

        # Common should not be run as a file
        if "common.yaml" in config_path:
            continue

        print(f"Currently running: {config_path}")
        config = load_config(config_path)
        figures = main_func(config)

        # Normalize to a list
        if not isinstance(figures, (list, tuple)):
            figures = [figures]

        for i, fig in enumerate(figures):
            fig_obj = fig.fig if hasattr(fig, "fig") else fig  # support wrapper or raw figure

            if args.save:
                filename = os.path.splitext(os.path.basename(config_path))[0]
                suffix = f"_{i}" if len(figures) > 1 else ""
                output_path = os.path.join(base_path, f"{filename}{suffix}.{args.format}")
                fig_obj.savefig(output_path)
                print(f"Saved plot to {output_path}")

            if args.show:
                fig.show()
