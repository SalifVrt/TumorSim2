import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import math

def analyze_sensitivity(csv_file=None):
    # Chemins relatifs au script
    base_dir = os.path.dirname(os.path.abspath(__file__))
    if csv_file is None:
        csv_file = os.path.join(base_dir, 'time_series_data.csv')

    if not os.path.exists(csv_file):
        print(f"Fichier {csv_file} introuvable. Lancez run_parameter_sweep.py d'abord.")
        return

    df = pd.read_csv(csv_file)
    
    if df.empty:
        print("Aucune donnée trouvée.")
        return
    
    parameters = df['parameter'].unique()
    num_params = len(parameters)

    # Calcul de la grille (2 colonnes)
    cols = 2
    rows = math.ceil(num_params / cols)

    fig, axes = plt.subplots(rows, cols, figsize=(15, 6 * rows))
    axes = axes.flatten()

    fig.suptitle('Analyse de Sensibilité Globale', fontsize=18, fontweight='bold')

    for i, param in enumerate(parameters):
        param_data = df[df['parameter'] == param].sort_values(['multiplier', 'time'])
        
        # On utilise le multiplicateur pour la couleur (plus facile à comparer)
        sns.lineplot(ax=axes[i], data=param_data, x='time', y='cell_count', 
                     hue='multiplier', marker='o', palette='coolwarm', linewidth=2)
        
        # Récupérer la valeur de base (multiplier == 1.0) pour l'afficher dans le titre
        base_val_subset = param_data[param_data['multiplier'] == 1.0]
        base_val = base_val_subset['value'].iloc[0] if not base_val_subset.empty else "N/A"
        
        axes[i].set_title(f'{param}\n(Valeur de base : {base_val})', fontsize=14, pad=10)
        axes[i].set_xlabel('Temps (min)')
        axes[i].set_ylabel('Nombre de cellules')
        axes[i].legend(title='Coefficient', loc='upper left', frameon=True, fontsize='small')
        axes[i].grid(True, linestyle='--', alpha=0.6)

    # Nettoyage des axes vides si nécessaire
    for j in range(i + 1, len(axes)):
        fig.delaxes(axes[j])

    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    
    # Dossier de sortie
    output_dir = os.path.join(base_dir, 'out')
    os.makedirs(output_dir, exist_ok=True)
    output_png = os.path.join(output_dir, 'sensitivity_analysis.png')
    
    plt.savefig(output_png)
    print(f"\nAnalyse terminée. Fichier généré : {output_png}")
    plt.show()

if __name__ == "__main__":
    sns.set_theme(style="whitegrid")
    analyze_sensitivity()
