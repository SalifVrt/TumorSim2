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
        # binary execution logic will be implemented next
        print("simulation execution is pending implementation.")

    def optimize_and_run(self):
        print("welcome to Physicell Wrapper!")
        self.optimize()
        self.run()
