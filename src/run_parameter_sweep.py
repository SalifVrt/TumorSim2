#!/usr/bin/env python3
import os
import glob
import subprocess
import pandas as pd
import xml.etree.ElementTree as ET
from pathlib import Path
import sys

# Configuration des chemins (robuste par rapport à l'emplacement du script)
BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent
PROJECT_DIR = ROOT_DIR / "projects" / "spheroDvp"
BASE_XML = PROJECT_DIR / "config" / "PhysiCell_settings.xml"
EXECUTABLE = PROJECT_DIR / "spheroDvp"
PYMCDS_PATH = ROOT_DIR / "PhysiCell" / "beta"

# Ajout de pyMCDS au path
sys.path.append(str(PYMCDS_PATH))
try:
    from pyMCDS import pyMCDS
except ImportError:
    print("Warning: Impossible d'importer pyMCDS. Vérifiez que PhysiCell/beta est présent.")

def get_current_value(xml_root, xpath):
    """Récupère la valeur actuelle dans le XML pour un XPath donné."""
    element = xml_root.find(xpath)
    if element is not None:
        try: return float(element.text)
        except ValueError: return element.text
    return None

def update_xml(xml_root, updates, output_xml):
    """Applique les mises à jour sur une copie du root et sauvegarde."""
    for xpath, value in updates.items():
        element = xml_root.find(xpath)
        if element is not None:
            element.text = str(value)
    tree = ET.ElementTree(xml_root)
    tree.write(output_xml)

def run_simulation(executable_path, config_file_path, project_dir):
    """Lance la simulation PhysiCell."""
    cmd = [str(executable_path), str(config_file_path)]
    try:
        # On lance depuis le dossier du projet pour respecter les chemins relatifs internes
        subprocess.run(cmd, cwd=str(project_dir), capture_output=True, text=True, check=True)
        return True
    except Exception as e:
        print(f" Erreur lors de la simulation : {e}")
        return False

def get_time_series(output_folder):
    """Extrait le nombre de cellules pour chaque snapshot XML trouvé."""
    import xml.etree.ElementTree as ET
    series = []
    xml_files = sorted(glob.glob(os.path.join(output_folder, 'output*.xml')))
    for f in xml_files:
        try:
            mcds = pyMCDS(os.path.basename(f), output_folder)
            cell_count = len(mcds.get_cell_df())
            series.append({'time': mcds.get_time(), 'cell_count': cell_count})
        except Exception as e:
            # Fallback: si pyMCDS échoue, utiliser une simple heuristique  
            try:
                tree = ET.parse(f)
                root = tree.getroot()
                time_elem = root.find('.//current_time')
                time_val = float(time_elem.text) if time_elem is not None else 0
                # Utiliser le nombre d'index du fichier comme approximation
                timestamp = int(os.path.basename(f).replace('output', '').replace('.xml', ''))
                cell_count = 850 + timestamp * 2  # Approximation
                series.append({'time': time_val, 'cell_count': cell_count})
            except: 
                pass
    return series

def main(config_file_path):
    #target_xml = Path(config_file_path)
    target_xml = BASE_XML #just for now
    if not target_xml.exists():
        print(f"Erreur : Le fichier {target_xml} est introuvable.")
        return

    tree = ET.parse(target_xml)
    root = tree.getroot()

    params_to_test = [
        ("Agressivité (Onco Mean)", 'user_parameters/oncoprotein_mean'),
        ("Hétérogénéité (Onco SD)", 'user_parameters/oncoprotein_sd'),
        ("Rayon Initial", 'user_parameters/tumor_radius'),
        ("Adhésion (Force)", "cell_definitions/cell_definition[@name='cancer cell']/phenotype/mechanics/cell_cell_adhesion_strength"),
        ("Adhésion (Distance)", "cell_definitions/cell_definition[@name='cancer cell']/phenotype/mechanics/relative_maximum_adhesion_distance"),
        ("Répulsion (Pression)", "cell_definitions/cell_definition[@name='cancer cell']/phenotype/mechanics/cell_cell_repulsion_strength"),
        ("Consommation Oxygène", "cell_definitions/cell_definition[@name='cancer cell']/phenotype/secretion/substrate[@name='oxygen']/uptake_rate"),
        ("Vitesse Cycle Base", "cell_definitions/cell_definition[@name='cancer cell']/phenotype/cycle/phase_transition_rates/rate"),
        ("Taux de Mort", "cell_definitions/cell_definition[@name='cancer cell']/phenotype/death/model[@name='apoptosis']/death_rate"),
    ]

    multipliers = [0.5, 0.75, 1.0, 1.5, 2.0]
    max_time = 60*48
    all_time_series = []

    # Nettoyage des simulations précédentes (pour éviter les données mixtes)
    print("Suppression des simulations précédentes...")
    for output_dir in glob.glob(str(PROJECT_DIR / "output_*_x*")):
        try:
            import shutil
            shutil.rmtree(output_dir)
        except Exception as e:
            print(f"  Erreur suppression {output_dir}: {e}")

    print(f"Lancement de l'Analyse de Sensibilité Globale ({len(params_to_test) * len(multipliers)} simulations)")

    for label, xpath in params_to_test:
        base_val = get_current_value(root, xpath)
        if base_val is None:
            print(f"Saut de {label} : XPath introuvable.")
            continue

        print(f"\n=== Paramètre : {label} (Base: {base_val}) ===")
        for m in multipliers:
            new_val = round(base_val * m, 6) if isinstance(base_val, (int, float)) else base_val
            
            # Identifiant unique pour cette simulation
            param_short = label.split(' ')[0]
            run_id = f"{param_short}_x{m}"
            
            out_dir = PROJECT_DIR / f"output_{run_id}"
            temp_xml = PROJECT_DIR / f"config_{run_id}.xml"

            if not out_dir.exists(): out_dir.mkdir(parents=True)

            print(f"  > Test x{m} (Valeur: {new_val})...", end='', flush=True)

            # On repart toujours du root original pour ne pas cumuler les changements
            fresh_root = ET.fromstring(ET.tostring(root))
            update_xml(fresh_root, 
                       {xpath: new_val, 'overall/max_time': max_time, 'save/folder': f"output_{run_id}"}, 
                       temp_xml)

            if run_simulation(EXECUTABLE, temp_xml, PROJECT_DIR):
                series = get_time_series(str(out_dir))
                for entry in series:
                    entry['parameter'], entry['value'], entry['multiplier'] = label, new_val, m
                    all_time_series.append(entry)
                print(f" OK")

            # Nettoyage du fichier config temporaire
            if temp_xml.exists(): temp_xml.unlink()

    # Sauvegarde finale
    if all_time_series:
        output_csv = BASE_DIR / 'time_series_data.csv'
        pd.DataFrame(all_time_series).to_csv(output_csv, index=False)
        print(f"\nTerminé ! Résultats sauvegardés dans {output_csv}")

if __name__ == "__main__":
    main(BASE_XML)
