# TumorSim2

## Introduction
This project is a simulation platform for studying the behavior of multicellular tumor spheroids. It is built on the **PhysiCell** C++ simulator and provides a Python wrapper for automated parameter optimization and simplified execution.

## Quick Start

```bash
# 1. Clone with submodules
git clone --recurse-submodules https://gitlab.univ-lorraine.fr/labos/cran/biosis/physicell/tumorsim2.git
cd physicelltuce

# 2. Install Python dependencies
make install

# 3. Compile the simulation project
cd projects/spheroDvp && make && cd ../..

# 4. Run the simulation
make run
```

---

## Prerequisites

- **Python 3.8+**
- **Git**
- **C++ Compiler**:
  - **Linux/macOS**: `g++` (via build-essential or Xcode)
  - **Windows**: [MinGW-w64](https://www.mingw-w64.org/) (recommended via MSYS2)
- **Make**

## Installation

### 1. Clone the repository
This project uses Git submodules. Use the following command to retrieve everything:
```bash
git clone --recurse-submodules https://gitlab.labo.local/votre-repo/physicelltuce.git
cd physicelltuce
```

### 2. Set up the Python environment

Python dependencies are listed in `requirements.txt` and installed automatically by `make install`.

#### On Linux / macOS:
```bash
make install
```

#### On Windows:
```powershell
make install
```
*Note: On Windows, make sure `make` is in your PATH (it is sometimes named `mingw32-make` or `make`).*

### 3. Install PhysiCell Studio
Run the following script to install the PhysiCell graphical interface ("Studio"):
```bash
python PhysiCell/beta/get_studio.py
```

### 4. Windows-specific setup (MinGW DLLs)
On Windows, if you are using MinGW, certain system libraries must be present in the root folder of PhysiCell. Run this script to download them automatically:
```powershell
python PhysiCell/beta/setup_windows_dep.py
```

---

## Compilation and Usage

### Compiling PhysiCell
Before running simulations, you must compile the C++ project:
```bash
cd projects/spheroDvp
make
cd ../..
```
*Note: On Windows, make sure `make` is in your PATH (it is sometimes named `mingw32-make`).*

### Running via the Wrapper (Recommended)
The wrapper automates CPU thread optimization and launches the simulation:
```bash
make run
```

The available arguments are:
  - `-c` / `--config`: specifies the path to a configuration file
  - `-ps` / `--psweep`: runs the sensitivity analysis

Arguments are passed as follows:
```bash
make run ARGS="-c '<file_path>' -ps"
```

*By default, this launches the `spheroDvp` project.*

---

## Sensitivity Analysis
The sensitivity analysis uses the same configuration files as PhysiCell.
For each parameter in the `user_parameters` section that you want to study, add the `sweep="true"` attribute to the parameter tag and specify the multiplicative coefficients with `multipliers="1.0, 1.5"` as follows:

```xml
<tumor_radius sweep="true" multipliers="1.0, 1.5" type="double" units="micron" description="">250</tumor_radius>
```

*By default, `sweep` is not enabled and the multiplicative coefficients are `[0.5, 0.75, 1.0, 1.5, 2.0]`.*

Output files will be located in the `out` folder at the project root, and include a CSV file with the computed values as well as a plot showing the evolution of those values.

---

## Known Limitations

- **Windows support** requires MinGW-w64 and several manual setup steps (see [Installation](#installation)). Linux/macOS is the recommended platform.
- The sensitivity analysis output currently reports raw simulation metrics; interpretation of the CSV columns depends on the PhysiCell output variables configured in the project.
- PhysiCell Studio (optional GUI) is a separate install and is not required to run simulations.

---

## Tests and Benchmarks

### Running unit tests
```bash
make test
```

### Running a performance benchmark
To compare simulation efficiency across different numbers of CPU cores:
```bash
make bench CONFIG="<path-to-config-file>"
```
The default configuration file (if no path is specified) is the spheroDvp project one.
Results will be saved to `out/benchmark_results.png`.

---

## Project Structure

- `PhysiCell/`: The base simulator (submodule).
- `src/w_opti/`: Optimization wrapper logic.
- `projects/`: Folder containing simulation configurations (e.g., `spheroDvp`).
- `main.py`: Main entry point.
- `tests/`: Unit tests and benchmark script.

## License

This project is licensed under the **GNU General Public License v3.0 (GPL-3.0)**.  
You are free to use, modify, and distribute this software, provided that any derivative work is also released under the GPL-3.0.

See the [LICENSE](LICENSE) file for the full license text, or visit [https://www.gnu.org/licenses/gpl-3.0.html](https://www.gnu.org/licenses/gpl-3.0.html).

> Note: The **PhysiCell** submodule is distributed under the BSD 3-Clause License, which is compatible with GPL-3.0.

---

## Bug Reports & Contact

If you encounter a bug or have a question, please open an issue on the GitLab repository:  
**[GitLab Issues](https://gitlab.univ-lorraine.fr/labos/cran/biosis/physicell/tumorsim2/-/issues)**

You can also reach the maintainer directly by email:  
**[salif.veret@telecomnancy.eu](mailto:salif.veret@telecomnancy.eu)**



## Contributors

**Supervisors:** BAU Laetitia, THOMASSIN Magalie, DJERMOUNE El-Hadi  
**Students:** JEANNOT Morgane, RUSSO Nicolas, VÉRET Salif