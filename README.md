# Planar Truss Bridge Optimisation (FEA + SLSQP)

This project implements a lightweight 2D truss FEA solver and an optimisation routine (SLSQP) to
minimise total truss volume subject to stress and deflection constraints.

## Files

- `truss_fea.py`: Lightweight truss FEA utilities (assemble, solve, member forces, volume).
- `optimize_truss.py`: Optimisation wrapper using SLSQP; design variables are `A_top`, `A_bot`, `A_diag`.
- `run.py`: Example truss geometry, problem parameters, and script to run optimisation with visualization.
- `visualize.py`: Plotting utilities for truss structure, stress diagrams, and optimization history.
- `generate_ml_data.py`: Generate FEA sample datasets for future ML model training.
- `analyze_dataset.py`: Statistical analysis and visualization of generated datasets.
- `requirements.txt`: Python package requirements.

## Usage

### 1. Setup Environment

Create a virtual environment and install requirements:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Run Optimization

Run the example optimization with visualization:

```powershell
python run.py
```

This will:
- Optimize the truss design to minimize volume
- Print optimization results and final design
- Generate and save plots:
  - `truss_structure.png`: Truss geometry with deformed shape
  - `stress_diagram.png`: Member stress visualization

### 3. Generate ML Training Data

Generate FEA samples for machine learning model training:

```powershell
python generate_ml_data.py
```

This creates:
- `fea_samples.csv`: Simple CSV with design variables and key outputs
- `fea_samples_full.npz`: Full dataset including all member stresses and node displacements

### 4. Analyze Generated Dataset

Examine the dataset statistics and visualizations:

```powershell
python analyze_dataset.py
```

This creates:
- `dataset_analysis.png`: Histograms of design variables and responses
- `dataset_scatter.png`: Scatter plots showing relationships between volume and constraints
- Console output with detailed statistics and best feasible design from random samples

## Problem Description

**Design Variables:**
- `A_top`: Cross-sectional area of top chord members (m²)
- `A_bot`: Cross-sectional area of bottom chord members (m²)  
- `A_diag`: Cross-sectional area of diagonal members (m²)

**Objective:**
Minimize total volume = Σ(Area × Length) for all members

**Constraints:**
- Stress constraint: |σᵢ| ≤ σ_yield for all members
- Deflection constraint: |u_y(center)| ≤ u_max
- Minimum area: A ≥ A_min for all members

**Default Parameters:**
- Material: Steel (E = 210 GPa, σ_yield = 250 MPa)
- Applied load: 50 kN downward at center bottom node
- Max deflection: 50 mm
- Min area: 1×10⁻⁵ m²

## Results

The optimization successfully converges to a design with:
- Total volume: ~0.00486 m³
- Max stress: ~250 MPa (at constraint limit)
- Center deflection: ~19.4 mm (well within 50 mm limit)

## Future Work (ML Acceleration)

The `generate_ml_data.py` script prepares datasets for training surrogate models (e.g., Neural Networks) 
to predict FEA outputs from design variables. This can significantly speed up optimization by replacing 
costly FEA calls with fast ML predictions.

## Notes:
- The current example uses a small synthetic 6-node truss with 10 members. The layout and choices
  (loads, BCs, limits) are configurable in `run.py`.
- The ML acceleration phase is intentionally left out (as requested).
