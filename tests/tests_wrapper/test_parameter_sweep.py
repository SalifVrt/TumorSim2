import pytest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch, MagicMock
import subprocess
import os
import sys

from src.run_parameter_sweep import (
    get_sweep_parameters,
    generate_clean_config,
    find_executable,
    run_simulation,
    get_time_series,
    clean_previous_simulations
)


@pytest.fixture
def sample_xml_root():
    """Fixture returning a mock XML tree for parsing tests."""
    xml_data = """
    <PhysiCell_settings>
        <overall>
            <max_time>2880</max_time>
        </overall>
        <save>
            <folder>output</folder>
        </save>
        <user_parameters>
            <oncoprotein_mean sweep="true">1.0</oncoprotein_mean>
            <tumor_radius sweep="true" multipliers="0.8, 1.2">10.5</tumor_radius>
            <invalid_param sweep="true">not_a_float</invalid_param>
            <normal_param>42</normal_param>
        </user_parameters>
    </PhysiCell_settings>
    """
    return ET.fromstring(xml_data)


class TestParameterSweep:

    # ---------------------------------------------------------
    # 1. Scanner (Parsing) Tests
    # ---------------------------------------------------------
    def test_get_sweep_parameters(self, sample_xml_root):
        """Verifies that the scanner correctly extracts parameters and handles typing errors."""
        default_mults = [0.5, 1.5]
        params = get_sweep_parameters(sample_xml_root, default_mults)

        assert len(params) == 2

        assert params[0]['tag'] == 'oncoprotein_mean'
        assert params[0]['base_value'] == 1.0
        assert params[0]['multipliers'] == default_mults

        assert params[1]['tag'] == 'tumor_radius'
        assert params[1]['base_value'] == 10.5
        assert params[1]['multipliers'] == [0.8, 1.2]

    # ---------------------------------------------------------
    # 2. Generation (Cleanup & Mutation) Tests
    # ---------------------------------------------------------
    def test_generate_clean_config(self, sample_xml_root, tmp_path):
        """Verifies that the generated XML contains the new value and has no custom attributes."""
        output_file = tmp_path / "test_config.xml"
        
        generate_clean_config(
            original_root=sample_xml_root,
            target_index=0,
            new_value=3.14,
            max_time=120.0,
            save_folder="output_test_run",
            output_path=str(output_file)
        )

        assert output_file.exists()

        tree = ET.parse(output_file)
        root = tree.getroot()

        onco_elem = root.find('.//oncoprotein_mean')
        assert onco_elem.text == "3.14"

        tumor_elem = root.find('.//tumor_radius')
        assert 'sweep' not in onco_elem.attrib
        assert 'sweep' not in tumor_elem.attrib
        assert 'multipliers' not in tumor_elem.attrib

        assert root.find('.//max_time').text == "120.0"
        assert root.find('.//folder').text == "output_test_run"

    # ---------------------------------------------------------
    # 3. Executable Resolution Tests
    # ---------------------------------------------------------
    def test_find_executable_linux(self):
        """Verifies the binary name deduction on Unix systems."""
        with patch('os.name', 'posix'):
            project_dir = Path("/fake/projects/spheroDvp")
            exe_path = find_executable(project_dir)
            assert exe_path.name == "spheroDvp"

    def test_find_executable_windows(self):
        """Verifies the binary name deduction on Windows systems."""
        project_dir = Path("fake/projects/tumor3D")
        
        with patch('os.name', 'nt'):
            exe_path = find_executable(project_dir)
            assert exe_path.name == "tumor3D.exe"
    # ---------------------------------------------------------
    # 4. Subprocess Execution Tests (Mocks)
    # ---------------------------------------------------------
    @patch('subprocess.run')
    def test_run_simulation_success(self, mock_run):
        """Verifies the behavior when PhysiCell finishes successfully."""
        mock_run.return_value = MagicMock(returncode=0)
        result = run_simulation(Path("fake.exe"), Path("fake.xml"), Path("."))
        assert result is True
        mock_run.assert_called_once()

    @patch('subprocess.run')
    def test_run_simulation_failure(self, mock_run):
        """Verifies error handling if PhysiCell crashes with a CalledProcessError."""
        mock_run.side_effect = subprocess.CalledProcessError(1, 'cmd')
        result = run_simulation(Path("fake.exe"), Path("fake.xml"), Path("."))
        assert result is False

    # ---------------------------------------------------------
    # 5. Data Extraction Tests (Fallback Heuristic)
    # ---------------------------------------------------------
    def test_get_time_series_fallback(self, tmp_path):
        """Verifies that the fallback heuristic reads the XML if pyMCDS fails or is missing."""
        sys.modules['pyMCDS'] = None

        out_dir = tmp_path / "output_test"
        out_dir.mkdir()
        
        xml_content = "<root><current_time>60.0</current_time></root>"
        xml_file = out_dir / "output00000001.xml"
        xml_file.write_text(xml_content)

        series = get_time_series(str(out_dir))
        
        assert len(series) == 1
        assert series[0]['time'] == 60.0
        assert series[0]['cell_count'] == 852

    # ---------------------------------------------------------
    # 6. Folder Cleanup Tests
    # ---------------------------------------------------------
    def test_clean_previous_simulations(self, tmp_path):
        """Verifies that old analysis folders are properly purged without affecting other files."""
        dir1 = tmp_path / "output_onco_x1.5"
        dir2 = tmp_path / "output_radius_x2.0"
        dir3 = tmp_path / "output_keep_me"

        dir1.mkdir()
        dir2.mkdir()
        dir3.mkdir()

        clean_previous_simulations(tmp_path)

        assert not dir1.exists()
        assert not dir2.exists()
        assert dir3.exists()