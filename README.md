# Kinesis

A crowd simulation for stadiums. It models 800 people moving through a venue and lets you test how routing changes crowding.

[![Tests](https://github.com/Soham-o/kinesis_prototype/actions/workflows/tests.yml/badge.svg)](https://github.com/Soham-o/kinesis_prototype/actions/workflows/tests.yml)

![Kinesis dashboard during a simulated halftime rush](docs/dashboard.png)

> **Prototype on simulated data.** Nothing here is connected to real sensors, and the on-screen "heart rate" and "lives protected" figures are illustrative.

## What it does

- **Simulates a crowd** of individual agents that head for goals and push away from each other. About 80% are standard, 10% are slower families, and 10% ignore routing.
- **Scores risk** with a rule based on peak density, variation in speed, and panic.
- **Runs scenarios:** a halftime rush to the concessions, or an emergency evacuation to three exits.
- **Compares outcomes** with routing switched on or off.
- **Takes typed commands** such as `evacuate zone 2`, using keyword matching rather than a language model.

## Run it

```bash
git clone https://github.com/Soham-o/kinesis_prototype.git
cd kinesis_prototype
pip install -r requirements.txt
streamlit run main.py
```

Press **Start Engine**, then choose a scenario in the sidebar.

## Structure

| Path | Role |
| :--- | :--- |
| `simulation/agents.py` | Agent movement, repulsion and crowding counts |
| `ai/engine.py` | Risk score, scenarios and command parsing |
| `visualization/dashboard.py` | Venue map, heatmap and flow field |
| `main.py` | Streamlit interface |
| `test_basic.py` | Tests for the simulation and risk engine |

Run the tests with `python -m pytest`.

## Limitations

- The risk score is a hand-tuned formula and hasn't been validated against real crowd data.
- Every agent is compared with every other, so cost grows with the square of the crowd size.
- Possible next steps: a language model for commands, and live camera or sensor input.
