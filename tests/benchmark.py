import time
import os
import xml.etree.ElementTree as ET
import matplotlib.pyplot as plt
import argparse
from src.w_opti.wrapper import PhysicellWrapper

def set_threads(config_file, n):
    """manually set the number of threads in the xml file"""
    tree = ET.parse(config_file)
    root = tree.getroot()
    omp_threads = root.find(".//omp_num_threads")
    if omp_threads is not None:
        omp_threads.text = str(n)
        tree.write(config_file)

def run_simulation(config_file, threads):
    """runs a single simulation and returns duration"""
    set_threads(config_file, threads)
    start_time = time.time()
    wrapper = PhysicellWrapper(config_file)
    wrapper.run()
    return time.time() - start_time

def run_benchmark(config_file):
    """runs benchmark for different thread counts and saves a plot"""
    print("--- starting graphical benchmark ---")
    
    # testing different thread counts
    thread_counts = [1, 2, 4, 8]
    # filter to not exceed machine capacity
    max_cores = os.cpu_count() or 1
    thread_counts = [t for t in thread_counts if t <= max_cores]
    if max_cores not in thread_counts:
        thread_counts.append(max_cores)
    
    durations = []
    for t in thread_counts:
        print(f"testing with {t} threads...")
        d = run_simulation(config_file, t)
        durations.append(d)
        print(f"duration: {d:.2f}s")
    
    # calculate speedup
    base_time = durations[0]
    speedups = [base_time / d for d in durations]
    
    # generate plot
    plt.figure(figsize=(10, 5))
    
    # plot 1: execution time
    plt.subplot(1, 2, 1)
    plt.bar([str(t) for t in thread_counts], durations, color='skyblue')
    plt.xlabel('threads')
    plt.ylabel('time (s)')
    plt.title('execution time vs threads')
    
    # plot 2: speedup
    plt.subplot(1, 2, 2)
    plt.plot([str(t) for t in thread_counts], speedups, marker='o', color='green')
    plt.axhline(y=1, color='red', linestyle='--')
    plt.xlabel('threads')
    plt.ylabel('speedup (x)')
    plt.title('speedup vs threads')
    
    plt.tight_layout()
    plt.savefig('out/benchmark_results.png')
    print("\nbenchmark plot saved as 'out/benchmark_results.png'")

if __name__ == "__main__":
    # using specified config file, default is spherodvp
    parser = argparse.ArgumentParser(description="Run PhysiCell benchmark.")
    parser.add_argument(
        "-c", "--config", 
        type=str, 
        default="projects/spheroDvp/config/PhysiCell_settings.xml",
        help="Path to the PhysiCell XML configuration file"
    )
    args = parser.parse_args()

    if os.path.exists(args.config):
        run_benchmark(args.config)
    else:
        print(f"error: config file not found at {args.config}")
