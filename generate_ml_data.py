import csv
import numpy as np
from truss_fea import assemble_global_stiffness, solve_displacements, member_forces, total_volume
from optimize_truss import build_area_vector


def generate_fea_samples(nodes, members, E, F_global, fixed_dofs, 
                         n_samples=1000, A_range=(1e-5, 1e-3)):
    """
    Generate FEA samples for ML training by randomly sampling design variables.
    
    Parameters:
    - nodes: list of (x,y) node coordinates
    - members: list of (i,j,type) member definitions
    - E: Young's modulus
    - F_global: global force vector
    - fixed_dofs: list of fixed DOF indices
    - n_samples: number of samples to generate
    - A_range: tuple (min, max) for random area sampling
    
    Returns:
    - samples: list of dictionaries containing inputs and outputs
    """
    samples = []
    A_min, A_max = A_range
    
    for i in range(n_samples):
        # Random design variables
        A_top = np.random.uniform(A_min, A_max)
        A_bot = np.random.uniform(A_min, A_max)
        A_diag = np.random.uniform(A_min, A_max)
        
        # Build area vector
        areas = build_area_vector(members, A_top, A_bot, A_diag, A_min)
        
        # Run FEA
        K, lengths = assemble_global_stiffness(nodes, members, areas, E)
        U = solve_displacements(K, F_global, fixed_dofs)
        forces, stresses, _ = member_forces(nodes, members, areas, E, U)
        vol = total_volume(areas, lengths)
        
        # Find center deflection
        ys = np.array([p[1] for p in nodes])
        xs = np.array([p[0] for p in nodes])
        miny = ys.min()
        candidates = np.where(np.isclose(ys, miny))[0]
        midx = xs.mean()
        idx = candidates[np.argmin(np.abs(xs[candidates] - midx))]
        center_deflection = U[2*idx + 1]
        
        sample = {
            'A_top': A_top,
            'A_bot': A_bot,
            'A_diag': A_diag,
            'volume': vol,
            'max_stress': np.max(np.abs(stresses)),
            'center_deflection': center_deflection,
            'stresses': stresses.tolist(),
            'displacements': U.tolist()
        }
        samples.append(sample)
        
        if (i + 1) % 100 == 0:
            print(f'Generated {i+1}/{n_samples} samples')
    
    return samples


def save_samples_to_csv(samples, filename='fea_samples.csv'):
    """
    Save FEA samples to CSV file for ML training.
    
    Parameters:
    - samples: list of sample dictionaries
    - filename: output CSV filename
    """
    if not samples:
        print("No samples to save")
        return
    
    # Extract keys for CSV header (exclude list fields)
    keys = ['A_top', 'A_bot', 'A_diag', 'volume', 'max_stress', 'center_deflection']
    
    with open(filename, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        
        for sample in samples:
            row = {k: sample[k] for k in keys}
            writer.writerow(row)
    
    print(f'Saved {len(samples)} samples to {filename}')


def save_samples_full(samples, filename='fea_samples_full.npz'):
    """
    Save full FEA samples including stress and displacement arrays to NPZ file.
    
    Parameters:
    - samples: list of sample dictionaries
    - filename: output NPZ filename
    """
    if not samples:
        print("No samples to save")
        return
    
    # Convert to arrays
    inputs = np.array([[s['A_top'], s['A_bot'], s['A_diag']] for s in samples])
    volumes = np.array([s['volume'] for s in samples])
    max_stresses = np.array([s['max_stress'] for s in samples])
    center_deflections = np.array([s['center_deflection'] for s in samples])
    
    # Stack all stresses and displacements
    all_stresses = np.array([s['stresses'] for s in samples])
    all_displacements = np.array([s['displacements'] for s in samples])
    
    np.savez_compressed(filename,
                       inputs=inputs,
                       volumes=volumes,
                       max_stresses=max_stresses,
                       center_deflections=center_deflections,
                       stresses=all_stresses,
                       displacements=all_displacements)
    
    print(f'Saved {len(samples)} full samples to {filename}')


if __name__ == '__main__':
    # Example usage
    from run import example_truss
    import numpy as np
    
    nodes, members = example_truss()
    E = 210e9
    n = len(nodes)
    F = np.zeros(2*n)
    F[2*2 + 1] = -50000.0
    fixed_dofs = [0, 1, 2*4 + 1]
    
    print('Generating FEA samples for ML training...')
    samples = generate_fea_samples(nodes, members, E, F, fixed_dofs, n_samples=500)
    
    save_samples_to_csv(samples, 'fea_samples.csv')
    save_samples_full(samples, 'fea_samples_full.npz')
    
    print('\nSample statistics:')
    print(f"Volume range: {min(s['volume'] for s in samples):.6f} to {max(s['volume'] for s in samples):.6f} m³")
    print(f"Max stress range: {min(s['max_stress'] for s in samples)/1e6:.2f} to {max(s['max_stress'] for s in samples)/1e6:.2f} MPa")
    print(f"Deflection range: {min(s['center_deflection'] for s in samples)*1000:.2f} to {max(s['center_deflection'] for s in samples)*1000:.2f} mm")
