import numpy as np

class CrowdSim:
    def __init__(self, num_agents=800):
        self.num_agents = num_agents
        self.positions = np.random.rand(num_agents, 2) * [100, 40] + [0, 60]
        self.goals = np.ones((num_agents, 2)) * 50
        
        # --- NEW: The Chaos Factor (Personas) ---
        # 0 = Standard (80%), 1 = Family (10%), 2 = Stubborn/VIP (10%)
        self.personas = np.random.choice([0, 1, 2], p=[0.8, 0.1, 0.1], size=num_agents)
        
        # Base speeds adjusted by persona
        base_speeds = np.random.uniform(0.8, 1.8, num_agents)
        base_speeds[self.personas == 1] *= 0.6  # Families move 40% slower
        base_speeds[self.personas == 2] *= 1.3  # Stubborn agents move faster/aggressively
        self.speeds = base_speeds
        
        self.velocities = np.zeros((num_agents, 2)) 
        self.pheromones_active = False
        self.active_paths = []
        self.ai_enabled = True 
        self.total_wait_time = 0.0 
        self.baseline_crush_incidents = 0
        self.ai_crush_incidents = 0
        
        self.panic_multiplier = 1.0
        self.scenario_step = 0 
        self.target_goals = np.copy(self.goals)

    # 👇 THIS is the line that was missing or misaligned! 👇
    def update(self):
        # Slowly transition goals to create "waves"
        if self.scenario_step > 0:
            mask = np.random.rand(self.num_agents) < 0.05 
            # --- NEW: Stubborn agents refuse to follow the AI waves ---
            mask = mask & (self.personas != 2) 
            self.goals[mask] = self.target_goals[mask]
            self.scenario_step -= 1

        # 1. Goal Attraction Force
        direction = self.goals - self.positions
        dist = np.linalg.norm(direction, axis=1, keepdims=True)
        dist[dist == 0] = 1
        
        # Wait Time Metric 
        stuck_mask = (dist.flatten() > 5.0) & (np.linalg.norm(self.velocities, axis=1) < 0.2)
        self.total_wait_time += np.sum(stuck_mask) * 0.1
        desired_velocity = (direction / dist) * (self.speeds[:, None] * self.panic_multiplier)

        # 2. Social Force / Repulsion 
        diff = self.positions[:, np.newaxis, :] - self.positions[np.newaxis, :, :]
        dist_matrix = np.linalg.norm(diff, axis=-1)
        np.fill_diagonal(dist_matrix, np.inf)
        
        repulsion_radius = 2.5
        mask = dist_matrix < repulsion_radius
        
        # Crush Incident Tracking 
        crush_mask = dist_matrix < 0.5
        crush_count = np.sum(crush_mask) // 2 
        if self.ai_enabled:
            self.ai_crush_incidents += crush_count
        else:
            self.baseline_crush_incidents += crush_count

        repulsion_force = np.sum((diff / (dist_matrix[..., np.newaxis]**2 + 1e-5)) * mask[..., np.newaxis], axis=1)
        
        # 3. Update Velocities (Momentum + Goal + Repulsion)
        self.velocities = (0.7 * self.velocities) + (0.3 * desired_velocity) + (repulsion_force * 0.15)
        self.positions += self.velocities

        # Aggressive Panic Jitter
        noise_level = 0.3 if self.panic_multiplier == 1.0 else 2.0
        self.positions += np.random.randn(self.num_agents, 2) * noise_level
        
        self.positions = np.clip(self.positions, 0, 100)