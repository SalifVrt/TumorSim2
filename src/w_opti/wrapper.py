"""Wrapper facade for Physicell optimisations"""

import os
import subprocess
import shutils
from .configurator import ConfiguratorFactory
from src.run_parameter_sweep import main as run_sweep
from src.analyze_sweep import analyze_sensitivity

class PhysicellWrapper:
    def __init__(self, config_file: str):
        if config_file is None:
            self.config_file = "projects/spheroDvp/config/PhysiCell_settings.xml"
        else:
            self.config_file = config_file

    def optimize(self):
        """Perform hardware-based optimization on the config file"""
        # we use the Factory to get the correct strategy
        configurator = ConfiguratorFactory.get_configurator()
        configurator.optimize(self.config_file)

    def run(self):
        """Execute the Physicell simulation"""
        print(f"starting Physicell simulation with config: {self.config_file}")

        # Determine paths
        config_path = os.path.abspath(self.config_file)
        config_dir = os.path.dirname(config_path)
        project_dir = os.path.dirname(config_dir)
        project_name = os.path.basename(project_dir)
        
        projects_dir = os.path.dirname(project_dir)
        root_dir = os.path.dirname(projects_dir)
        
        physicell_dir = os.path.join(root_dir, "PhysiCell")
        user_projects_dir = os.path.join(physicell_dir, "user_projects")
        temp_project_dir = os.path.join(user_projects_dir, project_name)

        binary_name = project_name
        if os.name == 'nt':
            binary_name += ".exe"
            
        binary_path = os.path.join(project_dir, binary_name)

        if not os.path.exists(binary_path):
            alt_binary = project_name if os.name == 'nt' else f"{project_name}.exe"
            alt_path = os.path.join(project_dir, alt_binary)
            
            if os.path.exists(alt_path):
                binary_path = alt_path
                binary_name = alt_binary
            else:
                print(f"info: binary not found. Initiating PhysiCell user_projects workflow for {project_name}...")
                import shutil
                
                os.makedirs(user_projects_dir, exist_ok=True)
                print(f"moving {project_name} to {user_projects_dir} for compilation...")
                shutil.move(project_dir, user_projects_dir)
                
                source_binary_path = os.path.join(physicell_dir, binary_name)
                
                try:
                    print(f"loading project: make load PROJ={project_name}")
                    subprocess.run(["make", "load", f"PROJ={project_name}"], cwd=physicell_dir, check=True)
                    
                    print("compiling: make")
                    subprocess.run(["make"], cwd=physicell_dir, check=True)
                    
                    if os.path.exists(source_binary_path):
                        temp_binary_path = os.path.join(temp_project_dir, binary_name)
                        print(f"securing compiled binary to {temp_binary_path}")
                        shutil.move(source_binary_path, temp_binary_path)
                    else:
                        print(f"error: compiled binary not found at {source_binary_path} after make.")
                        return

                    print("cleaning up PhysiCell root: make reset")
                    subprocess.run(["make", "reset"], cwd=physicell_dir, check=True)
                    
                except subprocess.CalledProcessError as e:
                    print(f"error: PhysiCell compilation workflow failed with error code: {e.returncode}")
                    return
                except FileNotFoundError:
                    print("error: 'make' command not found.")
                    return
                finally:
                    print(f"restoring {project_name} back to {projects_dir}...")
                    shutil.move(temp_project_dir, projects_dir)
                
                if os.path.exists(binary_path):
                    print("compilation and transfer successful!")
                else:
                    return

        try:
            # we must run from the project directory for relative paths to work
            rel_config = os.path.relpath(config_path, project_dir)
            
            # On Unix, we usually need ./ if the current directory is not in PATH
            # On Windows, the current directory is searched by default
            exec_cmd = binary_name if os.name == 'nt' else f"./{binary_name}"
            
            print(f"executing: {exec_cmd} {rel_config}")
            subprocess.run([exec_cmd, rel_config], 
                           cwd=project_dir, check=True)
        except subprocess.CalledProcessError as e:
            print(f"simulation failed with error code: {e.returncode}")
        except Exception as e:
            print(f"an unexpected error occurred during execution: {e}")


    def optimize_and_run(self):
        print("welcome to Physicell Wrapper!")
        self.optimize()
        self.run()

    def run_parameter_sweep(self):
        print("Starting Parameter sweep...")
        run_sweep(self.config_file)
        analyze_sensitivity()
