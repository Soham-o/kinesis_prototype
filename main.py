"""
KINESIS: BIOMETRIC CROWD ORCHESTRATION SYSTEM
---------------------------------------------
Future Google Cloud Integration Roadmap:
- Google Vertex AI (Gemini): The NLP logic is designed to be replaced by 
  Gemini for real-time, zero-shot natural language inference.
- Google Cloud Pub/Sub: Engineered to ingest live camera/LiDAR telemetry.
"""
import streamlit as st
import numpy as np 
import time
import matplotlib.pyplot as plt
from simulation.agents import CrowdSim
from ai.engine import KinesisAI
from visualization.dashboard import render_stadium_view

st.set_page_config(page_title="Kinesis OS", page_icon="👁️", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    /* REMOVED 'header' from the line below so the sidebar expander stays visible! */
    #MainMenu, footer {visibility: hidden;}
    
    div[data-testid="metric-container"] {
        background-color: #161A22; border: 1px solid #2B303B;
        padding: 5% 10%; border-radius: 8px; box-shadow: 0px 4px 15px rgba(0,0,0,0.2);
    }
    div[data-testid="stMetricValue"] > div { color: #00FFFF; font-family: 'Courier New', monospace; }
</style>
""", unsafe_allow_html=True)

if 'sim' not in st.session_state:
    st.session_state.sim = CrowdSim(num_agents=800)
    st.session_state.ai = KinesisAI(st.session_state.sim)
    st.session_state.running = False

with st.sidebar:
    st.markdown("## **KINESIS CORE**")
    st.markdown("*Real-Time Biometric Crowd Intelligence*")
    st.markdown("---")
    
    colA, colB = st.columns(2)
    with colA:
        if st.button("▶️ Start Engine", use_container_width=True): st.session_state.running = True
    with colB:
        if st.button("⏸️ Pause", use_container_width=True): st.session_state.running = False
        
    # ... existing code ...
    st.subheader("System Override")
    ai_toggle = st.toggle("🧠 KINESIS AI ORCHESTRATION", value=True, 
                          help="Disable to view baseline chaotic crowd behavior.")
    st.session_state.sim.ai_enabled = ai_toggle
    
    # --- INSERT NEW FEATURE HERE ---
    st.markdown("---")
    st.subheader("💬 Command Console")
    st.markdown("<p style='font-size: 0.8em; color: #888;'>Talk to the stadium infrastructure:</p>", unsafe_allow_html=True)
    # --- ADD THIS CAPTION ---
    st.caption("Matches keywords such as \"evacuate zone 2\" (no language model)")
    
    user_command = st.text_input(
    "Command Input:",
    label_visibility="collapsed",
    placeholder="e.g., 'Fire in Zone 2. Evacuate.'",
    key="genai_command_input")
    
    if st.button("Execute Directive", type="primary", use_container_width=True):
        if user_command:
            st.session_state.ai.process_nlp_command(user_command)
            st.session_state.running = True # Auto-start engine if paused
    # --- END NEW FEATURE ---
    
    st.markdown("---")
    st.subheader("Data Layers")
    show_heat = st.toggle("🌡️ Density Heatmap", value=True)
    show_flow = st.toggle("➿ Vector Flow Field", value=False)
    show_pred = st.toggle("🎯 Intent Predictions", value=True)
    
    st.markdown("---")
    st.subheader("Scenario Triggers")
    
    if st.button("🍔 Predict: Halftime Rush", use_container_width=True):
        st.session_state.ai.trigger_intervention("Halftime Rush")
        st.session_state.running = True
    if st.button("🚨 Simulate: Emergency Surge", type="primary", use_container_width=True):
        st.session_state.ai.trigger_intervention("Emergency Surge!")
        st.session_state.running = True
        
    st.markdown("---")
    if st.button("🔄 System Reset", use_container_width=True):
        st.session_state.sim = CrowdSim(num_agents=800)
        st.session_state.ai = KinesisAI(st.session_state.sim)
        st.session_state.running = False
        st.rerun()

st.title("Ambient Biometric Radar & Flow Control")

m1, m2, m3, m4, m5 = st.columns(5)
metric_state = m1.empty()
metric_eff = m2.empty()
metric_crush = m3.empty()
metric_lives = m4.empty()
metric_risk = m5.empty()

st.markdown("---")

map_col, info_col = st.columns([3, 1])

with info_col:
    if not st.session_state.sim.ai_enabled:
        st.warning("⚠️ **AI Disabled:** System running in uncontrolled mode.")
        
    st.markdown("### **🧠 Live AI Decisions**")
    log_placeholder = st.empty()
    st.markdown("---")
    
    # --- MODIFY: Telemetry Legend in main.py ---
    st.markdown("### **Telemetry Legend**")
    st.markdown("🟩 Secure Egress (Exits)")
    st.markdown("♨️ AI Pheromones / 🎯 Predictions")
    st.markdown("---")
    st.markdown("🔵 **Standard Entity** (Compliant)")
    st.markdown("🟡 **Family Unit** (Slow/Clustered)")
    st.markdown("🟣 **Stubborn/VIP** (Non-Compliant)")

with map_col:
    plot_placeholder = st.empty()

if st.session_state.running:
    for _ in range(150): 
        if not st.session_state.running: break
            
        st.session_state.sim.update()
        heatmap, flow_u, flow_v = st.session_state.ai.analyze_risk()
        
        metric_state.metric("System Phase", st.session_state.ai.state)
        eff_color = "normal" if st.session_state.ai.flow_efficiency > 60 else "inverse"
        metric_eff.metric("Flow Efficiency", f"{st.session_state.ai.flow_efficiency:.1f}%", delta_color=eff_color)
        
        if st.session_state.sim.baseline_crush_incidents > 0:
            reduction = 100 - ((st.session_state.sim.ai_crush_incidents / st.session_state.sim.baseline_crush_incidents) * 100)
            metric_crush.metric("Crush Risk Reduction", f"↓ {reduction:.1f}%", delta=f"Vs Baseline", delta_color="normal")
            
            incidents_prevented = max(0, st.session_state.sim.baseline_crush_incidents - st.session_state.sim.ai_crush_incidents)
            lives_protected = int(incidents_prevented * 1.5)
            metric_lives.metric("Lives Protected (Sim)", f"{lives_protected}", delta="Crucial Impact")
        else:
            metric_crush.metric("Crush Incidents Tracked", str(st.session_state.sim.ai_crush_incidents))
            metric_lives.metric("Lives Protected (Sim)", "0")
            
        metric_risk.metric("Compound Risk Score", f"{st.session_state.ai.risk_score:.1f} / 100")
        
        log_html = "<div style='font-family: monospace; font-size: 0.9em;'>"
        for msg in st.session_state.ai.decision_log:
            log_html += f"<p style='margin-bottom: 5px; color: #00FFFF;'>&gt; {msg}</p>"
        log_html += "</div>"
        log_placeholder.markdown(log_html, unsafe_allow_html=True)
        
        fig = render_stadium_view(st.session_state.sim, st.session_state.ai, heatmap, flow_u, flow_v, show_heat, show_flow, show_pred)
        plot_placeholder.pyplot(fig)
        
        plt.close(fig) 
        
        sleep_time = 0.015 if st.session_state.ai.state == "Emergency Surge!" else 0.03
        time.sleep(sleep_time)