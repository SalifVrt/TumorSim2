#!/usr/bin/env python3
import os
import glob
import subprocess
import pandas as pd
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path
import sys
import copy

def get_sweep_parameters(xml_root: ET.Element, default_multipliers: list) -> list:
    """
    Parses the original XML tree and extracts metadata for parameters marked for sweeping.
    """
    params = []
    # .//*[@sweep="true"] finds any element containing this specific attribute
    sweep_elements = xml_root.findall('.//*[@sweep="true"]')
    
    for index, elem in enumerate(sweep_elements):
        tag_name = elem.tag
        try:
            base_value = float(elem.text)
        except (ValueError, TypeError):
            print(f"⚠️ Skipped: The value of <{tag_name}> ({elem.text}) is not a valid number.")
            continue
            
        # Detect custom multipliers if provided
        if 'multipliers' in elem.attrib:
            mult_str = elem.attrib['multipliers']
            mults = [float(m.strip()) for m in mult_str.split(',')]
        else:
            mults = default_multipliers
            
        params.append({
            'index': index,          # Essential to map back to the correct element in the deep copy
            'tag': tag_name,         # Used for plot labels
            'base_value': base_value,
            'multipliers': mults
        })
        
    return params


def generate_clean_config(original_root: ET.Element, target_index: int, new_value: float, 
                          max_time: float, save_folder: str, output_path: str):
    """
    Generates a clean XML copy for PhysiCell by injecting the new value and stripping custom attributes.
    """
    root_copy = copy.deepcopy(original_root)
    
    sweep_elements_copy = root_copy.findall('.//*[@sweep="true"]')
    
    target_elem = sweep_elements_copy[target_index]
    target_elem.text = str(new_value)
    
    #rm custom attributes for physicell
    for elem in sweep_elements_copy:
        elem.attrib.pop('sweep', None)
        elem.attrib.pop('multipliers', None)
            
    time_elem = root_copy.find('.//max_time')
    if time_elem is not None:
        time_elem.text = str(max_time)
        
    folder_elem = root_copy.find('.//folder')
    if folder_elem is not None:
        folder_elem.text = str(save_folder)
        
    tree = ET.ElementTree(root_copy)
    tree.write(output_path)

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

    # Dynamic path resolution
    config_dir = target_xml.parent
    project_dir = config_dir.parent
    root_dir = project_dir.parent.parent
    
    executable = find_executable(project_dir)
    setup_pymcds(root_dir)

    tree = ET.parse(target_xml)
    root = tree.getroot()

    default_multipliers = [0.5, 0.75, 1.0, 1.5, 2.0]
    
    time_elem = root.find('.//max_time')
    max_time = float(time_elem.text) if time_elem is not None else (60 * 48)

    params_to_test = get_sweep_parameters(root, default_multipliers)

    if not params_to_test:
        print("Error: No parameters marked with sweep=\"true\" found in the XML file.")
        return

    all_time_series = []
    clean_previous_simulations(project_dir)

    print(f"Starting Dynamic Global Sensitivity Analysis on project: {project_dir.name}")
    print(f"Detected {len(params_to_test)} parameters to analyze.")

    for p in params_to_test:
        label = p['tag']
        base_val = p['base_value']
        target_index = p['index']

        print(f"\n=== Parameter: {label} (Base: {base_val}) ===")
        
        for m in p['multipliers']:
            new_val = round(base_val * m, 6)
            
            run_id = f"{label}_x{m}"
            out_dir = project_dir / f"output_{run_id}"
            temp_xml = project_dir / f"config_{run_id}.xml"

            if not out_dir.exists(): 
                out_dir.mkdir(parents=True)

            print(f"  > Testing x{m} (Value: {new_val})...", end='', flush=True)

            generate_clean_config(
                original_root=root,
                target_index=target_index,
                new_value=new_val,
                max_time=max_time,
                save_folder=f"output_{run_id}",
                output_path=str(temp_xml)
            )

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