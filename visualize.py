import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

def plot_truss(nodes, members, areas, U=None, stresses=None, scale_factor=100, title='Truss'):
    """
    Plot truss structure with optional deformed shape.
    
    Parameters:
    - nodes: list of (x,y) coordinates
    - members: list of (i,j,type) tuples
    - areas: array of member cross-sectional areas
    - stresses: optional array of member stresses (Pa), used to color elements
    - U: displacement vector (optional, if provided shows deformed shape)
    - scale_factor: scale for displacement visualization
    - title: plot title
    """
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Normalize areas for line width visualization
    min_area = np.min(areas)
    max_area = np.max(areas)
    if max_area > min_area:
        normalized_areas = 1 + 6 * (areas - min_area) / (max_area - min_area)
    else:
        normalized_areas = np.ones_like(areas) * 3
    
    # Plot original structure
    for idx, (i, j, mtype) in enumerate(members):
        xi, yi = nodes[i]
        xj, yj = nodes[j]
        
        # If stresses provided → color shows tension/compression
        if stresses is not None:
            color = 'red' if stresses[idx] > 0 else 'blue'
        else:
            # otherwise use your type-based colors
            color_map = {'top': 'blue', 'bottom': 'green', 'diag': 'red'}
            color = color_map.get(mtype, 'gray')
        
        ax.plot([xi, xj], [yi, yj], color=color,
                linewidth=normalized_areas[idx], alpha=0.8)

    # Plot deformed structure if displacements provided
    if U is not None:
        nodes_def = []
        for k, (x, y) in enumerate(nodes):
            ux = U[2*k]
            uy = U[2*k + 1]
            nodes_def.append((x + scale_factor * ux, y + scale_factor * uy))
        
        for idx, (i, j, mtype) in enumerate(members):
            xi, yi = nodes_def[i]
            xj, yj = nodes_def[j]
            ax.plot([xi, xj], [yi, yj], 'k--', linewidth=1, alpha=0.8)
    
    # Plot nodes
    for k, (x, y) in enumerate(nodes):
        ax.plot(x, y, 'ko', markersize=8, zorder=5)
        ax.text(x, y + 0.3, f'N{k}', ha='center', fontsize=9)
    
    ax.set_xlabel('x (m)')
    ax.set_ylabel('y (m)')
    ax.set_title(title)
    ax.grid(True, alpha=0.3)
    ax.axis('equal')
    
    plt.tight_layout()
    return fig, ax

def plot_stress_diagram(members, stresses, yield_stress):
    """Plot bar chart of member stresses with yield limit."""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    member_labels = [f"M{i} ({m[2]})" for i, m in enumerate(members)]
    colors = ['red' if abs(s) > yield_stress else 'blue' for s in stresses]
    
    ax.bar(range(len(stresses)), stresses / 1e6, color=colors, alpha=0.7)
    ax.axhline(y=yield_stress / 1e6, color='r', linestyle='--', label='Yield stress')
    ax.axhline(y=-yield_stress / 1e6, color='r', linestyle='--')
    ax.set_xticks(range(len(stresses)))
    ax.set_xticklabels(member_labels, rotation=45, ha='right')
    ax.set_ylabel('Stress (MPa)')
    ax.set_title('Member Stresses')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    return fig, ax


def plot_optimization_history(history):
    """Plot optimization history if available."""
    if not history:
        return None, None
    
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    
    # Objective function
    axes[0, 0].plot(history['iteration'], history['objective'])
    axes[0, 0].set_xlabel('Iteration')
    axes[0, 0].set_ylabel('Volume (m³)')
    axes[0, 0].set_title('Objective Function')
    axes[0, 0].grid(True, alpha=0.3)
    
    # Design variables
    axes[0, 1].plot(history['iteration'], history['A_top'], label='A_top')
    axes[0, 1].plot(history['iteration'], history['A_bot'], label='A_bot')
    axes[0, 1].plot(history['iteration'], history['A_diag'], label='A_diag')
    axes[0, 1].set_xlabel('Iteration')
    axes[0, 1].set_ylabel('Area (m²)')
    axes[0, 1].set_title('Design Variables')
    axes[0, 1].legend()
    axes[0, 1].grid(True, alpha=0.3)
    
    # Max stress
    axes[1, 0].plot(history['iteration'], np.array(history['max_stress']) / 1e6)
    axes[1, 0].axhline(y=history['yield_stress'] / 1e6, color='r', linestyle='--', label='Limit')
    axes[1, 0].set_xlabel('Iteration')
    axes[1, 0].set_ylabel('Max Stress (MPa)')
    axes[1, 0].set_title('Maximum Stress')
    axes[1, 0].legend()
    axes[1, 0].grid(True, alpha=0.3)
    
    # Deflection
    axes[1, 1].plot(history['iteration'], np.abs(history['deflection']) * 1000)
    axes[1, 1].axhline(y=history['max_deflection'] * 1000, color='r', linestyle='--', label='Limit')
    axes[1, 1].set_xlabel('Iteration')
    axes[1, 1].set_ylabel('Deflection (mm)')
    axes[1, 1].set_title('Center Deflection')
    axes[1, 1].legend()
    axes[1, 1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    return fig, axes
