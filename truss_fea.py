import numpy as np

def member_length_and_cosines(node_i, node_j):
    xi, yi = node_i
    xj, yj = node_j
    dx = xj - xi
    dy = yj - yi
    L = np.hypot(dx, dy)
    c = dx / L
    s = dy / L
    return L, c, s

def assemble_global_stiffness(nodes, members, areas, E):
    # nodes: list of (x,y)
    # members: list of (i,j,type)
    n = len(nodes)
    K = np.zeros((2 * n, 2 * n))
    lengths = []
    for idx, (i, j, mtype) in enumerate(members):
        node_i = nodes[i]
        node_j = nodes[j]
        L, c, s = member_length_and_cosines(node_i, node_j)
        A = areas[idx]
        k_local = (A * E / L) * np.array([
            [ c*c, c*s, -c*c, -c*s],
            [ c*s, s*s, -c*s, -s*s],
            [-c*c,-c*s,  c*c,  c*s],
            [-c*s,-s*s,  c*s,  s*s]
        ])
        dof_map = [2*i, 2*i+1, 2*j, 2*j+1]
        for a in range(4):
            for b in range(4):
                K[dof_map[a], dof_map[b]] += k_local[a, b]
        lengths.append(L)
    return K, np.array(lengths)

def apply_boundary_conditions(K, F, fixed_dofs):
    # returns reduced K and F and a mask of free dofs
    n = K.shape[0]
    all_dofs = np.arange(n)
    fixed = np.array(sorted(set(fixed_dofs)), dtype=int)
    free = np.setdiff1d(all_dofs, fixed)
    Kff = K[np.ix_(free, free)]
    Ff = F[free]
    return Kff, Ff, free

def recover_full_displacements(displacements_free, free_dofs, total_dofs):
    U = np.zeros(total_dofs)
    U[free_dofs] = displacements_free
    return U

def solve_displacements(K, F, fixed_dofs):
    Kff, Ff, free = apply_boundary_conditions(K, F, fixed_dofs)
    # Solve
    if Kff.size == 0:
        U = np.zeros(K.shape[0])
        return U
    uf = np.linalg.solve(Kff, Ff)
    U = recover_full_displacements(uf, free, K.shape[0])
    return U

def member_forces(nodes, members, areas, E, U):
    forces = []
    stresses = []
    lengths = []
    for idx, (i, j, mtype) in enumerate(members):
        xi, yi = nodes[i]
        xj, yj = nodes[j]
        L, c, s = member_length_and_cosines((xi, yi), (xj, yj))
        dof_map = [2*i, 2*i+1, 2*j, 2*j+1]
        ue = U[dof_map]
        # axial extension = [-c -s c s] * ue
        axial = np.array([-c, -s, c, s]).dot(ue)
        force = (areas[idx] * E / L) * axial
        stress = force / areas[idx]
        forces.append(force)
        stresses.append(stress)
        lengths.append(L)
    return np.array(forces), np.array(stresses), np.array(lengths)

def total_volume(areas, lengths):
    return float(np.sum(areas * lengths))
