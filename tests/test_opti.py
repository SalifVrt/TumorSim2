import os
import xml.etree.ElementTree as ET
import pytest
from src.w_opti.configs import CPUConfigurator
from src.w_opti.configurator import ConfiguratorFactory, HardwareConfigurator

@pytest.fixture
def dummy_config(tmp_path):
    """creates a minimal physicell xml config file for testing"""
    config_file = tmp_path / "test_config.xml"
    content = """<PhysiCell_settings>
    <parallel>
        <omp_num_threads>1</omp_num_threads>
    </parallel>
</PhysiCell_settings>"""
    config_file.write_text(content)
    return str(config_file)

def test_cpu_configurator_updates_threads(dummy_config):
    """checks if cpuconfigurator correctly updates the number of threads"""
    configurator = CPUConfigurator()
    configurator.optimize(dummy_config)
    
    tree = ET.parse(dummy_config)
    root = tree.getroot()
    threads = root.find(".//omp_num_threads").text
    
    expected_threads = os.cpu_count() or 1
    assert int(threads) == expected_threads

def test_factory_returns_correct_type():
    """checks if the factory returns a valid hardwareconfigurator"""
    configurator = ConfiguratorFactory.get_configurator()
    assert isinstance(configurator, HardwareConfigurator)
    assert isinstance(configurator, CPUConfigurator)
