import streamlit as st
import requests
import pandas as pd
import numpy as np
import datetime
import plotly.graph_objects as go

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(page_title="AI RCA Dashboard", layout="wide")
st.title("🚀 AI Root Cause Analysis Dashboard")

# -----------------------------
# FETCH DATA
# -----------------------------
try:
    rca_data = requests.get("http://127.0.0.1:8000/ml-rca").json()
    metrics_data = requests.get("http://127.0.0.1:8000/metrics").json()
except:
    st.error("❌ Backend not running")
    st.stop()

# -----------------------------
# TIMESTAMP
# -----------------------------
st.caption(f"🕒 Last Updated: {datetime.datetime.now().strftime('%H:%M:%S')}")

# -----------------------------
# TOP METRICS
# -----------------------------
col1, col2, col3 = st.columns(3)

col1.metric("⚠️ Anomalies", rca_data.get("anomalies_detected", 0))
col2.metric("📊 Total Requests", rca_data.get("total_requests", 0))
col3.metric("📈 Severity", rca_data.get("severity", "N/A"))

# -----------------------------
# ROOT CAUSE (FIXED UI)
# -----------------------------
st.subheader("🔥 Root Cause")

root_cause = rca_data.get("root_cause", "")

def get_color_box(col, cause):
    if cause in ["latency", "error_code"]:
        col.error(cause.upper())
    elif cause in ["cpu", "memory"]:
        col.warning(cause.upper())
    else:
        col.info(cause.upper())

if root_cause:
    causes = [c.strip() for c in root_cause.split("+")]
    cols = st.columns(len(causes))

    for i, cause in enumerate(causes):
        get_color_box(cols[i], cause)
else:
    st.info("No root cause detected")

# -----------------------------
# ALERT SYSTEM
# -----------------------------
severity = rca_data.get("severity", "LOW")

if severity == "CRITICAL":
    st.error("🚨 CRITICAL ISSUE DETECTED")
elif severity == "HIGH":
    st.warning("⚠️ HIGH RISK SYSTEM")
elif severity == "MEDIUM":
    st.info("ℹ️ MEDIUM IMPACT")
else:
    st.success("✅ SYSTEM STABLE")

# -----------------------------
# MAIN GRID
# -----------------------------
left, right = st.columns([2, 1])

# -----------------------------
# GRAPH
# -----------------------------
with left:

    st.subheader("📈 Metrics with Anomalies")

    if metrics_data:
        df = pd.DataFrame(metrics_data).tail(40)

        anomalies = rca_data.get("anomalous_requests", [])
        anomaly_ids = set([a["request_id"] for a in anomalies])

        df["is_anomaly"] = df["request_id"].apply(
            lambda x: 1 if x in anomaly_ids else 0
        )

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=df.index,
            y=df["latency"],
            mode='lines',
            name='Latency'
        ))

        fig.add_trace(go.Scatter(
            x=df[df["is_anomaly"] == 1].index,
            y=df[df["is_anomaly"] == 1]["latency"],
            mode='markers',
            name='Anomaly',
            marker=dict(size=10)
        ))

        fig.update_layout(height=350)

        st.plotly_chart(fig, use_container_width=True)

# -----------------------------
# FEATURE IMPACT
# -----------------------------
with right:

    st.subheader("📊 Feature Impact")

    feat_df = pd.DataFrame(
        list(rca_data.get("feature_impact_scores", {}).items()),
        columns=["Feature", "Impact"]
    )

    if not feat_df.empty:
        feat_df["Impact"] = feat_df["Impact"] / feat_df["Impact"].sum()
        st.bar_chart(feat_df.set_index("Feature"))

# -----------------------------
# LLM RCA (CLEAN FORMAT)
# -----------------------------
st.subheader("🧠 AI Root Cause Explanation")

llm_text = rca_data.get("llm_explanation", "")

def extract_line(text, key):
    for line in text.split("\n"):
        if line.lower().startswith(key.lower()):
            return line.split(":", 1)[-1].strip()
    return "N/A"

issue = extract_line(llm_text, "Issue")
cause = extract_line(llm_text, "Cause")
impact = extract_line(llm_text, "Impact")
solution = extract_line(llm_text, "Solution")

c1, c2, c3, c4 = st.columns(4)

c1.error(f"🔴 Issue\n\n{issue}")
c2.warning(f"🟡 Cause\n\n{cause}")
c3.success(f"🟢 Impact\n\n{impact}")
c4.info(f"🔵 Solution\n\n{solution}")

# -----------------------------
# ROOT CAUSE INSIGHTS
# -----------------------------
st.subheader("📌 Root Cause Insights")

insight_map = {
    "latency": "Slow response → optimize processing",
    "cpu": "CPU overload → optimize or scale",
    "memory": "Memory pressure → possible leak",
    "response_size": "Large payload → compress data",
    "error_code": "Backend errors → fix exceptions",
    "disk_io": "Disk bottleneck → optimize I/O",
    "network_latency": "Network delay → improve routing",
    "db_query_time": "Slow DB → optimize queries"
}

if root_cause:
    causes = [c.strip() for c in root_cause.split("+")]
    cols = st.columns(len(causes))

    for i, c in enumerate(causes):
        cols[i].markdown(f"**{c.upper()}**\n\n{insight_map.get(c, c)}")

# -----------------------------
# ANOMALY TABLE
# -----------------------------
st.subheader("🚨 Anomaly Breakdown")

anomalies = rca_data.get("anomalous_requests", [])

if anomalies:
    df_anom = pd.DataFrame(anomalies)
    st.dataframe(df_anom, use_container_width=True)
else:
    st.success("No anomalies detected")

# -----------------------------
# EXPORT REPORT
# -----------------------------
st.subheader("📥 Export Report")

if metrics_data:
    df_export = pd.DataFrame(metrics_data)

    csv = df_export.to_csv(index=False).encode('utf-8')

    st.download_button(
        label="📄 Download CSV Report",
        data=csv,
        file_name="rca_report.csv",
        mime="text/csv"
    )

# -----------------------------
# FOOTER
# -----------------------------
st.markdown("---")
st.caption("AI RCA System | FastAPI + ML + LLM + Streamlit 🚀")