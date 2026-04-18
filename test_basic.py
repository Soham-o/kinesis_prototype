# test_basic.py
import numpy as np
from simulation.agents import CrowdSim
from ai.engine import KinesisAI

def test_simulation_update():
    """Test that the simulation initializes and calculates physics correctly."""
    sim = CrowdSim(num_agents=100)
    assert sim.num_agents == 100
    assert sim.positions.shape == (100, 2)
    
    initial_positions = np.copy(sim.positions)
    sim.update()
    # Check that positions updated without errors
    assert not np.array_equal(initial_positions, sim.positions)

def test_ai_analyze_risk():
    """Test that the AI engine processes telemetry and outputs valid matrices."""
    sim = CrowdSim(num_agents=50)
    ai = KinesisAI(sim)
    heatmap, flow_u, flow_v = ai.analyze_risk()
    
    # Check output integrity
    assert heatmap is not None
    assert flow_u.shape == (10, 10)
    assert flow_v.shape == (10, 10)