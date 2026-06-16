import pytest
import xml.etree.ElementTree as ET
from unittest.mock import patch
from src.w_opti.configs import CPUConfigurator

@pytest.fixture
def empty_config(tmp_path):
    config_file = tmp_path / "empty_config.xml"
    config_file.write_text("<PhysiCell_settings></PhysiCell_settings>")
    return str(config_file)

@pytest.fixture
def malformed_config(tmp_path):
    config_file = tmp_path / "malformed.xml"
    config_file.write_text("<PhysiCell_settings><unclosed>")
    return str(config_file)

def test_optimize_missing_tag(empty_config):
    configurator = CPUConfigurator()
    with patch('builtins.print') as mock_print:
        configurator.optimize(empty_config)
        mock_print.assert_any_call("warning : tag <omp_num_threads> not found in the XML file.")

def test_optimize_malformed_xml(malformed_config):
    configurator = CPUConfigurator()
    with patch('builtins.print') as mock_print:
        configurator.optimize(malformed_config)
        found_error = any("error during XML optimization" in call.args[0] for call in mock_print.call_args_list)
        assert found_error
