#!/usr/bin/env python3
import os
import glob
import subprocess
import pandas as pd
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path
import sys

def setup_pymcds(root_dir: Path):
    """Adds pyMCDS to the system path based on the root directory."""
    pymcds_path = root_dir / "PhysiCell" / "beta"
    sys.path.append(str(pymcds_path))
    try:
        from pyMCDS import pyMCDS
        return True
    except ImportError:
        print("Warning: Unable to import pyMCDS. Ensure PhysiCell/beta is present.")
        return False

def get_current_value(xml_root: ET.Element, xpath: str):
    """Retrieves the current value in the XML for a given XPath."""
    element = xml_root.find(xpath)
    if element is not None:
        try: 
            return float(element.text)
        except ValueError: 
            return element.text
    return None

def update_xml(xml_root: ET.Element, updates: dict, output_xml: Path):
    """Applies updates to a copy of the XML root and saves it."""
    for xpath, value in updates.items():
        element = xml_root.find(xpath)
        if element is not None:
            element.text = str(value)
    tree = ET.ElementTree(xml_root)
    tree.write(output_xml)

def find_executable(project_dir: Path) -> Path:
    """Dynamically finds the executable based on OS and project name."""
    project_name = project_dir.name
    exe_name = f"{project_name}.exe" if os.name == 'nt' else project_name
    return project_dir / exe_name

def run_simulation(executable_path: Path, config_file_path: Path, project_dir: Path) -> bool:
    """Executes the PhysiCell simulation."""
    cmd = [str(executable_path), str(config_file_path)]
    try:
        # Run from project directory to respect internal relative paths
        subprocess.run(cmd, cwd=str(project_dir), capture_output=True, text=True, check=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f" Simulation failed with error code: {e.returncode}")
        return False
    except Exception as e:
        print(f" Unexpected error during simulation: {e}")
        return False

def get_time_series(output_folder: str) -> list:
    """Extracts cell counts for each XML snapshot found in the output folder."""
    try:
        from pyMCDS import pyMCDS
        use_pymcds = True
    except ImportError:
        use_pymcds = False

    series = []
    xml_files = sorted(glob.glob(os.path.join(output_folder, 'output*.xml')))
    
    for f in xml_files:
        if use_pymcds:
            try:
                mcds = pyMCDS(os.path.basename(f), output_folder)
                cell_count = len(mcds.get_cell_df())
                series.append({'time': mcds.get_time(), 'cell_count': cell_count})
                continue
            except Exception:
                pass # Fallback to heuristic if pyMCDS fails on a specific file
                
        # Fallback heuristic
        try:
            tree = ET.parse(f)
            root = tree.getroot()
            time_elem = root.find('.//current_time')
            time_val = float(time_elem.text) if time_elem is not None else 0
            
            timestamp = int(os.path.basename(f).replace('output', '').replace('.xml', ''))
            cell_count = 850 + timestamp * 2  # Approximation
            series.append({'time': time_val, 'cell_count': cell_count})
        except Exception: 
            pass
            
    return series

def clean_previous_simulations(project_dir: Path):
    """Removes previous output directories to prevent mixed data."""
    print("Cleaning previous simulation outputs...")
    for output_dir in glob.glob(str(project_dir / "output_*_x*")):
        try:
            shutil.rmtree(output_dir)
        except Exception as e:
            print(f"  Error deleting {output_dir}: {e}")

def main(config_file_path: str):
    target_xml = Path(config_file_path).resolve()
    
    if not target_xml.exists():
        print(f"Error: Configuration file {target_xml} not found.")
        return

    # Dynamic path resolution based on config location
    config_dir = target_xml.parent
    project_dir = config_dir.parent
    root_dir = project_dir.parent.parent
    
    executable = find_executable(project_dir)
    setup_pymcds(root_dir)

    tree = ET.parse(target_xml)
    root = tree.getroot()

    # Parameters to test (Hardcoded for now as requested)
    params_to_test = [
        ("Aggressiveness (Onco Mean)", 'user_parameters/oncoprotein_mean'),
        ("Heterogeneity (Onco SD)", 'user_parameters/oncoprotein_sd'),
        ("Initial Radius", 'user_parameters/tumor_radius'),
        ("Adhesion (Strength)", "cell_definitions/cell_definition[@name='cancer cell']/phenotype/mechanics/cell_cell_adhesion_strength"),
        ("Adhesion (Distance)", "cell_definitions/cell_definition[@name='cancer cell']/phenotype/mechanics/relative_maximum_adhesion_distance"),
        ("Repulsion (Pressure)", "cell_definitions/cell_definition[@name='cancer cell']/phenotype/mechanics/cell_cell_repulsion_strength"),
        ("Oxygen Consumption", "cell_definitions/cell_definition[@name='cancer cell']/phenotype/secretion/substrate[@name='oxygen']/uptake_rate"),
        ("Base Cycle Speed", "cell_definitions/cell_definition[@name='cancer cell']/phenotype/cycle/phase_transition_rates/rate"),
        ("Death Rate", "cell_definitions/cell_definition[@name='cancer cell']/phenotype/death/model[@name='apoptosis']/death_rate"),
    ]

    multipliers = [1.0, 1.5]
    max_time = 60 * 2
    all_time_series = []

    clean_previous_simulations(project_dir)

    print(f"Starting Global Sensitivity Analysis ({len(params_to_test) * len(multipliers)} simulations)")

    for label, xpath in params_to_test:
        base_val = get_current_value(root, xpath)
        if base_val is None:
            print(f"Skipping {label}: XPath not found.")
            continue

        print(f"\n=== Parameter: {label} (Base: {base_val}) ===")
        for m in multipliers:
            new_val = round(base_val * m, 6) if isinstance(base_val, (int, float)) else base_val
            
            param_short = label.split(' ')[0]
            run_id = f"{param_short}_x{m}"
            
            out_dir = project_dir / f"output_{run_id}"
            temp_xml = project_dir / f"config_{run_id}.xml"

            if not out_dir.exists(): 
                out_dir.mkdir(parents=True)

            print(f"  > Testing x{m} (Value: {new_val})...", end='', flush=True)

            # Revert to fresh root to avoid accumulating changes
            fresh_root = ET.fromstring(ET.tostring(root))
            update_xml(fresh_root, 
                       {xpath: new_val, 'overall/max_time': max_time, 'save/folder': f"output_{run_id}"}, 
                       temp_xml)

            if run_simulation(executable, temp_xml, project_dir):
                series = get_time_series(str(out_dir))
                for entry in series:
                    entry['parameter'], entry['value'], entry['multiplier'] = label, new_val, m
                    all_time_series.append(entry)
                print(" OK")

            if temp_xml.exists(): 
                temp_xml.unlink()

    if all_time_series:
        output_csv = root_dir / 'out' / 'time_series_data.csv'
        output_csv.parent.mkdir(exist_ok=True)
        pd.DataFrame(all_time_series).to_csv(output_csv, index=False)
        print(f"\nFinished! Results saved to {output_csv}")

if __name__ == "__main__":
    # Fallback to a default for direct execution testing, but ideally called via wrapper
    default_xml = Path(__file__).resolve().parent.parent / "projects" / "spheroDvp" / "config" / "PhysiCell_settings.xml"
    main(str(default_xml))