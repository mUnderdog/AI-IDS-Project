# app.py — AI IDS Dashboard (with Flow Drill-Down)
# Requirements:
# pip install streamlit pandas

import os
import logging
import pandas as pd
import streamlit as st
import requests
import json
import time
from datetime import datetime, timedelta

st.set_page_config(
    page_title="AI IDS Dashboard",
    layout="wide"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=VT323&display=swap');

    /* =====================
       RESET & BASICS
    ===================== */
    .stApp {
        background-color: #000000;
        background-image:
            linear-gradient(rgba(18, 16, 16, 0) 50%, rgba(0, 0, 0, 0.25) 50%),
            linear-gradient(90deg, rgba(255, 0, 0, 0.06), rgba(0, 255, 0, 0.02), rgba(0, 0, 255, 0.06));
        background-size: 100% 2px, 3px 100%;
        color: #00ff00;
        font-family: 'VT323', monospace;
        font-size: 1.2rem;
    }

    /* Scanline effect */
    .stApp::before {
        content: " ";
        display: block;
        position: absolute;
        top: 0;
        left: 0;
        bottom: 0;
        right: 0;
        background: linear-gradient(rgba(18, 16, 16, 0) 50%, rgba(0, 0, 0, 0.25) 50%), linear-gradient(90deg, rgba(255, 0, 0, 0.06), rgba(0, 255, 0, 0.02), rgba(0, 0, 255, 0.06));
        z-index: 2;
        background-size: 100% 2px, 3px 100%;
        pointer-events: none;
    }

    h1, h2, h3, h4, h5, h6 {
        font-family: 'VT323', monospace;
        text-transform: uppercase;
        color: #00ff00;
        text-shadow: 0 0 5px #00ff00;
    }

    h1::after {
        content: '_';
        animation: blink 1s step-end infinite;
    }

    @keyframes blink {
        0%, 100% { opacity: 1; }
        50% { opacity: 0; }
    }

    /* =====================
       CUSTOM COMPONENTS
    ===================== */
    .soc-panel {
        background: #000;
        border: 2px solid #00ff00;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 0 10px #00ff00;
        position: relative;
    }

    .soc-panel::after {
        content: "TERMINAL_PRO_V3.0";
        position: absolute;
        bottom: -10px;
        right: 10px;
        background: #000;
        padding: 0 5px;
        color: #00ff00;
        font-size: 0.8rem;
    }

    .status-badge {
        display: inline-flex;
        align-items: center;
        padding: 2px 8px;
        border: 1px solid #00ff00;
        font-family: 'VT323', monospace;
        font-size: 1.2rem;
        background: #001100;
    }

    .status-active {
        color: #00ff00;
        box-shadow: 0 0 5px #00ff00;
    }

    /* =====================
       STREAMLIT OVERRIDES
    ===================== */
    div[data-testid="stMetric"] {
        background: #000;
        border: 1px solid #00ff00;
        padding: 10px;
        border-radius: 0;
        box-shadow: 4px 4px 0px #003300;
    }

    div[data-testid="stMetricLabel"] {
        color: #008800 !important;
        font-family: 'VT323', monospace !important;
        font-size: 1rem !important;
    }

    div[data-testid="stMetricValue"] {
        color: #00ff00 !important;
        font-family: 'VT323', monospace !important;
        text-shadow: 0 0 5px #00ff00;
        font-size: 2.5rem !important;
    }

    /* Tabs */
    button[data-baseweb="tab"] {
        background: #000 !important;
        color: #008800 !important;
        border: 1px solid #008800 !important;
        border-bottom: none !important;
        font-family: 'VT323', monospace !important;
        font-size: 1.2rem !important;
        border-radius: 0 !important;
        margin-right: 5px;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        background: #00ff00 !important;
        color: #000 !important;
        font-weight: bold;
    }

    /* Buttons */
    .stButton > button {
        background: #000;
        color: #00ff00;
        font-family: 'VT323', monospace;
        border: 1px solid #00ff00;
        border-radius: 0;
        text-transform: uppercase;
        font-size: 1.2rem;
        transition: all 0.1s;
        box-shadow: 2px 2px 0px #003300;
    }

    .stButton > button:hover {
        background: #00ff00;
        color: #000;
        box-shadow: 0 0 10px #00ff00;
    }

    /* DataFrame */
    div[data-testid="stDataFrame"] {
        border: 1px solid #00ff00;
        font-family: 'VT323', monospace;
    }
    
    div[data-testid="stDataFrame"] div[class*="css-"] {
        font-family: 'VT323', monospace;
        color: #00ff00;
        background: #000;
    }
    
    div[data-testid="stDataFrame"] div[role="columnheader"] {
        background: #001100;
        color: #00ff00;
        border-bottom: 1px solid #00ff00;
    }

</style>

<div class="soc-panel" style="display: flex; justify-content: space-between; align-items: center;">
    <div>
        <div style="color: #008800; font-size: 1rem; margin-bottom: 0px;">ROOT_ACCESS_GRANTED</div>
        <div style="font-family: 'VT323'; font-size: 2.5rem; color: #00ff00; text-shadow: 0 0 10px #00ff00;">IDS_TERMINAL::MASTER</div>
    </div>
    <div style="text-align: right;">
        <div class="status-badge status-active">
            <span style="margin-right: 8px;">[ON]</span> LINK_ESTABLISHED
        </div>
        <div style="font-size: 1rem; color: #008800; margin-top: 5px;">PID: 84729</div>
    </div>
</div>
""", unsafe_allow_html=True)




# -------------------------------------------------
# Silence noisy Streamlit warnings
# -------------------------------------------------
class HideScriptRunContextFilter(logging.Filter):
    def filter(self, record):
        return "missing ScriptRunContext" not in record.getMessage()

logging.getLogger().addFilter(HideScriptRunContextFilter())

# -------------------------------------------------
# CONFIG
# -------------------------------------------------
LIVE_LOG_FILE = "flows_for_model.csv"
ALL_LOGS_FILE = "all_logs.csv"
NEW_LOGS_FILE = "new_logs.csv"

PROTO_REVERSE_MAP = {
    6: "TCP",
    17: "UDP",
    1: "ICMP",
    0: "UNKNOWN"
}


# -------------------------------------------------
# OLLAMA CONFIG (OPTIONAL)
# -------------------------------------------------
OLLAMA_ENABLED = True   # 🔁 flip to False anytime
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3.2:3b"   # fast + stable

# -------------------------------------------------
# MODEL METRICS LOADER
# -------------------------------------------------
def load_model_metrics(json_path="model_metrics01.json"):
    if not os.path.exists(json_path):
        return None

    try:
        with open(json_path, "r") as f:
            return json.load(f)
    except Exception as e:
        return None


def ask_ollama(flow: pd.Series) -> str:
    """
    Ask Ollama to explain a single flow.
    Safe: will never crash dashboard.
    """
    if not OLLAMA_ENABLED:
        return "🧠 Ollama is disabled."

    try:
        prompt = f"""
You are a SOC analyst assistant.

Analyze this network flow and explain:
1. What the traffic likely represents
2. Why it might be malicious or benign
3. What action a junior analyst should take

Flow data:
{flow.to_dict()}
"""

        r = requests.post(
            OLLAMA_URL,
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {"num_predict": 300},
            },
            timeout=60,
        )

        r.raise_for_status()
        return r.json().get("response", "No response from Ollama.")

    except Exception as e:
        return f"❌ Ollama unavailable: {e}"



# -------------------------------------------------
# PAGE SETUP
# -------------------------------------------------

tab_live, tab_model = st.tabs(["Live IDS Dashboard", "Dataset & Model"])

# -------------------------------------------------
# SEVERITY MAPPING
# -------------------------------------------------
CLASS_TO_SEVERITY = {
    "Benign": "Low",
    "SSH-Bruteforce": "Medium",
    "FTP-BruteForce": "Medium",
    "DoS": "High",
}

# -------------------------------------------------
# SEVERITY COMPUTATION
# -------------------------------------------------
def compute_severity_counts(df):
    counts = {"Low": 0, "Medium": 0, "High": 0, "Critical": 0}

    if df is None or df.empty or "Prediction" not in df.columns:
        return counts

    for label in df["Prediction"].astype(str):
        sev = CLASS_TO_SEVERITY.get(label.strip(), "Low")
        counts[sev] += 1

    return counts

# -------------------------------------------------
# LOG LIFECYCLE HANDLER
# -------------------------------------------------
STATE_FILE = "log_state.txt"

def load_and_split_logs(live_path, all_path, new_path):
    if not os.path.exists(live_path):
        return None, None, "live_missing"

    live_df = pd.read_csv(live_path, engine="python", on_bad_lines="skip")

    if live_df.empty:
        return None, None, "live_empty"

    total_rows = len(live_df)

    # Load last seen row index from disk
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r") as f:
                last_seen_row = int(f.read().strip())
        except Exception:
            last_seen_row = 0
    else:
        last_seen_row = 0

    # Check if there are actually new rows
    if total_rows > last_seen_row:
        # New logs = rows added since last run
        new_df = live_df.iloc[last_seen_row:].copy()
        
        # Update state file ONLY if we have new logs
        with open(STATE_FILE, "w") as f:
            f.write(str(total_rows))
    else:
        # No new logs - return empty dataframe
        new_df = pd.DataFrame(columns=live_df.columns)

    # Update historical logs
    if os.path.exists(all_path):
        all_df = pd.read_csv(all_path)
        if not new_df.empty:
            updated_all = pd.concat([all_df, new_df], ignore_index=True)
        else:
            updated_all = all_df
    else:
        updated_all = live_df.copy()

    # Save updated logs
    updated_all.to_csv(all_path, index=False)
    new_df.to_csv(new_path, index=False)

    return updated_all, new_df, "ok"

# -------------------------------------------------
# TAB 1 — LIVE IDS DASHBOARD
# -------------------------------------------------
with tab_live:

    if st.button("🔄 Refresh Now"):
        st.rerun()

    all_logs, new_logs, status = load_and_split_logs(
        LIVE_LOG_FILE, ALL_LOGS_FILE, NEW_LOGS_FILE
    )

    # -----------------------------
    # SEVERITY OVERVIEW
    # -----------------------------

    severity_counts = compute_severity_counts(new_logs)

    st.subheader("🚦 Live Severity Overview")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric("🟢 Low", severity_counts["Low"], help="Benign traffic")

    with c2:
        st.metric("⚠️ Medium", severity_counts["Medium"], help="Suspicious activity")

    with c3:
        st.metric("🔥 High", severity_counts["High"], help="Confirmed attacks")

    with c4:
        st.metric("🚨 Critical", severity_counts["Critical"], help="Immediate attention required")

    def severity_bar(label, count, color):
        st.markdown(
            f"""
            <div style="
                border: 1px solid {color};
                padding: 5px 10px;
                margin-bottom: 5px;
                display: flex;
                justify-content: space-between;
                align-items: center;
                font-family: 'VT323', monospace;
                background: #000;
            ">
                <span style="color: {color}; font-size: 1.2rem;">> {label}</span>
                <span style="color: {color}; font-size: 1.2rem;">[{count}]</span>
            </div>
            """,
            unsafe_allow_html=True
        )


    st.divider()

    # -----------------------------
    # NEW LOGS
    # -----------------------------
    st.subheader("🆕 New Logs")

    if new_logs is None or new_logs.empty:
        st.info("No new logs detected since last refresh.")
    else:
        st.metric(
            "🆕 New logs in this session",
            len(new_logs)
        )



    # -----------------------------
    # HISTORICAL LOGS
    # -----------------------------
    st.subheader("Historical Logs")

    if all_logs is None or all_logs.empty:
        st.info("No historical logs available.")
    else:
        st.metric(
            "📦 Total logs stored",
            len(all_logs)
        )


    st.divider()

    # -------------------------------------------------
    # FLOW DRILL-DOWN (SOC STYLE UI)
    # -------------------------------------------------
    st.divider()
    st.subheader("🔍 Flow Inspection (Recent)")

    if all_logs is None or all_logs.empty:
        st.info("No logs available for inspection yet.")
    else:
        df = all_logs.copy()

        # Safety: ensure Timestamp exists
        if "Timestamp" in df.columns:
            df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce")
            df = df.dropna(subset=["Timestamp"])
            df = df.sort_values("Timestamp", ascending=False)
        else:
            st.warning("Timestamp column missing — showing most recent rows instead.")

        # Take last 10 (fallback to 5)
        recent = df.head(10)
        if len(recent) > 5:
            recent = recent.head(10)
        else:
            recent = recent.head(5)

        if recent.empty:
            st.info("No recent flows available.")
        else:
            # -----------------------------
            # FLOW SELECTOR
            # -----------------------------
            # Reset selection safely if index no longer exists
            if (
                "selected_flow_idx" not in st.session_state
                or st.session_state.selected_flow_idx not in recent.index
            ):
                st.session_state.selected_flow_idx = recent.index[0]

            # Enhanced flow selector with severity indicators
            def format_flow(i):
                pred = recent.loc[i].get('Prediction', 'Unknown')
                sev_label = CLASS_TO_SEVERITY.get(str(pred).strip(), "Low")
                sev_indicator = {"Low": "[OK]", "Medium": "[!]", "High": "[!!]", "Critical": "[!!!]"}[sev_label]
                timestamp = str(recent.loc[i].get('Timestamp', 'N/A'))[:19]  # Shorten timestamp
                proto = recent.loc[i].get('Protocol', '')
                port = recent.loc[i].get('Dst Port', 0)
                port_display = "N/A" if port == 0 else str(port)
                return f"{sev_indicator} {timestamp} | PROTO:{proto} | PORT:{port_display} | {pred}"
            
            idx = st.selectbox(
                ">> SELECT_FLOW_ID",
                recent.index,
                index=list(recent.index).index(st.session_state.selected_flow_idx),
                format_func=format_flow,
                key="flow_selector"
            )

            st.session_state.selected_flow_idx = idx
            flow = recent.loc[idx]

            # -----------------------------
            # FLOW DETAILS TERMINAL BOX
            # -----------------------------
            sev = CLASS_TO_SEVERITY.get(
                str(flow.get("Prediction", "Benign")).strip(), "Low"
            )

            sev_colors = {
                "Low": "#00ff00",
                "Medium": "#ffff00",
                "High": "#ff5555",
                "Critical": "#ff0000",
            }
            sev_color = sev_colors.get(sev, "#00ff00")

            # Terminal-style flow details
            timestamp = str(flow.get("Timestamp", "N/A"))[:19]
            proto_val = int(flow.get("Protocol", 0))
            protocol = PROTO_REVERSE_MAP.get(proto_val, "UNKNOWN")
            port = flow.get("Dst Port", 0)
            port_display = "N/A" if port == 0 else str(port)
            prediction = str(flow.get("Prediction", "Unknown"))
            
            st.markdown(f"""
            <div style="border: 2px solid {sev_color}; padding: 15px; margin: 15px 0; background: #000; font-family: 'VT323', monospace;">
                <div style="color: {sev_color}; font-size: 1.3rem; margin-bottom: 10px;">
                    >> FLOW_ANALYSIS :: SEVERITY=[{sev.upper()}]
                </div>
                <div style="color: #00ff00; font-size: 1.1rem; line-height: 1.8;">
                    TIMESTAMP____: {timestamp}<br>
                    PROTOCOL_____: {protocol}<br>
                    DST_PORT_____: {port_display}<br>
                    CLASSIFICATION: {prediction}<br>
                    THREAT_LEVEL_: {sev.upper()}
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("""<div style="color: #00ff00; font-size: 1.3rem; font-family: 'VT323', monospace; margin-top: 20px; margin-bottom: 10px;">
            >> THREAT_DISTRIBUTION_ANALYSIS
            </div>""", unsafe_allow_html=True)

            total = sum(severity_counts.values()) or 1

            # Terminal-style threat distribution with ASCII bars
            for sev, color in [
                ("Low", "#00ff00"),
                ("Medium", "#ffff00"),
                ("High", "#ff5555"),
                ("Critical", "#ff0000"),
            ]:
                count = severity_counts[sev]
                pct = int((count / total) * 100)
                bar_length = int((pct / 100) * 40)  # ASCII bar length (max 40 chars)
                bar = "█" * bar_length + "░" * (40 - bar_length)
                
                st.markdown(f"""
                <div style="
                    margin-bottom: 10px;
                    background: #000;
                    border: 1px solid {color};
                    padding: 8px 12px;
                    font-family: 'VT323', monospace;
                ">
                    <div style="color: {color}; font-size: 1.1rem; margin-bottom: 4px;">
                        {sev.upper():10s} [{count:3d}] ({pct:3d}%)
                    </div>
                    <div style="color: {color}; font-size: 1rem; letter-spacing: 2px;">
                        {bar}
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            



            # -----------------------------
            # EXPANDABLE SECTIONS
            # -----------------------------
            with st.expander("📊 Traffic Overview"):
                st.markdown("""
                <div style="font-family: 'VT323', monospace; color: #00ff00; font-size: 1.1rem; line-height: 1.8;">
                """, unsafe_allow_html=True)
                
                flow_duration = flow.get("Flow Duration", "N/A")
                total_pkts = flow.get("Tot Fwd Pkts", 0) + flow.get("Tot Bwd Pkts", 0)
                total_bytes = flow.get("TotLen Fwd Pkts", 0) + flow.get("TotLen Bwd Pkts", 0)
                pkts_per_sec = flow.get("Flow Pkts/s", "N/A")
                
                st.write(f"Flow Duration (ms): {flow_duration}")
                st.write(f"Total Packets_____: {total_pkts}")
                st.write(f"Total Bytes_______: {total_bytes}")
                st.write(f"Packets/sec_______: {pkts_per_sec}")
                
                st.markdown("</div>", unsafe_allow_html=True)

            with st.expander("🔁 Directional Statistics"):
                st.markdown("""
                <div style="font-family: 'VT323', monospace; color: #00ff00; font-size: 1.1rem; line-height: 1.8;">
                """, unsafe_allow_html=True)
                
                fwd_pkts = flow.get("Tot Fwd Pkts", "N/A")
                bwd_pkts = flow.get("Tot Bwd Pkts", "N/A")
                down_up_ratio = flow.get("Down/Up Ratio", "N/A")
                
                st.write(f"Forward Packets___: {fwd_pkts}")
                st.write(f"Backward Packets__: {bwd_pkts}")
                st.write(f"Down/Up Ratio_____: {down_up_ratio}")
                
                st.markdown("</div>", unsafe_allow_html=True)

            with st.expander("📄 Raw Flow Record"):
                st.markdown("""
                <div style="font-family: 'VT323', monospace; color: #00ff00; font-size: 1rem; line-height: 1.6;">
                """, unsafe_allow_html=True)
                
                # Display all flow fields with aligned labels
                flow_dict = flow.to_dict()
                max_key_length = max(len(str(k)) for k in flow_dict.keys())
                
                for key, value in flow_dict.items():
                    # Create aligned label with underscores
                    padding = '_' * (max_key_length - len(str(key)) + 1)
                    st.write(f"{key}{padding}: {value}")
                
                st.markdown("</div>", unsafe_allow_html=True)

    # -------------------------------------------------
    # 🧠 OLLAMA FLOW ANALYSIS (OPTIONAL)
    # -------------------------------------------------
    st.divider()
    st.subheader("🧠 AI Analyst (Ollama)")

    if st.button("Ask AI about this flow"):
        with st.spinner("Ollama is thinking..."):
            explanation = ask_ollama(flow)

        st.markdown("### 🤖 AI Explanation")
        st.markdown(explanation)



# -------------------------------------------------
# TAB 2 — DATASET & MODEL
# -------------------------------------------------
# -------------------------------------------------
# TAB 2 — DATASET & MODEL
# -------------------------------------------------
with tab_model:

    st.header("📦 Dataset & 🧠 Model Overview")

    # =========================
    # DATASET DESCRIPTION
    # =========================
    st.subheader("📊 Dataset: CICIDS2018")

    st.markdown("""
    **CICIDS2018** is a realistic intrusion detection dataset created to simulate
    real-world network traffic inside an enterprise environment.

    **Key characteristics:**
    - Flow-based network traffic (not raw packets)
    - Extracted using CICFlowMeter
    - Contains both **benign** and **attack** traffic
    - Designed for training and evaluating IDS models

    **Attack categories used in this project:**
    - 🟢 Benign traffic  
    - 🔥 DoS (Denial of Service)  
    - 🔐 FTP-BruteForce  
    - 🔑 SSH-Bruteforce  

    Each row in the dataset represents a **network flow** with statistical features
    such as packet counts, byte rates, inter-arrival times, and TCP flags.
    """)

    st.divider()

    # =========================
    # MODEL DESCRIPTION
    # =========================
    st.subheader("🧠 Model: Random Forest Classifier")

    st.markdown("""
    This project uses a **Random Forest classifier** for intrusion detection.

    **Why Random Forest?**
    - Handles non-linear relationships well
    - Robust to noisy features
    - Performs strongly on tabular flow-based data
    - Fast inference (important for real-time IDS)

    **How the model is used in this system:**
    1. Live packets are captured using **PyShark**
    2. Packets are grouped into **network flows**
    3. Statistical features are computed per flow
    4. The trained model predicts the traffic class
    5. Predictions are logged and visualized in real time

    ⚠️ **Note:**  
    The model achieves extremely high accuracy on this dataset, which may indicate
    dataset simplicity or potential bias. Results are reported transparently.
    """)

    st.divider()

    # =========================
    # MODEL METRICS
    # =========================
    st.subheader("📈 Model Performance Metrics")

    metrics = load_model_metrics()

    if metrics is None:
        st.warning("Model metrics file not found or failed to load.")
    else:
        # ---- Model Info ----
        st.markdown(f"""
        <div style="border: 1px solid #008800; padding: 10px; margin-bottom: 15px; background: #000;">
            <span style="color: #00ff00; font-family: 'VT323', monospace; font-size: 1.2rem;">
            >> MODEL: {metrics.get('model_name', 'Unknown')}<br>
            >> TASK: {metrics.get('task_type', 'Unknown')}<br>
            >> EVAL_TIME: {metrics.get('evaluation_time', 'Unknown')}
            </span>
        </div>
        """, unsafe_allow_html=True)

        # ---- Metric Cards ----
        metrics_data = metrics.get('metrics', {})
        c1, c2, c3 = st.columns(3)

        c1.metric("🎯 Accuracy", f"{metrics_data.get('accuracy', 0):.5f}")
        c2.metric("📊 F1 Score (Weighted)", f"{metrics_data.get('f1_score_weighted', 0):.5f}")
        c3.metric("📈 ROC-AUC (Weighted OvR)", f"{metrics_data.get('roc_auc_weighted_ovr', 0):.5f}")

        st.divider()

        # ---- Performance Plots ----
        st.subheader("📊 Performance Visualizations")
        
        plots = metrics.get('plots', {})
        
        if plots:
            # Display plots in a 2-column layout for better visibility
            col1, col2 = st.columns(2)
            
            with col1:
                # ROC Curve
                roc_path = plots.get('roc_curve_dos')
                if roc_path and os.path.exists(roc_path):
                    st.markdown("#### ROC Curve (DoS vs Rest)")
                    st.image(roc_path, use_container_width=True)
                else:
                    st.warning(f"ROC curve image not found: {roc_path}")
                
                # Class Distribution
                dist_path = plots.get('class_distribution')
                if dist_path and os.path.exists(dist_path):
                    st.markdown("#### Class Distribution")
                    st.image(dist_path, use_container_width=True)
                else:
                    st.warning(f"Class distribution image not found: {dist_path}")
            
            with col2:
                # Confusion Matrix
                cm_path = plots.get('confusion_matrix')
                if cm_path and os.path.exists(cm_path):
                    st.markdown("#### Confusion Matrix")
                    st.image(cm_path, use_container_width=True)
                else:
                    st.warning(f"Confusion matrix image not found: {cm_path}")
        
        # ---- Notes ----
        notes = metrics.get('notes', [])
        if notes:
            st.divider()
            st.subheader("📝 Notes")
            for note in notes:
                st.markdown(f"<span style='color: #008800; font-family: VT323, monospace;'>» {note}</span>", unsafe_allow_html=True)

    st.divider()

    # =========================
    # WORKFLOW SUMMARY
    # =========================
    st.subheader("🔄 End-to-End System Workflow")

    st.markdown("""
    **1️⃣ Packet Capture**  
    Network packets are captured live from the system network interface.

    **2️⃣ Flow Construction**  
    Packets are grouped into flows using 5-tuple information
    (source IP, destination IP, ports, protocol).

    **3️⃣ Feature Extraction**  
    Statistical features are computed for each flow.

    **4️⃣ ML Inference**  
    The trained Random Forest model classifies each flow.

    **5️⃣ Visualization**  
    Predictions are stored in CSV logs and displayed on the dashboard,
    along with severity levels and flow inspection.

    This separation ensures **real-time detection** without slowing down
    the dashboard UI.
    """)


st.markdown("---")
st.caption("AI IDS Dashboard • Flow Drill-Down Enabled")
