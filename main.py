"""Entry point for Physicell Wrapper"""

import argparse
from src.w_opti.wrapper import PhysicellWrapper

def main():
    #parsing to detect config file path
    parser = argparse.ArgumentParser(
        description="Dynamic wrapper for Physicell, optimization and auto-start."
    )

    parser.add_argument(
        '-c', '--config',
        type=str,
        default='projects/spheroDvp/config/PhysiCell_settings.xml',
        help="Configuration file path"
    )

    parser.add_argument(
        '-ps', '--psweep',
        action='store_true',
        help="Starts parameter sweep"
    )

    args = parser.parse_args()

    wrapper = PhysicellWrapper(config_file=args.config)

    if args.psweep:
        wrapper.run_parameter_sweep()
    else:
        wrapper.optimize_and_run()


if __name__ == "__main__":
    main()