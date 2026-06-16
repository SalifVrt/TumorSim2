import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import math
from pathlib import Path

def analyze_sensitivity(csv_file: str = None):
    # Default to the src directory where run_parameter_sweep saves the CSV
    base_dir = Path(__file__).resolve().parent
    
    if csv_file is None:
        csv_path = base_dir.parent / 'out' / 'time_series_data.csv'
    else:
        csv_path = Path(csv_file)

    if not csv_path.exists():
        print(f"Error: File {csv_path} not found. Please run run_parameter_sweep.py first.")
        return

    df = pd.read_csv(csv_path)
    
    if df.empty:
        print("Error: No data found in the CSV.")
        return
    
    parameters = df['parameter'].unique()
    num_params = len(parameters)

    # Grid calculation (2 columns)
    cols = 2
    rows = math.ceil(num_params / cols)

    fig, axes = plt.subplots(rows, cols, figsize=(15, 6 * rows))
    axes = axes.flatten()

    fig.suptitle('Global Sensitivity Analysis', fontsize=18, fontweight='bold')

    for i, param in enumerate(parameters):
        param_data = df[df['parameter'] == param].sort_values(['multiplier', 'time'])
        
        sns.lineplot(ax=axes[i], data=param_data, x='time', y='cell_count', 
                     hue='multiplier', marker='o', palette='coolwarm', linewidth=2)
        
        # Retrieve base value (multiplier == 1.0) for the title
        base_val_subset = param_data[param_data['multiplier'] == 1.0]
        base_val = base_val_subset['value'].iloc[0] if not base_val_subset.empty else "N/A"
        
        axes[i].set_title(f'{param}\n(Base Value: {base_val})', fontsize=14, pad=10)
        axes[i].set_xlabel('Time (min)')
        axes[i].set_ylabel('Cell Count')
        axes[i].legend(title='Multiplier', loc='upper left', frameon=True, fontsize='small')
        axes[i].grid(True, linestyle='--', alpha=0.6)

    # Clean up empty axes if the number of parameters is odd
    for j in range(len(parameters), len(axes)):
        fig.delaxes(axes[j])

    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    
    # Output directory handling
    output_dir = csv_path.parent
    output_dir.mkdir(exist_ok=True)
    output_png = output_dir / 'sensitivity_analysis.png'
    
    plt.savefig(output_png)
    print(f"\nAnalysis complete. Plot generated at: {output_png}")
    
    # plt.show() # Uncomment if you want the window to pop up directly after the run

if __name__ == "__main__":
    sns.set_theme(style="whitegrid")
    analyze_sensitivity()