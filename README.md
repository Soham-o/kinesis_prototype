# Kinesis: Biometric Crowd Orchestration System

## Overview
Kinesis is a Streamlit prototype that simulates crowd behavior in a stadium and tests how interventions change crowding. It runs on simulated data (800 agents); it is not connected to live sensors.

## Features
- Real-time crowd simulation (agent-based)
- Rule-based risk scoring (density + velocity + panic)
- Simulated heart-rate signal per zone
- Text command console (keyword matching; no language model yet, Gemini is a planned upgrade)
- Interventions ON/OFF comparison (baseline vs optimized)
- Live visualization (heatmap, flow, predictions)

## Tech Stack
- Python
- Streamlit
- NumPy
- Matplotlib

## How to Run

```bash
pip install -r requirements.txt
streamlit run main.py
```

