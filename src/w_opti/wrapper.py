"""Wrapper facade for Physicell optimisations"""

import os
import subprocess
from .configurator import ConfiguratorFactory

class PhysicellWrapper:
    def __init__(self, config_file: str):
        self.config_file = config_file

    def optimize(self):
        """Perform hardware-based optimization on the config file"""
        # we use the Factory to get the correct strategy
        configurator = ConfiguratorFactory.get_configurator()
        configurator.optimize(self.config_file)

    def run(self):
        """Execute the Physicell simulation"""
        print(f"starting Physicell simulation with config: {self.config_file}")

        # determine paths (assuming projects/NAME/config/settings.xml)
        config_path = os.path.abspath(self.config_file)
        config_dir = os.path.dirname(config_path)
        project_dir = os.path.dirname(config_dir)
        project_name = os.path.basename(project_dir)
        binary_path = os.path.join(project_dir, project_name)

        if not os.path.exists(binary_path):
            print(f"error: binary not found at {binary_path}")
            return

        try:
            # we must run from the project directory for relative paths to work
            rel_config = os.path.relpath(config_path, project_dir)
            print(f"executing: ./{project_name} {rel_config}")
            subprocess.run([f"./{project_name}", rel_config], 
                           cwd=project_dir, check=True)
        except subprocess.CalledProcessError as e:
            print(f"simulation failed with error code: {e.returncode}")
        except Exception as e:
            print(f"an unexpected error occurred during execution: {e}")


    def optimize_and_run(self):
        print("welcome to Physicell Wrapper!")
        self.optimize()
        self.run()
