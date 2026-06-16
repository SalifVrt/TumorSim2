import pytest
from src.w_opti.configurator import ConfiguratorFactory, HardwareConfigurator
from src.w_opti.configs import CPUConfigurator

def test_get_configurator_returns_cpu_configurator():
    """Verify that the factory returns a CPUConfigurator by default."""
    configurator = ConfiguratorFactory.get_configurator()
    assert isinstance(configurator, HardwareConfigurator)
    assert isinstance(configurator, CPUConfigurator)

def test_hardware_configurator_is_abstract():
    """Verify that HardwareConfigurator cannot be instantiated directly."""
    with pytest.raises(TypeError):
        HardwareConfigurator()
