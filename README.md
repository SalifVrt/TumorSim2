# TumorSim2

## Introduction
Ce projet est une plateforme de simulation pour étudier le comportement des sphéroïdes tumoraux multicellulaires. Il s'appuie sur le simulateur C++ **PhysiCell** et propose un wrapper Python pour l'optimisation automatique des paramètres et l'exécution simplifiée.

## Prérequis

- **Python 3.8+**
- **Git**
- **C++ Compiler** :
  - **Linux/macOS** : `g++` (via build-essential ou Xcode)
  - **Windows** : [MinGW-w64](https://www.mingw-w64.org/) (recommandé via MSYS2)
- **Make**

## Installation

### 1. Cloner le projet
Le projet utilise des sous-modules Git. Utilisez la commande suivante pour tout récupérer :
```bash
git clone --recurse-submodules https://github.com/votre-repo/physicelltuce.git
cd physicelltuce
```

### 2. Configuration de l'environnement Python

#### Sur Linux / macOS :
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### Sur Windows :
```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Installation de PhysiCell Studio
Lancez le script suivant pour installer l'interface graphique "Studio" de PhysiCell :
```bash
python PhysiCell/beta/get_studio.py
```

### 4. Spécificités Windows (DLLs MinGW)
Sur Windows, si vous utilisez MinGW, certaines bibliothèques système doivent être présentes dans le dossier racine de PhysiCell. Lancez ce script pour les télécharger automatiquement :
```powershell
python PhysiCell/beta/setup_windows_dep.py
```

---

## Compilation et Utilisation

### Compilation de PhysiCell
Avant de lancer des simulations, vous devez compiler le projet C++ :
```bash
cd projects/spheroDvp
make
cd ../..
```
*Note : Sur Windows, assurez-vous que `make` est dans votre PATH (souvent nommé `mingw32-make`).*

### Lancement via le Wrapper (Recommandé)
Le wrapper automatise l'optimisation des threads CPU et lance la simulation :
```bash
python main.py --config projects/spheroDvp/config/PhysiCell_settings.xml
```

### Lancement via l'interface Studio
Pour utiliser l'interface graphique :
```bash
make run
```
*Par défaut, cela lance le projet `spheroDvp`.*

---

## Tests et Benchmarks

### Exécuter les tests unitaires
```bash
PYTHONPATH=. pytest tests/test_opti.py
```

### Lancer un Benchmark de performance
Pour comparer l'efficacité de la simulation selon le nombre de cœurs :
```bash
PYTHONPATH=. python benchmark.py
```
Les résultats seront sauvegardés dans `benchmark_results.png`.

---

## Structure du Projet

- `PhysiCell/` : Le simulateur de base (sous-module).
- `src/w_opti/` : Logique du wrapper d'optimisation.
- `projects/` : Dossier contenant les configurations de simulation (ex: `spheroDvp`).
- `main.py` : Point d'entrée principal.

## Contributeurs

**Encadrants :** BAU Laetitia, THOMASSIN Magalie, DJERMOUNE El-Hadi  
**Étudiants :** JEANNOT Morgane, RUSSO Nicolas, VÉRET Salif
