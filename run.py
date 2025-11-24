import numpy as np
import matplotlib.pyplot as plt
from truss_fea import assemble_global_stiffness, solve_displacements, member_forces, total_volume
from optimize_truss_ml import optimize_truss_ml
from visualize import plot_truss, plot_stress_diagram, plot_optimization_history

def example_truss():
    # Define nodes (x,y) in meters howe truss
    nodes = [
        (0.0, 0.0),  #0
        (1, 0),    #1
        (2, 0.0),   #2
        (3, 0),   #3
        (4, 0.0),  #4
        (1, 1),  #5
        (2, 1),   #6
        (3, 1),   #7
       
    ]

    # members: (i,j,type) where type in {'top','bottom','diag'}
    members = [
        (0,1,'bottom'),
        (1,2,'bottom'),
        (2,3,'bottom'),
        (3,4,'bottom'),
        (5,6,'top'),
        (6,7,'top'),
        (0,5,'diag'),
        (5,1,'diag'),
        (5,2,'diag'),
        (6,2,'diag'),
        (7,2,'diag'),
        (7,3,'diag'),
        (7,4,'diag'),
    ]

    return nodes, members

def main():
    nodes, members = example_truss()
    E = 210e9
    # External force vector (2*n) N: apply downward load at center top node (node 6)
    n = len(nodes)
    F = np.zeros(2*n)
    load = 15000.0  # 15 kN downward
    F[2*2 + 1] = -load # Load applied at node 6 (DOF 13)

    # boundary conditions: fix node 0 both ux,uy; node 4 vertical only (roller)
    fixed_dofs = [0, 1, 2*4 +1]

    yield_stress = 250e6
    max_deflection = 0.05  # 5 cm
    A_min = 1e-5

    print('Starting optimisation...')
    # optimize_truss uses the default x0 and the new ftol/maxiter options
    res = optimize_truss_ml(members, yield_stress, max_deflection, A_min)
    print('\nOptimization result:')
    print(res)
    
    # Generate plots if optimization successful

    if res.success:
        A_top, A_bot, A_diag = res.x
        areas = build_area_vector(members, A_top, A_bot, A_diag, A_min)
        K, lengths = assemble_global_stiffness(nodes, members, areas, E)
        U = solve_displacements(K, F, fixed_dofs)
        forces, stresses, lengths = member_forces(nodes, members, areas, E, U)
        print('\nFinal areas (m^2): top={:.6e}, bottom={:.6e}, diag={:.6e}'.format(A_top, A_bot, A_diag))
        print('Total volume (m^3):', total_volume(areas, lengths))
        print('Max abs stress (Pa):', np.max(np.abs(stresses)))
        # print center deflection
        ys = np.array([p[1] for p in nodes])
        xs = np.array([p[0] for p in nodes])
        miny = ys.min()
        candidates = np.where(np.isclose(ys, miny))[0]
        midx = xs.mean()
        # idx will be node 2, the center bottom node
        idx = candidates[np.argmin(np.abs(xs[candidates] - midx))] 
        print('Center node index:', idx, 'vertical deflection (m):', U[2*idx + 1])
        
        # Generate and save plots
        print('\nGenerating visualizations...')
        
        # Plot truss structure with deformed shape
        fig1, _ = plot_truss(nodes, members, areas, U, scale_factor=30, 
                            title='Optimized Truss (dashed: deformed x30)')
        fig1.savefig('truss_structure.png', dpi=150, bbox_inches='tight')
        print('Saved: truss_structure.png')
        
        # Plot stress diagram
        fig2, _ = plot_stress_diagram(members, stresses, yield_stress)
        fig2.savefig('stress_diagram.png', dpi=150, bbox_inches='tight')
        print('Saved: stress_diagram.png')
        
        plt.show()

if __name__ == '__main__':
    main()