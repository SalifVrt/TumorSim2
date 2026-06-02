"""Entry point for Physicell Wrapper"""

import argparse
from src.w_opti.wrapper import PhysicellWrapper

def main():
    #parsing pour détecter le fichier de configuration
    parser = argparse.ArgumentParser(
        description="Wrapper dynamique pour Physicell, optimisation et lancement automatique"
    )

    parser.add_argument(
        '-c', '--config',
        type=str,
        default='./config/Physicell_settings.xml',
        help="Chemin vers le fichier de configuration"
    )

    args = parser.parse_args()

    wrapper = PhysicellWrapper(config_file=args.config)
    wrapper.optimize_and_run()


if __name__ == "__main__":
    main()