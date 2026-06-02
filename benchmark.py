import time
import os
import xml.etree.ElementTree as ET
from src.w_opti.wrapper import PhysicellWrapper

def set_threads(config_file, n):
    """manually set the number of threads in the xml file"""
    tree = ET.parse(config_file)
    root = tree.getroot()
    omp_threads = root.find(".//omp_num_threads")
    if omp_threads is not None:
        omp_threads.text = str(n)
        tree.write(config_file)

def run_benchmark(config_file):
    """runs benchmark to compare performance"""
    print("--- starting benchmark ---")
    
    # 1. run without optimization (force 1 thread)
    print("running with 1 thread (non-optimized)...")
    set_threads(config_file, 1)
    start_time = time.time()
    wrapper = PhysicellWrapper(config_file)
    wrapper.run()
    duration_1 = time.time() - start_time
    print(f"duration with 1 thread: {duration_1:.2f}s")
    
    # 2. run with optimization
    print("\nrunning with optimization...")
    start_time = time.time()
    wrapper.optimize_and_run()
    duration_opt = time.time() - start_time
    print(f"duration with optimization: {duration_opt:.2f}s")
    
    # summary
    if duration_opt > 0:
        speedup = duration_1 / duration_opt
        print(f"\n--- benchmark results ---")
        print(f"speedup: {speedup:.2f}x")
    else:
        print("\n--- benchmark failed or too fast to measure ---")

if __name__ == "__main__":
    config = "projects/spheroDvp/config/PhysiCell_settings.xml"
    if os.path.exists(config):
        run_benchmark(config)
    else:
        print(f"error: config file not found at {config}")
