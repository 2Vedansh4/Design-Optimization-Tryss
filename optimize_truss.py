import numpy as np
from scipy.optimize import minimize
from truss_fea import assemble_global_stiffness, solve_displacements, member_forces, total_volume


def build_area_vector(members, A_top, A_bot, A_diag, A_min):
    areas = np.zeros(len(members))
    for idx, (i, j, mtype) in enumerate(members):
        if mtype == 'top':
            areas[idx] = max(A_top, A_min)
        elif mtype == 'bottom':
            areas[idx] = max(A_bot, A_min)
        else:
            areas[idx] = max(A_diag, A_min)
    return areas


def optimize_truss(nodes, members, E, F_global, fixed_dofs, yield_stress,
                   max_deflection, A_min, x0=None):
    # x: [A_top, A_bot, A_diag]
    if x0 is None:
        # Increased initial guess for better convergence near solution
        x0 = np.array([2e-4, 2e-4, 2e-4]) 

    lengths_cache = None

    def objective(x):
        A_top, A_bot, A_diag = x
        areas = build_area_vector(members, A_top, A_bot, A_diag, A_min)
        K, lengths = assemble_global_stiffness(nodes, members, areas, E)
        # objective is volume
        return total_volume(areas, lengths)

    def constraints_factory():
        cons = []

        # 1. Stress constraints (using smooth tension/compression for robustness)
        def stress_cons(x):
            A_top, A_bot, A_diag = x
            areas = build_area_vector(members, A_top, A_bot, A_diag, A_min)
            K, lengths = assemble_global_stiffness(nodes, members, areas, E)
            U = solve_displacements(K, F_global, fixed_dofs)
            _, stresses, _ = member_forces(nodes, members, areas, E, U)
            
            # Tension constraint: yield_stress - sigma_i >= 0
            g_tension = yield_stress - stresses
            
            # Compression constraint: yield_stress + sigma_i >= 0
            g_compression = yield_stress + stresses
            
            return np.concatenate((g_tension, g_compression))

        cons.append({'type': 'ineq', 'fun': lambda x: stress_cons(x)})

        # 2. Deflection constraint
        def deflection_cons(x):
            A_top, A_bot, A_diag = x
            areas = build_area_vector(members, A_top, A_bot, A_diag, A_min)
            K, lengths = assemble_global_stiffness(nodes, members, areas, E)
            U = solve_displacements(K, F_global, fixed_dofs)
            # detect central bottom node
            ys = np.array([p[1] for p in nodes])
            xs = np.array([p[0] for p in nodes])
            miny = ys.min()
            candidates = np.where(np.isclose(ys, miny))[0]
            midx = xs.mean()
            # choose candidate closest to midx
            idx = candidates[np.argmin(np.abs(xs[candidates] - midx))]
            uy = U[2*idx + 1]
            return max_deflection - abs(uy)

        # >>> FIX: APPEND THE DEFLECTION CONSTRAINT <<<
        cons.append({'type': 'ineq', 'fun': lambda x: deflection_cons(x)})

        return cons

    bnds = [(A_min, None), (A_min, None), (A_min, None)]
    cons = constraints_factory()

    # Relaxed options to help convergence near tight constraints
    res = minimize(objective, x0, method='SLSQP', bounds=bnds, constraints=cons,
                   options={'ftol':1e-7, 'disp': True, 'maxiter': 500})
    return res