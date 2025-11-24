# Quick Reference Guide - Truss Optimization Project

## File Structure

```
me782/
├── Core Implementation
│   ├── truss_fea.py           - FEA solver (stiffness, solve, forces)
│   ├── optimize_truss.py      - SLSQP optimization wrapper
│   ├── visualize.py           - Plotting utilities
│   └── generate_ml_data.py    - Dataset generation for ML
│
├── Executable Scripts
│   ├── run.py                 - Main optimization script
│   └── analyze_dataset.py     - Dataset analysis tool
│
├── Documentation
│   ├── README.md              - Project overview and usage
│   ├── PROJECT_SUMMARY.md     - Detailed technical summary
│   └── QUICK_REFERENCE.md     - This file
│
├── Configuration
│   └── requirements.txt       - Python dependencies
│
└── Generated Outputs
    ├── truss_structure.png    - Truss visualization
    ├── stress_diagram.png     - Member stress bars
    ├── dataset_analysis.png   - Dataset histograms
    ├── dataset_scatter.png    - Dataset scatter plots
    ├── fea_samples.csv        - ML training data (CSV)
    └── fea_samples_full.npz   - ML training data (NPZ)
```

## Commands Cheat Sheet

### Setup (one-time)
```powershell
pip install -r requirements.txt
```

### Run Optimization
```powershell
python run.py
```
**Outputs:** Console results + `truss_structure.png` + `stress_diagram.png`

### Generate Training Data
```powershell
python generate_ml_data.py
```
**Outputs:** `fea_samples.csv` + `fea_samples_full.npz` (500 samples by default)

### Analyze Dataset
```powershell
python analyze_dataset.py
```
**Outputs:** Statistics + `dataset_analysis.png` + `dataset_scatter.png`

## Key Functions Reference

### `truss_fea.py`
```python
# Assemble global stiffness matrix
K, lengths = assemble_global_stiffness(nodes, members, areas, E)

# Solve for displacements
U = solve_displacements(K, F_global, fixed_dofs)

# Calculate member forces and stresses
forces, stresses, lengths = member_forces(nodes, members, areas, E, U)

# Compute total volume
vol = total_volume(areas, lengths)
```

### `optimize_truss.py`
```python
# Run optimization
result = optimize_truss(
    nodes, members, E, F_global, fixed_dofs,
    yield_stress=250e6,
    max_deflection=0.05,
    A_min=1e-5,
    x0=[1e-3, 1e-3, 1e-3]  # Initial guess
)

# Extract optimal design
A_top, A_bot, A_diag = result.x
```

### `visualize.py`
```python
# Plot truss structure
fig, ax = plot_truss(nodes, members, areas, U, scale_factor=100)

# Plot stress diagram
fig, ax = plot_stress_diagram(members, stresses, yield_stress)
```

### `generate_ml_data.py`
```python
# Generate samples
samples = generate_fea_samples(
    nodes, members, E, F_global, fixed_dofs,
    n_samples=1000,
    A_range=(1e-5, 1e-3)
)

# Save to CSV
save_samples_to_csv(samples, 'fea_samples.csv')

# Save full data to NPZ
save_samples_full(samples, 'fea_samples_full.npz')
```

## Customization Guide

### Change Truss Geometry
Edit `run.py` → `example_truss()` function:
```python
nodes = [(x1, y1), (x2, y2), ...]
members = [(i, j, 'type'), ...]  # type: 'top', 'bottom', 'diag'
```

### Modify Material Properties
Edit `run.py` → `main()` function:
```python
E = 210e9              # Young's modulus (Pa)
yield_stress = 250e6   # Yield strength (Pa)
```

### Change Loading
Edit `run.py` → `main()` function:
```python
F = np.zeros(2 * len(nodes))
F[2*node_id + 1] = -50000.0  # Apply 50 kN downward at node
```

### Adjust Constraints
Edit `run.py` → `main()` function:
```python
max_deflection = 0.05   # Maximum deflection (m)
A_min = 1e-5           # Minimum area (m²)
```

### Generate More Samples
Edit `generate_ml_data.py` → `__main__` section:
```python
samples = generate_fea_samples(..., n_samples=5000)  # Change 500 to 5000
```

## Typical Workflow

### Workflow 1: Design Optimization
1. Define geometry in `run.py`
2. Set material properties and constraints
3. Run: `python run.py`
4. Examine results and plots
5. Iterate if needed

### Workflow 2: ML Data Preparation
1. Run optimization to validate setup
2. Generate dataset: `python generate_ml_data.py`
3. Analyze dataset: `python analyze_dataset.py`
4. Check feasibility ratio (should be >50%)
5. Adjust sampling range if needed
6. Use datasets to train ML model (future work)

### Workflow 3: Parameter Study
1. Modify one parameter (e.g., load magnitude)
2. Run optimization
3. Record results
4. Repeat for different parameter values
5. Compare designs

## Troubleshooting

### Optimization fails to converge
- **Cause:** Infeasible initial guess or constraints too tight
- **Solution:** 
  - Increase `A_min` or initial areas
  - Relax `max_deflection` constraint
  - Check if load is reasonable for geometry

### Stress constraint always violated in dataset
- **Cause:** Sampling range too small (areas too small)
- **Solution:** Increase `A_range` upper bound in `generate_fea_samples()`

### Plots not displaying
- **Cause:** Running in headless environment
- **Solution:** Comment out `plt.show()` or run locally

### Singular matrix error
- **Cause:** Unstable truss geometry (mechanism)
- **Solution:** Check node connectivity, ensure proper support conditions

## Performance Tips

- **Faster optimization:** Reduce `maxiter` in `optimize_truss.py`
- **More accurate:** Decrease `ftol` to 1e-12
- **Large datasets:** Use `save_samples_full()` with compression
- **Memory concerns:** Generate samples in batches

## Units Reference

| Quantity | Unit | Typical Range |
|----------|------|---------------|
| Length | m | 0.1 - 20 |
| Area | m² | 1e-5 - 1e-2 |
| Force | N | 1e3 - 1e6 |
| Stress | Pa | 1e6 - 500e6 |
| Young's Modulus | Pa | 200e9 - 210e9 (steel) |
| Displacement | m | -0.2 - 0.2 |
| Volume | m³ | 0.001 - 0.1 |

## Common Design Variables Ranges

```python
# Typical for small pedestrian bridge
A_range = (1e-5, 1e-3)  # 0.1 cm² to 10 cm²

# Typical for larger structure
A_range = (1e-4, 1e-2)  # 1 cm² to 100 cm²
```

## Contact & Support

For issues or questions:
1. Check `PROJECT_SUMMARY.md` for detailed explanations
2. Review code comments in each module
3. Verify input units and constraints
4. Test with simple geometry first

---

**Last Updated:** November 23, 2025  
**Version:** 1.0 (Phase 1 - FEA + Optimization Complete)
