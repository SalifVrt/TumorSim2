"""Hardware configurations for physicell optimisations"""

import os
import xml.etree.ElementTree as ET
from .configurator import HardwareConfigurator

class CPUConfigurator(HardwareConfigurator):
    def optimize(self, config_file: str):
        """
        Adapts OpenMP threads number according to available number of CPU cores.
        """
        num_cores = os.cpu_count() or 1
        print(f"CPU optimization : detected {num_cores} cores.")

        try:
            tree = ET.parse(config_file)
            root = tree.getroot()

            # searching for <omp_num_threads> tag, usually inside <parallel>
            omp_threads = root.find(".//omp_num_threads")
            if omp_threads is not None:
                omp_threads.text = str(num_cores)
                tree.write(config_file)
                print(f"configuration updated : omp_num_threads = {num_cores}")
            else:
                print("warning : tag <omp_num_threads> not found in the XML file.")

        except Exception as e:
            print(f"error during XML optimization : {e}")
