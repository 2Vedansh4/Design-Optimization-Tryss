import numpy as np
import matplotlib.pyplot as plt
import pandas as pd

def analyze_dataset(csv_file='fea_samples.csv', npz_file='fea_samples_full.npz'):
    """Analyze and visualize the generated FEA dataset."""
    
    # Load CSV data
    df = pd.read_csv(csv_file)
    
    print("="*60)
    print("FEA Dataset Analysis")
    print("="*60)
    print(f"\nDataset size: {len(df)} samples")
    print(f"\nColumns: {list(df.columns)}")
    
    print("\n" + "-"*60)
    print("Design Variables Statistics:")
    print("-"*60)
    print(df[['A_top', 'A_bot', 'A_diag']].describe())
    
    print("\n" + "-"*60)
    print("Response Variables Statistics:")
    print("-"*60)
    print(df[['volume', 'max_stress', 'center_deflection']].describe())
    
    # Check constraint violations
    yield_stress = 250e6  # Pa
    max_deflection = 0.05  # m
    
    stress_violations = df['max_stress'] > yield_stress
    deflection_violations = df['center_deflection'].abs() > max_deflection
    
    print("\n" + "-"*60)
    print("Constraint Violations:")
    print("-"*60)
    print(f"Stress violations (>250 MPa): {stress_violations.sum()} ({100*stress_violations.mean():.1f}%)")
    print(f"Deflection violations (>50 mm): {deflection_violations.sum()} ({100*deflection_violations.mean():.1f}%)")
    print(f"Feasible designs: {(~stress_violations & ~deflection_violations).sum()} ({100*(~stress_violations & ~deflection_violations).mean():.1f}%)")
    
    # Find best feasible design
    feasible = df[~stress_violations & ~deflection_violations]
    if len(feasible) > 0:
        best_idx = feasible['volume'].idxmin()
        best = feasible.loc[best_idx]
        print("\n" + "-"*60)
        print("Best Feasible Design (from random samples):")
        print("-"*60)
        print(f"A_top:  {best['A_top']:.6e} m²")
        print(f"A_bot:  {best['A_bot']:.6e} m²")
        print(f"A_diag: {best['A_diag']:.6e} m²")
        print(f"Volume: {best['volume']:.6f} m³")
        print(f"Max stress: {best['max_stress']/1e6:.2f} MPa")
        print(f"Deflection: {best['center_deflection']*1000:.2f} mm")
    
    # Create visualizations
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    
    # Design variable distributions
    axes[0, 0].hist(df['A_top'] * 1e4, bins=30, alpha=0.7, color='blue', edgecolor='black')
    axes[0, 0].set_xlabel('A_top (cm²)')
    axes[0, 0].set_ylabel('Frequency')
    axes[0, 0].set_title('Top Member Area Distribution')
    axes[0, 0].grid(True, alpha=0.3)
    
    axes[0, 1].hist(df['A_bot'] * 1e4, bins=30, alpha=0.7, color='green', edgecolor='black')
    axes[0, 1].set_xlabel('A_bot (cm²)')
    axes[0, 1].set_ylabel('Frequency')
    axes[0, 1].set_title('Bottom Member Area Distribution')
    axes[0, 1].grid(True, alpha=0.3)
    
    axes[0, 2].hist(df['A_diag'] * 1e4, bins=30, alpha=0.7, color='red', edgecolor='black')
    axes[0, 2].set_xlabel('A_diag (cm²)')
    axes[0, 2].set_ylabel('Frequency')
    axes[0, 2].set_title('Diagonal Member Area Distribution')
    axes[0, 2].grid(True, alpha=0.3)
    
    # Response variable distributions
    axes[1, 0].hist(df['volume'] * 1e3, bins=30, alpha=0.7, color='purple', edgecolor='black')
    axes[1, 0].set_xlabel('Volume (dm³)')
    axes[1, 0].set_ylabel('Frequency')
    axes[1, 0].set_title('Total Volume Distribution')
    axes[1, 0].grid(True, alpha=0.3)
    
    axes[1, 1].hist(df['max_stress'] / 1e6, bins=30, alpha=0.7, color='orange', edgecolor='black')
    axes[1, 1].axvline(x=250, color='r', linestyle='--', linewidth=2, label='Yield limit')
    axes[1, 1].set_xlabel('Max Stress (MPa)')
    axes[1, 1].set_ylabel('Frequency')
    axes[1, 1].set_title('Maximum Stress Distribution')
    axes[1, 1].legend()
    axes[1, 1].grid(True, alpha=0.3)
    
    axes[1, 2].hist(df['center_deflection'] * 1000, bins=30, alpha=0.7, color='brown', edgecolor='black')
    axes[1, 2].axvline(x=-50, color='r', linestyle='--', linewidth=2, label='Deflection limit')
    axes[1, 2].set_xlabel('Center Deflection (mm)')
    axes[1, 2].set_ylabel('Frequency')
    axes[1, 2].set_title('Center Deflection Distribution')
    axes[1, 2].legend()
    axes[1, 2].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('dataset_analysis.png', dpi=150, bbox_inches='tight')
    print(f"\n✓ Saved visualization: dataset_analysis.png")
    
    # Scatter plot: volume vs constraints
    fig2, axes2 = plt.subplots(1, 2, figsize=(14, 6))
    
    # Volume vs Max Stress
    scatter1 = axes2[0].scatter(df['volume'] * 1e3, df['max_stress'] / 1e6, 
                                c=df['A_diag'] * 1e4, cmap='viridis', alpha=0.6, s=20)
    axes2[0].axhline(y=250, color='r', linestyle='--', linewidth=2, label='Yield limit')
    axes2[0].set_xlabel('Volume (dm³)')
    axes2[0].set_ylabel('Max Stress (MPa)')
    axes2[0].set_title('Volume vs Max Stress (colored by A_diag)')
    axes2[0].legend()
    axes2[0].grid(True, alpha=0.3)
    cbar1 = plt.colorbar(scatter1, ax=axes2[0])
    cbar1.set_label('A_diag (cm²)')
    
    # Volume vs Deflection
    scatter2 = axes2[1].scatter(df['volume'] * 1e3, df['center_deflection'] * 1000,
                                c=df['A_bot'] * 1e4, cmap='plasma', alpha=0.6, s=20)
    axes2[1].axhline(y=-50, color='r', linestyle='--', linewidth=2, label='Deflection limit')
    axes2[1].set_xlabel('Volume (dm³)')
    axes2[1].set_ylabel('Center Deflection (mm)')
    axes2[1].set_title('Volume vs Deflection (colored by A_bot)')
    axes2[1].legend()
    axes2[1].grid(True, alpha=0.3)
    cbar2 = plt.colorbar(scatter2, ax=axes2[1])
    cbar2.set_label('A_bot (cm²)')
    
    plt.tight_layout()
    plt.savefig('dataset_scatter.png', dpi=150, bbox_inches='tight')
    print(f"✓ Saved visualization: dataset_scatter.png")
    
    # Load and check NPZ file
    if npz_file:
        try:
            data = np.load(npz_file)
            print("\n" + "-"*60)
            print("NPZ File Contents:")
            print("-"*60)
            for key in data.files:
                print(f"{key}: shape {data[key].shape}, dtype {data[key].dtype}")
        except Exception as e:
            print(f"\nCould not load {npz_file}: {e}")
    
    plt.show()
    print("\n" + "="*60)
    print("Analysis complete!")
    print("="*60)

if __name__ == '__main__':
    analyze_dataset()
