"""Hardware configurator for Physicell optimisations"""

from abc import ABC, abstractmethod

class HardwareConfigurator(ABC):
    """Abstract Strategy for hardware-specific optimizations"""
    
    @abstractmethod
    def optimize(self, config_file: str):
        """Optimize the configuration file based on detected hardware"""
        pass

class ConfiguratorFactory:
    """Factory Method to instantiate the correct HardwareConfigurator"""
    
    @staticmethod
    def get_configurator() -> HardwareConfigurator:
        """Detect hardware and return the appropriate strategy"""
        # for now we default to CPUConfigurator
        from .configs import CPUConfigurator
        return CPUConfigurator()
