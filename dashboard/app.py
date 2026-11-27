import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests

from datetime import datetime, timedelta
from streamlit_autorefresh import st_autorefresh


# =====================================================
# CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="AI-Powered AIOps",
    page_icon="🚀",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"

HISTORY_LIMIT = 300
ALERT_LIMIT = 500
AUTO_CHECK_SECONDS = 30

st.markdown("""
<style>
div[data-testid="stMetric"] {
    background: rgba(128,128,128,0.08);
    border: 1px solid rgba(128,128,128,0.18);
    padding: 14px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

# Refresh dashboard every 5 seconds
st_autorefresh(
    interval=5000,
    key="live_refresh"
)


# =====================================================
# SESSION STATE
# =====================================================

defaults = {
    "prediction_history": [],
    "last_prediction": None,
    "prediction_time": None,
    "prediction_error": None,
    "auto_monitoring": True,
    "last_auto_check": None,
    "previous_auto_monitoring": True
}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


# =====================================================
# BACKEND FUNCTIONS
# =====================================================

def get_metrics():

    try:

        response = requests.get(
            f"{API_URL}/metrics",
            timeout=5
        )

        response.raise_for_status()

        return response.json(), None

    except requests.RequestException as e:

        return None, str(e)


def get_historical_metrics():

    try:

        response = requests.get(
            f"{API_URL}/metrics/history",
            params={"limit": HISTORY_LIMIT},
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        return data.get("metrics", []), None

    except requests.RequestException as e:

        return [], str(e)


def get_alerts():

    try:

        response = requests.get(
            f"{API_URL}/alerts",
            params={"limit": ALERT_LIMIT},
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        if isinstance(data, dict):
            return data.get("alerts", []), None

        if isinstance(data, list):
            return data, None

        return [], "Unexpected alert response."

    except requests.RequestException as e:

        return [], str(e)


def predict_anomaly(metrics):

    try:

        response = requests.post(
            f"{API_URL}/predict",
            json=metrics,
            timeout=10
        )

        response.raise_for_status()

        return response.json(), None

    except requests.RequestException as e:

        return None, str(e)


def update_alert(alert_id, action):

    try:

        response = requests.put(
            f"{API_URL}/alerts/{alert_id}/{action}",
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        return True, data.get(
            "message",
            "Alert updated successfully."
        )

    except requests.RequestException as e:

        return False, str(e)


# =====================================================
# SAVE PREDICTION
# =====================================================

def save_prediction(result):

    prediction_time = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    st.session_state.last_prediction = result

    st.session_state.prediction_time = prediction_time

    st.session_state.prediction_error = None

    st.session_state.prediction_history.append({

        "Time": prediction_time,

        "Prediction": result.get(
            "prediction",
            "Unknown"
        ),

        "Anomaly Score": result.get(
            "anomaly_score"
        ),

        "Decision Score": result.get(
            "decision_score"
        )

    })

    # Keep only the latest 100 predictions

    st.session_state.prediction_history = (
        st.session_state.prediction_history[-100:]
    )


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def to_number(value):

    try:
        return float(value)

    except (TypeError, ValueError):
        return 0.0


def calculate_health(cpu, memory, disk):

    average = (cpu + memory + disk) / 3

    return round(
        max(0, min(100, 100 - average)),
        1
    )


def show_metrics(cpu, memory, disk):

    c1, c2, c3 = st.columns(3)

    c1.metric("CPU Usage", f"{cpu:.2f}%")

    c2.metric("Memory Usage", f"{memory:.2f}%")

    c3.metric("Disk Usage", f"{disk:.2f}%")


def show_alert_summary(alerts):

    total = len(alerts)

    new = sum(
        a.get("status", "New") == "New"
        for a in alerts
    )

    acknowledged = sum(
        a.get("status") == "Acknowledged"
        for a in alerts
    )

    resolved = sum(
        a.get("status") == "Resolved"
        for a in alerts
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Alerts", total)

    c2.metric("New Alerts", new)

    c3.metric("Acknowledged", acknowledged)

    c4.metric("Resolved", resolved)


def prepare_history(records):

    if not records:
        return pd.DataFrame()

    df = pd.DataFrame(records)

    if "timestamp" not in df.columns:
        return pd.DataFrame()

    df["Time"] = pd.to_datetime(
        df["timestamp"],
        errors="coerce",
        utc=True
    )

    df = df.dropna(subset=["Time"])

    field_mapping = {
        "cpu_usage": "CPU",
        "memory_usage": "Memory",
        "disk_usage": "Disk",
        "network_upload_speed_mbps": "Upload",
        "network_download_speed_mbps": "Download"
    }

    for original, new in field_mapping.items():

        if original in df.columns:

            df[new] = pd.to_numeric(
                df[original],
                errors="coerce"
            ).fillna(0)

        else:

            df[new] = 0

    return df.sort_values("Time").reset_index(drop=True)


# =====================================================
# HEADER
# =====================================================

st.title("🚀 AI-Powered AIOps Dashboard")

st.subheader(
    "Intelligent Server Monitoring Platform"
)

st.caption(
    "Live system monitoring | Automatic refresh every 5 seconds"
)


# =====================================================
# NAVIGATION
# =====================================================

page = st.sidebar.selectbox(
    "Navigation",
    [
        "Dashboard",
        "System Metrics",
        "Anomaly Detection",
        "Alert Management",
        "Advanced Analytics"
    ]
)

st.sidebar.divider()

st.sidebar.caption("FastAPI Backend")

st.sidebar.code(API_URL)


# =====================================================
# AUTOMATIC MONITORING CONTROL
# =====================================================

st.sidebar.divider()

st.sidebar.subheader("🤖 Automatic Monitoring")

auto_enabled = st.sidebar.toggle(
    "Enable Auto Detection",
    key="auto_monitoring",
    help="Run AI anomaly detection every 30 seconds."
)

st.sidebar.caption(
    f"Automatic AI checks every {AUTO_CHECK_SECONDS} seconds."
)

# Reset timer when monitoring is switched ON or OFF

if auto_enabled != st.session_state.previous_auto_monitoring:

    st.session_state.last_auto_check = None

    st.session_state.previous_auto_monitoring = auto_enabled


# =====================================================
# FETCH DATA
# =====================================================

metrics, metrics_error = get_metrics()

history_records, history_error = get_historical_metrics()

alerts, alerts_error = get_alerts()


# =====================================================
# BACKEND CONNECTION
# =====================================================

if metrics is None:

    st.error("⚠️ Backend not connected!")

    st.info("Please start FastAPI.")

    st.code(
        "uvicorn backend.main:app --reload "
        "--host 127.0.0.1 --port 8000"
    )

    if metrics_error:
        st.caption(metrics_error)

    st.stop()


st.success("✅ Backend Connected Successfully")


if history_error:

    st.warning(
        "Historical database data could not be loaded. "
        "Check the /metrics/history endpoint."
    )

else:

    st.caption(
        f"Historical records loaded from SQLite: "
        f"{len(history_records)}"
    )


if alerts_error:

    st.warning(
        f"Alert refresh issue: {alerts_error}"
    )


# =====================================================
# EXTRACT CURRENT METRICS
# =====================================================

cpu = to_number(metrics.get("cpu_usage"))

memory = to_number(metrics.get("memory_usage"))

disk = to_number(metrics.get("disk_usage"))

upload = to_number(
    metrics.get("network_upload_speed_mbps")
)

download = to_number(
    metrics.get("network_download_speed_mbps")
)

health = calculate_health(
    cpu,
    memory,
    disk
)


# =====================================================
# PREPARE DATABASE HISTORY
# =====================================================

history_df = prepare_history(history_records)


# =====================================================
# AUTOMATIC ANOMALY DETECTION
# =====================================================

if st.session_state.auto_monitoring:

    now = datetime.now()

    last_check = st.session_state.last_auto_check

    should_check = (
        last_check is None
        or now - last_check >= timedelta(
            seconds=AUTO_CHECK_SECONDS
        )
    )

    if should_check:

        with st.spinner(
            "Running automatic AI detection..."
        ):

            result, error = predict_anomaly(metrics)

        st.session_state.last_auto_check = now

        if result is not None:

            save_prediction(result)

        else:

            st.session_state.prediction_error = error


# =====================================================
# DASHBOARD PAGE
# =====================================================

if page == "Dashboard":

    st.header("📊 Live System Overview")

    show_metrics(cpu, memory, disk)

    st.divider()

    st.subheader("💚 System Health Score")

    col1, col2 = st.columns([1, 3])

    col1.metric(
        "Health Score",
        f"{health}/100"
    )

    col2.progress(health / 100)

    if health >= 80:

        col2.success(
            "System resources are in a healthy range."
        )

    elif health >= 60:

        col2.warning(
            "Moderate resource utilization."
        )

    else:

        col2.error(
            "High resource utilization detected."
        )

    st.caption(
        "Calculated using average CPU, memory and disk usage. "
        "This is not the ML model's confidence score."
    )

    st.divider()

    st.subheader("📈 Historical Performance Monitoring")

    if not history_df.empty:

        fig = go.Figure()

        for column in ["CPU", "Memory", "Disk"]:

            fig.add_trace(
                go.Scatter(
                    x=history_df["Time"],
                    y=history_df[column],
                    mode="lines+markers",
                    name=column
                )
            )

        fig.update_layout(
            title="System Resource Usage",
            xaxis_title="Time",
            yaxis_title="Usage (%)",
            height=400,
            hovermode="x unified"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.info("No historical metrics available yet.")

    st.divider()

    st.subheader("🌐 Network Activity")

    n1, n2 = st.columns(2)

    n1.metric(
        "Upload Speed",
        f"{upload:.4f} MB/s"
    )

    n2.metric(
        "Download Speed",
        f"{download:.4f} MB/s"
    )

    if not history_df.empty:

        network_fig = px.line(
            history_df,
            x="Time",
            y=["Upload", "Download"],
            markers=True,
            title="Network Throughput"
        )

        network_fig.update_layout(
            yaxis_title="Speed (MB/s)"
        )

        st.plotly_chart(
            network_fig,
            use_container_width=True
        )

    else:

        st.info("Network history is not available.")

    st.divider()

    st.subheader("🚨 Recent Alerts")

    show_alert_summary(alerts)

    if alerts:

        st.dataframe(
            pd.DataFrame(alerts[:10]),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No alerts recorded yet.")

    if st.session_state.last_prediction:

        st.divider()

        st.subheader("Latest AI Prediction")

        result = st.session_state.last_prediction

        prediction = result.get("prediction", "Unknown")

        if prediction == "Anomaly Detected":

            st.error("🚨 Anomaly Detected")

        elif prediction == "Normal":

            st.success("✅ System is Normal")

        else:

            st.info(prediction)

        st.caption(
            f"Last AI check: {st.session_state.prediction_time}"
        )


# =====================================================
# SYSTEM METRICS PAGE
# =====================================================

elif page == "System Metrics":

    st.header("🖥️ System Metrics")

    show_metrics(cpu, memory, disk)

    st.divider()

    st.subheader("📊 Resource Utilization Gauges")

    columns = st.columns(3)

    for container, label, value in zip(
        columns,
        ["CPU", "Memory", "Disk"],
        [cpu, memory, disk]
    ):

        with container:

            gauge = go.Figure(
                go.Indicator(
                    mode="gauge+number",
                    value=value,
                    title={"text": f"{label} Usage"},
                    number={"suffix": "%"},
                    gauge={
                        "axis": {"range": [0, 100]},
                        "steps": [
                            {
                                "range": [0, 60],
                                "color": "#D9EAD3"
                            },
                            {
                                "range": [60, 80],
                                "color": "#FFF2CC"
                            },
                            {
                                "range": [80, 100],
                                "color": "#F4CCCC"
                            }
                        ],
                        "threshold": {
                            "line": {
                                "color": "red",
                                "width": 3
                            },
                            "value": 80
                        }
                    }
                )
            )

            gauge.update_layout(height=250)

            st.plotly_chart(
                gauge,
                use_container_width=True
            )

    st.divider()

    st.subheader("📈 Historical Performance from SQLite")

    if not history_df.empty:

        st.line_chart(
            history_df.set_index("Time")[
                ["CPU", "Memory", "Disk"]
            ],
            use_container_width=True
        )

        st.caption(
            f"Showing {len(history_df)} database records."
        )

    else:

        st.info("No historical records found.")

    st.divider()

    st.subheader("🌐 Network Metrics")

    c1, c2 = st.columns(2)

    c1.metric(
        "Upload Speed",
        f"{upload:.4f} MB/s"
    )

    c2.metric(
        "Download Speed",
        f"{download:.4f} MB/s"
    )

    st.divider()

    st.subheader("📋 Latest System Information")

    st.json(metrics)

    st.download_button(
        "⬇️ Download Current Metrics JSON",
        data=pd.Series(metrics).to_json(indent=2),
        file_name="current_system_metrics.json",
        mime="application/json"
    )

    if not history_df.empty:

        st.download_button(
            "⬇️ Download Historical Metrics CSV",
            data=history_df.to_csv(index=False),
            file_name="historical_system_metrics.csv",
            mime="text/csv"
        )


# =====================================================
# ANOMALY DETECTION PAGE
# =====================================================

elif page == "Anomaly Detection":

    st.header("🤖 AI Anomaly Detection")

    st.write(
        "Use the trained Isolation Forest model "
        "to identify unusual system behaviour."
    )

    show_metrics(cpu, memory, disk)

    if st.session_state.auto_monitoring:

        st.success(
            f"Automatic detection is ON. "
            f"AI checks every {AUTO_CHECK_SECONDS} seconds."
        )

    else:

        st.info(
            "Automatic detection is OFF. "
            "Use the manual button below."
        )

    st.divider()

    if st.button(
        "🔍 Run Anomaly Detection",
        type="primary",
        use_container_width=True
    ):

        with st.spinner("Analyzing system metrics..."):

            result, error = predict_anomaly(metrics)

        if result is not None:

            save_prediction(result)

            st.success("Prediction completed.")

        else:

            st.session_state.prediction_error = error

            st.error(error)

    st.divider()

    st.subheader("📊 Prediction Result")

    if st.session_state.prediction_error:

        st.error(
            st.session_state.prediction_error
        )

    if st.session_state.last_prediction:

        result = st.session_state.last_prediction

        prediction = result.get(
            "prediction",
            "Unknown"
        )

        if prediction == "Anomaly Detected":

            st.error("🚨 Anomaly Detected!")

            st.warning(
                "Unusual system behaviour detected."
            )

        elif prediction == "Normal":

            st.success("✅ System is Normal")

            st.info(
                "No unusual system behaviour detected."
            )

        else:

            st.warning(
                f"Prediction: {prediction}"
            )

        st.caption(
            f"Last prediction: "
            f"{st.session_state.prediction_time}"
        )

        st.json(result)

    elif not st.session_state.prediction_error:

        st.info("Waiting for the first AI prediction.")

    st.divider()

    st.subheader("🧾 Prediction History")

    prediction_df = pd.DataFrame(
        st.session_state.prediction_history
    )

    if not prediction_df.empty:

        st.dataframe(
            prediction_df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "⬇️ Download Prediction History CSV",
            data=prediction_df.to_csv(index=False),
            file_name="aiops_prediction_history.csv",
            mime="text/csv"
        )

    else:

        st.info("No predictions have been run yet.")

    st.divider()

    st.subheader("🚨 Latest Backend Alerts")

    if alerts:

        st.dataframe(
            pd.DataFrame(alerts[:10]),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No backend alerts recorded.")


# =====================================================
# ALERT MANAGEMENT PAGE
# =====================================================

elif page == "Alert Management":

    st.header("🚨 Alert Management")

    st.write(
        "Monitor, acknowledge and resolve system alerts."
    )

    show_alert_summary(alerts)

    st.divider()

    st.subheader("🔎 Filter Alerts")

    c1, c2 = st.columns(2)

    with c1:

        status_filter = st.selectbox(
            "Filter by Status",
            [
                "All",
                "New",
                "Acknowledged",
                "Resolved"
            ]
        )

    with c2:

        severity_filter = st.selectbox(
            "Filter by Severity",
            [
                "All",
                "Critical",
                "Warning",
                "Info"
            ]
        )

    filtered = alerts.copy()

    if status_filter != "All":

        filtered = [
            a for a in filtered
            if a.get("status", "New") == status_filter
        ]

    if severity_filter != "All":

        filtered = [
            a for a in filtered
            if a.get("severity") == severity_filter
        ]

    st.divider()

    st.subheader("📋 Alert Records")

    if not filtered:

        st.info(
            "No alerts match the selected filters."
        )

    else:

        for alert in filtered:

            alert_id = alert.get("id")

            status = alert.get("status", "New")

            with st.container(border=True):

                st.markdown(
                    f"### 🚨 Alert #{alert_id} - "
                    f"{alert.get('type', 'Unknown')}"
                )

                st.write(
                    f"**Message:** "
                    f"{alert.get('message', 'N/A')}"
                )

                c1, c2, c3 = st.columns(3)

                c1.write(
                    f"**Severity:** "
                    f"{alert.get('severity', 'N/A')}"
                )

                c2.write(
                    f"**Value:** "
                    f"{alert.get('value', 'N/A')}"
                )

                c3.write(
                    f"**Status:** {status}"
                )

                st.caption(
                    f"Timestamp: "
                    f"{alert.get('timestamp', 'N/A')}"
                )

                b1, b2 = st.columns(2)

                if status == "New":

                    with b1:

                        if st.button(
                            "✅ Acknowledge",
                            key=f"ack_{alert_id}",
                            use_container_width=True
                        ):

                            success, message = update_alert(
                                alert_id,
                                "acknowledge"
                            )

                            if success:

                                st.success(message)

                                st.rerun()

                            else:

                                st.error(message)

                if status in ["New", "Acknowledged"]:

                    with b2:

                        if st.button(
                            "✔ Resolve",
                            key=f"resolve_{alert_id}",
                            use_container_width=True
                        ):

                            success, message = update_alert(
                                alert_id,
                                "resolve"
                            )

                            if success:

                                st.success(message)

                                st.rerun()

                            else:

                                st.error(message)


# =====================================================
# ADVANCED ANALYTICS PAGE
# =====================================================

elif page == "Advanced Analytics":

    st.header("📊 Advanced Analytics")

    st.caption(
        "Analytics are generated using historical records "
        "retrieved from your SQLite database."
    )

    st.subheader("💚 System Health")

    st.metric(
        "Current Health Score",
        f"{health}/100"
    )

    st.progress(health / 100)

    st.divider()

    if not history_df.empty:

        st.subheader("📈 Resource Usage Comparison")

        resource_data = history_df.melt(
            id_vars=["Time"],
            value_vars=["CPU", "Memory", "Disk"],
            var_name="Resource",
            value_name="Usage"
        )

        fig = px.line(
            resource_data,
            x="Time",
            y="Usage",
            color="Resource",
            markers=True,
            title="CPU, Memory and Disk Usage"
        )

        fig.update_layout(
            yaxis_title="Usage (%)",
            hovermode="x unified"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.subheader("📊 Average Resource Utilization")

        averages = history_df[
            ["CPU", "Memory", "Disk"]
        ].mean()

        avg_fig = px.bar(
            x=averages.index,
            y=averages.values,
            labels={
                "x": "Resource",
                "y": "Average usage (%)"
            },
            title="Average Resource Utilization"
        )

        st.plotly_chart(
            avg_fig,
            use_container_width=True
        )

        st.divider()

        st.subheader("🌐 Network Throughput Analysis")

        network_data = history_df.melt(
            id_vars=["Time"],
            value_vars=["Upload", "Download"],
            var_name="Direction",
            value_name="Speed"
        )

        network_fig = px.line(
            network_data,
            x="Time",
            y="Speed",
            color="Direction",
            markers=True,
            title="Upload and Download Speed"
        )

        network_fig.update_layout(
            yaxis_title="Speed (MB/s)"
        )

        st.plotly_chart(
            network_fig,
            use_container_width=True
        )

    else:

        st.warning(
            "Historical metrics are not available for analytics."
        )

    st.divider()

    st.subheader("🚨 Alert Analytics")

    if alerts:

        alert_df = pd.DataFrame(alerts)

        if "status" not in alert_df.columns:
            alert_df["status"] = "New"

        if "severity" not in alert_df.columns:
            alert_df["severity"] = "Unknown"

        c1, c2 = st.columns(2)

        with c1:

            status_counts = (
                alert_df["status"]
                .fillna("Unknown")
                .value_counts()
            )

            status_fig = px.pie(
                names=status_counts.index,
                values=status_counts.values,
                title="Alerts by Status",
                hole=0.35
            )

            st.plotly_chart(
                status_fig,
                use_container_width=True
            )

        with c2:

            severity_counts = (
                alert_df["severity"]
                .fillna("Unknown")
                .value_counts()
            )

            severity_fig = px.bar(
                x=severity_counts.index,
                y=severity_counts.values,
                labels={
                    "x": "Severity",
                    "y": "Count"
                },
                title="Alerts by Severity",
                text=severity_counts.values
            )

            st.plotly_chart(
                severity_fig,
                use_container_width=True
            )

        st.subheader("Alert Records")

        st.dataframe(
            alert_df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No alert data available for analysis."
        )


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    "AI-Powered AIOps | Intelligent Server Monitoring Platform"
)

st.caption(
    "Developed using Python, Streamlit, FastAPI, SQLite, "
    "Plotly and Machine Learning"
)