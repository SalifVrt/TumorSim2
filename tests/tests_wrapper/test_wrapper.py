import os
import subprocess
import pytest
from unittest.mock import patch, MagicMock
from src.w_opti.wrapper import PhysicellWrapper

@pytest.fixture
def temp_project(tmp_path):
    project_dir = tmp_path / "projects" / "test_proj"
    config_dir = project_dir / "config"
    config_dir.mkdir(parents=True)
    config_file = config_dir / "settings.xml"
    config_file.write_text("<config></config>")
    return project_dir, config_file

def test_optimize(temp_project):
    _, config_file = temp_project
    wrapper = PhysicellWrapper(str(config_file))
    with patch('src.w_opti.wrapper.ConfiguratorFactory.get_configurator') as mock_factory:
        mock_configurator = MagicMock()
        mock_factory.return_value = mock_configurator
        
        wrapper.optimize()
        
        mock_factory.assert_called_once()
        mock_configurator.optimize.assert_called_once_with(str(config_file))

def test_optimize_and_run(temp_project):
    _, config_file = temp_project
    wrapper = PhysicellWrapper(str(config_file))
    
    with patch.object(PhysicellWrapper, 'optimize') as mock_opt, \
         patch.object(PhysicellWrapper, 'run') as mock_run, \
         patch('builtins.print') as mock_print:
        
        wrapper.optimize_and_run()
        
        mock_print.assert_any_call("welcome to Physicell Wrapper!")
        mock_opt.assert_called_once()
        mock_run.assert_called_once()

def test_run_success_unix(temp_project):
    project_dir, config_file = temp_project
    binary = project_dir / "test_proj"
    binary.touch()
    
    wrapper = PhysicellWrapper(str(config_file))
    
    with patch('src.w_opti.wrapper.os.name', 'posix'), \
         patch('src.w_opti.wrapper.subprocess.run') as mock_run:
         
        wrapper.run()
        
        rel_config = os.path.relpath(str(config_file), str(project_dir))
        mock_run.assert_called_once_with(["./test_proj", rel_config], cwd=str(project_dir), check=True)

def test_run_success_windows(temp_project):
    project_dir, config_file = temp_project
    binary = project_dir / "test_proj.exe"
    binary.touch()
    
    wrapper = PhysicellWrapper(str(config_file))
    
    with patch('src.w_opti.wrapper.os.name', 'nt'), \
         patch('src.w_opti.wrapper.subprocess.run') as mock_run:
         
        wrapper.run()
        
        rel_config = os.path.relpath(str(config_file), str(project_dir))
        mock_run.assert_called_once_with(["test_proj.exe", rel_config], cwd=str(project_dir), check=True)

def test_run_fallback_binary(temp_project):
    project_dir, config_file = temp_project
    binary = project_dir / "test_proj.exe"
    binary.touch()
    
    wrapper = PhysicellWrapper(str(config_file))
    
    with patch('src.w_opti.wrapper.os.name', 'posix'), \
         patch('src.w_opti.wrapper.subprocess.run') as mock_run:
         
        wrapper.run()
        
        rel_config = os.path.relpath(str(config_file), str(project_dir))
        mock_run.assert_called_once_with(["./test_proj.exe", rel_config], cwd=str(project_dir), check=True)

def test_run_binary_not_found(temp_project):
    project_dir, config_file = temp_project
    wrapper = PhysicellWrapper(str(config_file))
    
    with patch('src.w_opti.wrapper.subprocess.run') as mock_run, \
         patch('builtins.print') as mock_print:
         
        wrapper.run()
        
        mock_run.assert_not_called()
        expected_missing_path = os.path.join(str(project_dir), 'test_proj.exe' if os.name == 'nt' else 'test_proj')
        
        mock_print.assert_any_call(f"error: binary not found at {expected_missing_path}")

def test_run_called_process_error(temp_project):
    project_dir, config_file = temp_project
    binary = project_dir / "test_proj"
    binary.touch()
    wrapper = PhysicellWrapper(str(config_file))
    
    with patch('src.w_opti.wrapper.os.name', 'posix'), \
         patch('src.w_opti.wrapper.subprocess.run') as mock_run, \
         patch('builtins.print') as mock_print:
        
        mock_run.side_effect = subprocess.CalledProcessError(returncode=1, cmd="dummy")
        wrapper.run()
        
        mock_print.assert_any_call("simulation failed with error code: 1")

def test_run_generic_exception(temp_project):
    project_dir, config_file = temp_project
    binary = project_dir / "test_proj"
    binary.touch()
    wrapper = PhysicellWrapper(str(config_file))
    
    with patch('src.w_opti.wrapper.os.name', 'posix'), \
         patch('src.w_opti.wrapper.subprocess.run') as mock_run, \
         patch('builtins.print') as mock_print:
        
        mock_run.side_effect = Exception("test exception")
        wrapper.run()
        
        mock_print.assert_any_call("an unexpected error occurred during execution: test exception")
