import streamlit as st
import pandas as pd
from streamlit_autorefresh import st_autorefresh
from config import REFRESH_TIME, WINDOW_SIZE
from src.predict import predict_health


# Refresh dashboard automatically
st_autorefresh(
    interval=REFRESH_TIME * 1000,
    key="machine_refresh"
)

# Store current machine reading index
if "current_index" not in st.session_state:
    st.session_state.current_index = 0

if "start_time" not in st.session_state:
    st.session_state.start_time = pd.Timestamp.now()    

# Store prediction history
if "event_log" not in st.session_state:
    st.session_state.event_log = []    

# Load dataset
df = pd.read_csv("data/machine_health_data.csv")


# Statistics
mean_current = df["Current"].mean()
max_current = df["Current"].max()
std_current = df["Current"].std()

# Latest machine reading
current_row = df.iloc[[st.session_state.current_index]]
# Rolling window for live graphs
window_size = WINDOW_SIZE

start_index = max(0, st.session_state.current_index - window_size + 1)
end_index = st.session_state.current_index + 1

graph_df = df.iloc[start_index:end_index]

# Latest values
latest_voltage = current_row["Voltage"].values[0]
latest_current = current_row["Current"].values[0]
latest_frequency = current_row["Frequency"].values[0]
latest_kw = current_row["kW"].values[0]
latest_kva = current_row["kVA"].values[0]
latest_pf = current_row["PowerFactor"].values[0]

latest_time = current_row["Timestamp"].values[0]

# Get prediction from ML Engine
result = predict_health(
    latest_voltage,
    latest_current,
    latest_frequency,
    latest_kw,
    latest_kva,
    latest_pf
)

# Create current event
event = {
    "Timestamp": latest_time,
    "Status": result["prediction"],
    "Confidence (%)": round(result["confidence"], 2),
    "AHI (%)": round(result["ahi"], 2)
}

# Store only new events
if (
    len(st.session_state.event_log) == 0
    or st.session_state.event_log[-1]["Timestamp"] != latest_time
):
    st.session_state.event_log.append(event)

st.subheader("Machine Summary")

history_df = pd.DataFrame(st.session_state.event_log)

if not history_df.empty:

    healthy_count = (history_df["Status"] == "Healthy").sum()
    early_count = (history_df["Status"] == "Early Wear").sum()
    faulty_count = (history_df["Status"] == "Faulty").sum()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("🟢 Healthy", healthy_count)

    with col2:
        st.metric("🟡 Early Wear", early_count)

    with col3:
        st.metric("🔴 Faulty", faulty_count)









st.title("Grinding Machine Predictive Health")

# Move to next machine reading automatically
st.session_state.current_index += 1

if st.session_state.current_index >= len(df):
    st.session_state.current_index = 0

latest_time = current_row["Timestamp"].values[0]

st.caption(f"Last Updated : {latest_time}")

# Display Machine Status
if result["alert_level"] == "green":
    st.success("🟢 MACHINE STATUS : HEALTHY")

elif result["alert_level"] == "yellow":
    st.warning("🟡 MACHINE STATUS : EARLY WEAR")

else:
    st.error("🔴 MACHINE STATUS : FAULTY")


st.metric(
    "Prediction Confidence",
    f"{result['confidence']:.2f}%"
)

st.metric(
    "Asset Health Index (AHI)",
    f"{result['ahi']:.2f}%"
)

st.info(
    f"Recommendation:\n\n{result['recommendation']}"
)







st.subheader("Latest Machine Readings")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Voltage", f"{latest_voltage:.2f} V")

with col2:
    st.metric("Current", f"{latest_current:.2f} A")

with col3:
    st.metric("Frequency", f"{latest_frequency:.2f} Hz")

col4, col5, col6 = st.columns(3)

with col4:
    st.metric("kW", f"{latest_kw:.2f}")

with col5:
    st.metric("kVA", f"{latest_kva:.2f}")

with col6:
    st.metric("Power Factor", f"{latest_pf:.2f}")


df["Timestamp"] = pd.to_datetime(df["Timestamp"])

st.subheader("Current Trend")

st.line_chart(
    graph_df.set_index("Timestamp")["Current"]
) 

st.subheader("Voltage Trend")

st.line_chart(
    graph_df.set_index("Timestamp")["Voltage"]
)

st.subheader("Power (kW) Trend")

st.line_chart(
    graph_df.set_index("Timestamp")["kW"]
)


st.subheader("Power Factor Trend")

st.line_chart(
    graph_df.set_index("Timestamp")["PowerFactor"]
)
