import matplotlib.pyplot as plt
import numpy as np

def render_stadium_view(sim, ai, heatmap, flow_u, flow_v, show_heat, show_flow, show_pred):
    plt.style.use('dark_background')
    fig, ax = plt.subplots(figsize=(10, 6), facecolor='#0E1117')
    ax.set_facecolor('#0E1117')

    # Dramatic Emergency Pulse & Camera Shake 
    if ai.state == "Emergency Surge!":
        fig.patch.set_facecolor('#2A0000') 
        ax.set_facecolor('#2A0000')
        shake = np.random.uniform(-0.5, 0.5)
        ax.set_xlim(0 + shake, 100 + shake)
        ax.set_ylim(0 + shake, 100 + shake)

    # Blueprint Zone Overlay 
    ax.axhline(50, color='#333333', linestyle='--', linewidth=1, alpha=0.5)
    ax.axvline(50, color='#333333', linestyle='--', linewidth=1, alpha=0.5)
    
    zones = [("ZONE 1 (NW)", 5, 95, ai.zone_hr[0]), ("ZONE 2 (NE)", 95, 95, ai.zone_hr[1]),
             ("ZONE 3 (SW)", 5, 5, ai.zone_hr[2]),  ("ZONE 4 (SE)", 95, 5, ai.zone_hr[3])]
    
    for name, x, y, hr in zones:
        color = '#FF3333' if hr > 110 else '#00FFFF'
        ha = 'left' if x < 50 else 'right'
        va = 'top' if y > 50 else 'bottom'
        ax.text(x, y, f"{name}\nHR: {int(hr)}", color=color, ha=ha, va=va, 
                fontsize=8, fontweight='bold', alpha=0.7, fontfamily='monospace')

    # 1. Density Heatmap Toggle
    if show_heat:
        ax.imshow(heatmap.T, origin='lower', extent=[0, 100, 0, 100], 
                  cmap='magma', alpha=0.5, interpolation='bicubic')

    # 2. Flow Field Vector Arrows 
    if show_flow:
        X, Y = np.meshgrid(np.arange(5, 100, 10), np.arange(5, 100, 10))
        ax.quiver(X, Y, flow_u.T, flow_v.T, color='#00FFFF', alpha=0.4, scale=25, headwidth=4)

    # 3. Intent Prediction Hotspots 
    if show_pred and sim.pheromones_active:
        for path in sim.active_paths:
            circle_pred = plt.Circle(path, 12, color='#FF00FF', fill=False, linestyle='dashed', linewidth=2, alpha=0.8)
            ax.add_patch(circle_pred)
            ax.text(path[0], path[1]+15, "PREDICTED CONGESTION", color='#FF00FF', ha='center', fontsize=8, fontweight='bold')

    # 4. Digital Pheromones
    if sim.pheromones_active:
        for path in sim.active_paths:
            color = '#00FF00' if ai.state == "Emergency Surge!" else '#FFD700'
            ax.add_patch(plt.Circle(path, 18, color=color, alpha=0.1))

    # 5. Agents
    # --- MODIFY: # 5. Agents (Around line 45) ---
    
    # --- NEW: Dynamic Color Array based on Personas ---
    colors = np.empty(sim.num_agents, dtype=object)
    if ai.state == "Emergency Surge!":
        colors[sim.personas == 0] = '#FF3333' # Standard (Panic Red)
        colors[sim.personas == 1] = '#FF9900' # Family (Panic Orange)
        colors[sim.personas == 2] = '#FF00FF' # Stubborn (Remains Magenta)
    else:
        colors[sim.personas == 0] = '#00FFFF' # Standard (Cyan)
        colors[sim.personas == 1] = '#FFFF00' # Family (Yellow)
        colors[sim.personas == 2] = '#FF00FF' # Stubborn (Magenta)

    # Apply the colors array instead of a single color
    ax.scatter(sim.positions[:, 0], sim.positions[:, 1], c=colors, s=40, alpha=0.1, edgecolors='none')
    ax.scatter(sim.positions[:, 0], sim.positions[:, 1], c=colors, s=8, alpha=0.9, edgecolors='none')
    # 6. Infrastructure
    ax.scatter([15, 85], [50, 50], c='#FFD700', s=150, marker='+', linewidths=3)
    ax.scatter([20, 50, 80], [0, 0, 0], c='#00FF00', s=150, marker='s')

    if ai.state != "Emergency Surge!":
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 100)
        
    ax.axis('off')
    plt.tight_layout(pad=0)
    return fig