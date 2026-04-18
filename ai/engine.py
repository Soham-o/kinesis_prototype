import numpy as np

class KinesisAI:
    def __init__(self, sim):
        self.sim = sim
        self.state = "Nominal Operations"
        self.risk_score = 12.0 
        self.decision_log = ["System Initialized. Awaiting telemetry."]
        self.flow_efficiency = 100.0
        self.zone_hr = np.array([72, 74, 71, 73]) 

    def analyze_risk(self):
        """
        Analyzes simulation telemetry to determine crowd density and flow efficiency.
        
        Returns:
            tuple: (heatmap matrix, flow vector U, flow vector V)
        """
        # 1. Density Map
        heatmap, xedges, yedges = np.histogram2d(
            self.sim.positions[:, 0], self.sim.positions[:, 1], 
            bins=20, range=[[0, 100], [0, 100]]
        )
        max_density = np.max(heatmap)
        
        # 2. Flow Efficiency
        actual_speeds = np.linalg.norm(self.sim.velocities, axis=1)
        target_speeds = self.sim.speeds
        self.flow_efficiency = np.mean(actual_speeds / (target_speeds + 1e-5)) * 100
        self.flow_efficiency = min(100.0, max(0.0, self.flow_efficiency))
        
        # 3. Smarter Risk Engine 
        velocity_variance = np.var(np.linalg.norm(self.sim.velocities, axis=1))
        base_risk = (max_density * 1.5) + (velocity_variance * 5.0)
        self.risk_score = min(100, max(0, base_risk * (1.5 if self.sim.panic_multiplier > 1.0 else 1.0)))
        
        # 4. AI Decision Logging Logic
        if self.state == "Emergency Surge!" and len(self.decision_log) < 5:
            self.decision_log.insert(0, f"⚠️ CRITICAL: Zone {np.argmax(self.zone_hr)+1} HR spike detected.")
            if self.sim.ai_enabled:
                self.decision_log.insert(0, "🛡️ ACTUATING: De-cluttering visuals. Routing to Exits A, B, C.")
                
        elif self.state == "Halftime Rush" and len(self.decision_log) < 5:
            self.decision_log.insert(0, "🧠 PREDICTION: Mass egress to concessions detected.")
            if self.sim.ai_enabled:
                self.decision_log.insert(0, "✨ ACTUATING: Pheromone paths deployed. Balancing load.")

        self.decision_log = self.decision_log[:4]

        # 5. Biometric Zone Updates 
        mid_x, mid_y = 50, 50
        q1 = np.sum((self.sim.positions[:,0] < mid_x) & (self.sim.positions[:,1] >= mid_y))
        q2 = np.sum((self.sim.positions[:,0] >= mid_x) & (self.sim.positions[:,1] >= mid_y))
        q3 = np.sum((self.sim.positions[:,0] < mid_x) & (self.sim.positions[:,1] < mid_y))
        q4 = np.sum((self.sim.positions[:,0] >= mid_x) & (self.sim.positions[:,1] < mid_y))
        
        densities = np.array([q1, q2, q3, q4]) / self.sim.num_agents
        base_hr = 135 if self.state == "Emergency Surge!" else 75
        self.zone_hr = base_hr + (densities * 100) + np.random.randint(-2, 3, 4)

        # 6. Flow Field Calculation (For UI Quiver Plot)
        flow_u, flow_v = np.zeros((10, 10)), np.zeros((10, 10))
        for i in range(10):
            for j in range(10):
                mask = ((self.sim.positions[:,0] >= i*10) & (self.sim.positions[:,0] < (i+1)*10) &
                        (self.sim.positions[:,1] >= j*10) & (self.sim.positions[:,1] < (j+1)*10))
                if np.any(mask):
                    flow_u[i, j] = np.mean(self.sim.velocities[mask, 0])
                    flow_v[i, j] = np.mean(self.sim.velocities[mask, 1])

        return heatmap, flow_u, flow_v

    def trigger_intervention(self, scenario):
        self.state = scenario
        # Respect AI Toggle 
        if self.sim.ai_enabled:
            self.sim.pheromones_active = True
        else:
            self.sim.pheromones_active = False
            self.decision_log.insert(0, f"🚨 {scenario} TRIGGERED. (AI is OFF - No interventions)")
            
        if scenario == "Halftime Rush":
            self.sim.active_paths = [[15, 50], [85, 50]] 
            self.sim.panic_multiplier = 1.0
            self.sim.scenario_step = 60 
            
            for i in range(self.sim.num_agents):
                choice = np.random.choice([0, 1])
                self.sim.target_goals[i] = self.sim.active_paths[choice]
                
        elif scenario == "Emergency Surge!":
            self.sim.active_paths = [[20, 0], [50, 0], [80, 0]] 
            self.sim.panic_multiplier = 3.5 
            self.sim.scenario_step = 5 
            
            if self.sim.ai_enabled:
                self.decision_log.insert(0, "🛡️ TACTICAL: Calculating slower egress rate for Family clusters.")
                self.decision_log.insert(0, "⚠️ WARNING: 10% Non-compliant entities detected. Bypassing pheromones.")
            
            exits = np.array(self.sim.active_paths)
            for i in range(self.sim.num_agents):
                # Stubborn agents ignore emergency routing
                if self.sim.personas[i] == 2: 
                    continue 
                dists = np.linalg.norm(exits - self.sim.positions[i], axis=1)
                self.sim.target_goals[i] = exits[np.argmin(dists)]

    def process_nlp_command(self, command):
        """
        Parses natural language commands to trigger autonomous orchestration.
        
        Args:
            command (str): Raw text input from the operator interface.
        """
        # --- NEW: Security and Input Sanitization ---
        if not isinstance(command, str) or not command.strip():
            self.decision_log.insert(0, "⚠️ SYSTEM: Invalid or empty command received.")
            return

        # Sanitize input: lowercase and strip trailing/leading spaces
        cmd = command.lower().strip()
        self.decision_log.insert(0, f"🗣️ OPERATOR: '{command[:100]}'") # Capped at 100 chars for safety
        # 1. Intent Extraction (Simulated Embeddings)
        is_emergency = any(w in cmd for w in ["fire", "emergency", "panic", "evacuate", "crush", "threat"])
        is_halftime = any(w in cmd for w in ["halftime", "food", "rush", "concessions", "hungry"])
        is_optimize = any(w in cmd for w in ["optimize", "balance", "smooth", "flow", "fix"])
        is_clear = any(w in cmd for w in ["clear", "empty", "redirect", "move"])

        # 2. Entity Extraction (Zone Targeting)
        target_zone = None
        if "zone 1" in cmd: target_zone = 1
        elif "zone 2" in cmd: target_zone = 2
        elif "zone 3" in cmd: target_zone = 3
        elif "zone 4" in cmd: target_zone = 4

        # 3. Action Mapping & Execution
        if is_emergency:
            self.decision_log.insert(0, "🧠 KINESIS LLM: High-threat intent parsed. Activating Emergency Surge.")
            self.trigger_intervention("Emergency Surge!")
            if target_zone:
                self.decision_log.insert(0, f"⚠️ TACTICAL: Prioritizing rapid evacuation away from Zone {target_zone}.")
                self._evacuate_zone(target_zone)
                
        elif target_zone and is_clear:
            self.decision_log.insert(0, f"🧠 KINESIS LLM: Localized spatial clearing requested for Zone {target_zone}.")
            self.sim.ai_enabled = True
            self.sim.pheromones_active = True
            self.state = f"Clearing Zone {target_zone}"
            self.sim.panic_multiplier = 1.5 # Mild urgency
            self._evacuate_zone(target_zone)
            
        elif is_halftime:
            self.decision_log.insert(0, "🧠 KINESIS LLM: Sustenance egress detected. Deploying vendor pheromones.")
            self.trigger_intervention("Halftime Rush")
            
        elif is_optimize:
            self.decision_log.insert(0, "🧠 KINESIS LLM: Flow optimization requested. Engaging ambient routing.")
            self.sim.ai_enabled = True
            self.sim.pheromones_active = True
            self.state = "Nominal Optimization"
            self.sim.panic_multiplier = 1.0
            
        else:
            self.decision_log.insert(0, "❓ KINESIS LLM: Intent ambiguous. Awaiting clearer spatial directives.")

        # Keep UI log clean (show last 5 messages)
        self.decision_log = self.decision_log[:5]

    def _evacuate_zone(self, zone):
        """Spatial logic to find agents in a specific zone and route them away."""
        mid_x, mid_y = 50, 50
        pos = self.sim.positions
        
        # Create a boolean mask for agents currently standing inside the targeted zone
        if zone == 1: mask = (pos[:,0] < mid_x) & (pos[:,1] >= mid_y)   # NW
        elif zone == 2: mask = (pos[:,0] >= mid_x) & (pos[:,1] >= mid_y)  # NE
        elif zone == 3: mask = (pos[:,0] < mid_x) & (pos[:,1] < mid_y)   # SW
        elif zone == 4: mask = (pos[:,0] >= mid_x) & (pos[:,1] < mid_y)  # SE
        else: return
        
        # Override goals for ONLY those specific agents to run to the nearest exit
        exits = np.array([[20, 0], [50, 0], [80, 0]])
        for i in np.where(mask)[0]:
            # Stubborn agents refuse to clear the zone
            if self.sim.personas[i] == 2:
                continue
            dists = np.linalg.norm(exits - pos[i], axis=1)
            self.sim.target_goals[i] = exits[np.argmin(dists)]
            self.sim.goals[i] = exits[np.argmin(dists)] # Force immediate pivot
            self.sim.speeds[i] = np.random.uniform(2.5, 3.5) # Adrenaline boost
            
        # Visually spike the biometric radar in that zone for demo impact
        self.zone_hr[zone-1] = 158