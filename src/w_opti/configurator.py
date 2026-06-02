"""Hardware configurator for Physicell optimisations"""

from abc import ABC, abstractmethod

class HardwareConfigurator(ABC):
    @abstractmethod
    def optimize(self, config_file: str):
        """Optimise configuration file depending on detected hardware specs"""
        pass
