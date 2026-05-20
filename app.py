import streamlit as st
import requests
import json

# Page config
st.set_page_config(
    page_title="AIOps Security Command Center",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom Cyberpunk/Dark-mode styling
st.markdown("""
<style>
    /* Dark dashboard styles */
    .stApp {
        background-color: #0d0f12;
        color: #e2e8f0;
        font-family: 'Outfit', 'Inter', sans-serif;
    }
    
    /* Title gradient */
    .dashboard-title {
        font-size: 2.8rem;
        font-weight: 800;
        background: linear-gradient(135deg, #00f2fe 0%, #4facfe 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
        padding-top: 10px;
    }
    
    .dashboard-subtitle {
        font-size: 1.1rem;
        color: #718096;
        margin-bottom: 2rem;
        font-weight: 400;
    }

    /* Glassmorphism containers */
    .glass-card {
        background: rgba(30, 41, 59, 0.45);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 1.5rem;
        backdrop-filter: blur(10px);
        margin-bottom: 1.5rem;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    }
    
    /* Glowing metric headers */
    .metric-title {
        font-size: 0.9rem;
        color: #a0aec0;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.5rem;
    }
    
    /* Terminal logs */
    .terminal-container {
        font-family: 'Courier New', Courier, monospace;
        padding: 1.25rem;
        border-radius: 8px;
        border-left: 5px solid;
        margin-top: 1rem;
        line-height: 1.5;
        font-size: 0.95rem;
    }
    
    .terminal-normal {
        background-color: rgba(16, 185, 129, 0.1);
        border-color: #10b981;
        color: #34d399;
        box-shadow: 0 0 15px rgba(16, 185, 129, 0.15);
    }
    
    .terminal-anomaly {
        background-color: rgba(239, 68, 68, 0.1);
        border-color: #ef4444;
        color: #f87171;
        box-shadow: 0 0 15px rgba(239, 68, 68, 0.15);
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0% { box-shadow: 0 0 10px rgba(239, 68, 68, 0.15); }
        50% { box-shadow: 0 0 25px rgba(239, 68, 68, 0.35); }
        100% { box-shadow: 0 0 10px rgba(239, 68, 68, 0.15); }
    }
    
    /* Custom button styles */
    div.stButton > button {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        color: #ffffff;
        font-weight: 600;
        border: none;
        border-radius: 8px;
        padding: 0.6rem 1.8rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(0, 242, 254, 0.25);
    }
    
    div.stButton > button:hover {
        background: linear-gradient(135deg, #00f2fe 0%, #4facfe 100%);
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0, 242, 254, 0.4);
        color: #ffffff;
    }
</style>
""", unsafe_allow_html=True)

# Preset Logs
PRESETS = {
    "Select a preset log stream...": "",
    "Normal Log: PacketResponder Process Terminating (Repetitive)": (
        "081109 203615 148 INFO dfs.DataNode$PacketResponder: PacketResponder 1 for block blk_38865049064139660 terminating"
    ),
    "Normal Log: Block Map Stored Update (Repetitive)": (
        "081109 204005 35 INFO dfs.FSNamesystem: BLOCK* NameSystem.addStoredBlock: blockMap updated: 10.251.73.220:50010 is added to blk_7128370237687728475 size 67108864"
    ),
    "Anomalous Log: Temporary Directory Allocation (Rare Structure)": (
        "081109 204656 34 INFO dfs.FSNamesystem: BLOCK* NameSystem.allocateBlock: /user/root/rand/_temporary/_task_200811092030_0001_m_000590_0/part-00590. blk_-1727475099218615100"
    ),
    "Anomalous Log: Another Task Directory Allocation (Rare Structure)": (
        "081109 204656 34 INFO dfs.FSNamesystem: BLOCK* NameSystem.allocateBlock: /user/root/rand/_temporary/_task_200811092030_0001_m_000742_0/part-00742. blk_-7878121102358435702"
    )
}

# Header Section
st.markdown("<div class='dashboard-title'>🛡️ AIOps Security Command Center</div>", unsafe_allow_html=True)
st.markdown("<div class='dashboard-subtitle'>Unsupervised Log Anomaly Detection POC — Isolation Forest Classifier</div>", unsafe_allow_html=True)

# Layout: 2 Columns (Control Panel on Left, Stream Monitor on Right)
col1, col2 = st.columns([2, 3], gap="large")

with col1:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.subheader("⚡ Log Injector Control Panel")
    st.write("Simulate raw logs entering the stream or compose your own custom entries.")
    
    preset_choice = st.selectbox(
        "Choose a Preset Log Message:",
        options=list(PRESETS.keys())
    )
    
    # Get current log from selection or typed input
    default_text = PRESETS[preset_choice] if preset_choice != "Select a preset log stream..." else ""
    
    log_text = st.text_area(
        "Raw Log Message (Type or edit below):",
        value=default_text,
        height=150,
        placeholder="Paste a raw log message string here..."
    )
    
    inject_btn = st.button("Inject Log to Stream 🚀")
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.subheader("ℹ️ System Configuration")
    st.markdown("""
    - **Backend API**: `http://127.0.0.1:8000/score-log`
    - **Model**: Isolation Forest (Contamination: `5.0%`)
    - **Preprocessing**: TF-IDF Vectorization with variable masking
    - **Masked Patterns**: Block IDs, IP addresses, and integers
    """)
    st.markdown("</div>", unsafe_allow_html=True)

with col2:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.subheader("👁️ Live Stream Monitor Telemetry")
    
    if inject_btn:
        if not log_text.strip():
            st.warning("⚠️ Log message cannot be empty. Please select a preset or type a message.")
        else:
            with st.spinner("Analyzing log pattern..."):
                try:
                    # Request to FastAPI backend
                    payload = {"message": log_text}
                    response = requests.post("http://127.0.0.1:8000/score-log", json=payload, timeout=5)
                    
                    if response.status_code == 200:
                        data = response.json()
                        is_anomaly = data["is_anomaly"]
                        score = data["anomaly_score"]
                        cleaned_msg = data["cleaned_message"]
                        
                        # Display Metrics Cards
                        metric_col1, metric_col2 = st.columns(2)
                        with metric_col1:
                            if is_anomaly:
                                st.markdown("""
                                <div style='text-align: center; background: rgba(239, 68, 68, 0.15); border: 1px solid #ef4444; padding: 10px; border-radius: 8px;'>
                                    <div style='color: #ef4444; font-size: 0.95rem; font-weight: bold;'>CLASSIFICATION</div>
                                    <div style='color: #f87171; font-size: 1.8rem; font-weight: 800;'>ANOMALY</div>
                                </div>
                                """, unsafe_allow_html=True)
                            else:
                                st.markdown("""
                                <div style='text-align: center; background: rgba(16, 185, 129, 0.15); border: 1px solid #10b981; padding: 10px; border-radius: 8px;'>
                                    <div style='color: #10b981; font-size: 0.95rem; font-weight: bold;'>CLASSIFICATION</div>
                                    <div style='color: #34d399; font-size: 1.8rem; font-weight: 800;'>NORMAL</div>
                                </div>
                                """, unsafe_allow_html=True)
                                
                        with metric_col2:
                            # Isolation Forest score card
                            st.markdown(f"""
                            <div style='text-align: center; background: rgba(30, 41, 59, 0.6); border: 1px solid rgba(255, 255, 255, 0.1); padding: 10px; border-radius: 8px;'>
                                <div style='color: #a0aec0; font-size: 0.95rem; font-weight: bold;'>ANOMALY SCORE</div>
                                <div style='color: {"#f87171" if is_anomaly else "#34d399"}; font-size: 1.8rem; font-weight: 800;'>{score:.5f}</div>
                            </div>
                            """, unsafe_allow_html=True)
                            
                        # Terminal styled console output
                        st.markdown("<div class='metric-title' style='margin-top: 1.5rem;'>Console Telemetry Output</div>", unsafe_allow_html=True)
                        
                        if is_anomaly:
                            st.markdown(f"""
                            <div class='terminal-container terminal-anomaly'>
                                <strong>[ALERT] SYSTEM ANOMALY DETECTED</strong><br>
                                <strong>Raw Log:</strong> {log_text}<br><br>
                                <strong>Cleaned Template:</strong> {cleaned_msg}<br>
                                <strong>Reasoning:</strong> Isolation Forest flagged this log as a structural outlier due to rare feature combinations (e.g. temporary directory paths).
                            </div>
                            """, unsafe_allow_html=True)
                        else:
                            st.markdown(f"""
                            <div class='terminal-container terminal-normal'>
                                <strong>[OK] SYSTEM NORMAL STREAM</strong><br>
                                <strong>Raw Log:</strong> {log_text}<br><br>
                                <strong>Cleaned Template:</strong> {cleaned_msg}<br>
                                <strong>Reasoning:</strong> Cleaned log matches highly frequent system behavior patterns.
                            </div>
                            """, unsafe_allow_html=True)
                            
                    else:
                        st.error(f"❌ Backend returned error code: {response.status_code}. Response: {response.text}")
                except requests.exceptions.ConnectionError:
                    st.error("❌ Connection failed! Please ensure the FastAPI server is running on http://127.0.0.1:8000")
                except Exception as e:
                    st.error(f"❌ An error occurred: {str(e)}")
    else:
        st.info("💡 Select a log message on the left control panel and click 'Inject Log to Stream' to begin real-time analysis.")
        
    st.markdown("</div>", unsafe_allow_html=True)
