import streamlit as st
import serial
import time
import pandas as pd
import plotly.graph_objects as go

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Sensor Dashboard",
    page_icon="🌱",
    layout="wide",
)

# ─────────────────────────────────────────────
# CUSTOM CSS  – dark industrial theme
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Exo+2:wght@300;600;800&display=swap');

html, body, [data-testid="stAppViewContainer"] {
    background-color: #0d0f14;
    color: #e0e6f0;
    font-family: 'Exo 2', sans-serif;
}

[data-testid="stSidebar"] {
    background-color: #111318;
    border-right: 1px solid #1e2330;
}

h1, h2, h3 {
    font-family: 'Exo 2', sans-serif;
    font-weight: 800;
    letter-spacing: 0.04em;
}

/* Metric cards */
.metric-card {
    background: linear-gradient(135deg, #161a24 0%, #1a1f2e 100%);
    border: 1px solid #2a3045;
    border-radius: 12px;
    padding: 20px 24px;
    text-align: center;
}
.metric-label {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.75rem;
    color: #5a6a8a;
    text-transform: uppercase;
    letter-spacing: 0.15em;
    margin-bottom: 6px;
}
.metric-value {
    font-family: 'Share Tech Mono', monospace;
    font-size: 2rem;
    font-weight: 700;
    color: #4fc3f7;
}

/* Light bulb container */
.light-card {
    background: linear-gradient(135deg, #161a24 0%, #1a1f2e 100%);
    border: 1px solid #2a3045;
    border-radius: 12px;
    padding: 20px 24px;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
}

/* Glowing bulb ON */
.bulb-on {
    font-size: 3rem;
    filter: drop-shadow(0 0 14px #ffe066) drop-shadow(0 0 30px #ffaa00);
    animation: pulse-glow 1.5s ease-in-out infinite;
}
/* Dim bulb OFF */
.bulb-off {
    font-size: 3rem;
    filter: none;
    opacity: 0.25;
}
@keyframes pulse-glow {
    0%, 100% { filter: drop-shadow(0 0 10px #ffe066) drop-shadow(0 0 22px #ffaa00); }
    50%       { filter: drop-shadow(0 0 22px #ffe066) drop-shadow(0 0 50px #ffaa00); }
}

/* Alert / info boxes */
.alert-warn {
    background: rgba(255,160,0,0.12);
    border-left: 4px solid #ffa000;
    border-radius: 6px;
    padding: 10px 16px;
    color: #ffcc80;
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.85rem;
}
.alert-info {
    background: rgba(79,195,247,0.10);
    border-left: 4px solid #4fc3f7;
    border-radius: 6px;
    padding: 10px 16px;
    color: #b3e5fc;
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.85rem;
}
.alert-ok {
    background: rgba(0,230,118,0.08);
    border-left: 4px solid #00e676;
    border-radius: 6px;
    padding: 10px 16px;
    color: #b9f6ca;
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.85rem;
}

div[data-testid="stSlider"] > div { color: #4fc3f7; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# TDS THRESHOLDS
# ─────────────────────────────────────────────
TDS_VERY_GOOD = 300
TDS_GOOD      = 600
TDS_POOR      = 900

# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
st.sidebar.markdown("## ⚙️ Connection")
arduino_port = st.sidebar.text_input("Arduino Port", "COM8")
baud_rate    = st.sidebar.number_input("Baud Rate", value=9600, step=100)
start_button = st.sidebar.toggle("▶ Start Reading")

st.sidebar.markdown("---")
st.sidebar.markdown("## 🎛️ Manual Inputs")

temperature = st.sidebar.slider(
    "🌡️ Temperature (°C)",
    min_value= 15.0, max_value=85.0, value=25.0, step=0.5,
    help="Used for Adjusted TDS calculation"
)
humidity = st.sidebar.slider(
    "💧 Humidity (%)",
    min_value=0, max_value=100, value=60,
    help="Display only – does not affect TDS"
)

# ─────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────
if 'sensor_data' not in st.session_state:
    st.session_state['sensor_data'] = pd.DataFrame(
        columns=['Time', 'TDS', 'Adjusted TDS']
    )

# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
st.markdown(
    "<h1 style='margin-bottom:4px'>🌱 Real-Time Sensor Dashboard</h1>"
    "<p style='color:#5a6a8a;font-family:Share Tech Mono,monospace;font-size:0.8rem;'>"
    "Arduino · Live TDS · Temperature-Compensated</p>",
    unsafe_allow_html=True
)
st.markdown("---")

# ─────────────────────────────────────────────
# TOP METRICS ROW
# ─────────────────────────────────────────────
col_t, col_h, col_l = st.columns([1, 1, 1])

with col_t:
    metric_temp = st.empty()

with col_h:
    metric_hum = st.empty()

with col_l:
    light_placeholder = st.empty()

# Initial render of static metrics
def render_static_metrics(temp_c, hum, light_val=0):
    metric_temp.markdown(
        f"""<div class="metric-card">
              <div class="metric-label">Temperature</div>
              <div class="metric-value">{temp_c:.1f} °C</div>
           </div>""",
        unsafe_allow_html=True
    )
    metric_hum.markdown(
        f"""<div class="metric-card">
              <div class="metric-label">Humidity</div>
              <div class="metric-value">{hum} %</div>
           </div>""",
        unsafe_allow_html=True
    )
    bulb_class = "bulb-on" if light_val == 1 else "bulb-off"
    status_txt  = "ON" if light_val == 1 else "OFF"
    light_placeholder.markdown(
        f"""<div class="metric-card">
              <div class="metric-label">Light Sensor</div>
              <div class="{bulb_class}">💡</div>
              <div style="font-family:'Share Tech Mono',monospace;font-size:0.9rem;
                          color:{'#ffe066' if light_val==1 else '#3a4055'}">
                  {status_txt}
              </div>
           </div>""",
        unsafe_allow_html=True
    )

render_static_metrics(temperature, humidity)

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# CHART PLACEHOLDERS
# ─────────────────────────────────────────────
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.markdown("### Raw TDS")
    chart_tds = st.empty()

with chart_col2:
    st.markdown("### Adjusted TDS")
    chart_adj = st.empty()

st.markdown("<br>", unsafe_allow_html=True)
alert_box = st.empty()

# ─────────────────────────────────────────────
# CHART BUILDER
# ─────────────────────────────────────────────
def build_chart(df, y_col, title, line_color="#4fc3f7"):
    fig = go.Figure()

    # Main line
    fig.add_trace(go.Scatter(
        x=df['Time'], y=df[y_col],
        mode='lines',
        line=dict(color=line_color, width=2.5),
        fill='tozeroy',
        fillcolor=f"rgba(79,195,247,0.07)",
        name=y_col
    ))

    # Threshold lines
    fig.add_hline(y=TDS_VERY_GOOD, line_dash="dot", line_color="#00e676",
                  annotation_text="Very Good", annotation_font_color="#00e676",
                  annotation_font_size=11)
    fig.add_hline(y=TDS_GOOD, line_dash="dot", line_color="#ffa000",
                  annotation_text="Good", annotation_font_color="#ffa000",
                  annotation_font_size=11)
    fig.add_hline(y=TDS_POOR, line_dash="dot", line_color="#f44336",
                  annotation_text="Poor", annotation_font_color="#f44336",
                  annotation_font_size=11)

    fig.update_layout(
        title=dict(text=title, font=dict(family="Exo 2", size=14, color="#e0e6f0")),
        paper_bgcolor="#0d0f14",
        plot_bgcolor="#0d0f14",
        font=dict(family="Share Tech Mono", color="#5a6a8a"),
        xaxis=dict(
            gridcolor="#1a1f2e", zeroline=False,
            tickfont=dict(size=10),
        ),
        yaxis=dict(
            gridcolor="#1a1f2e", zeroline=False,
            title="PPM", tickfont=dict(size=10),
        ),
        margin=dict(l=10, r=10, t=40, b=20),
        showlegend=False,
        height=300,
    )
    return fig

# Draw empty charts on load
def draw_empty_charts():
    empty_df = pd.DataFrame({'Time': [], 'TDS': [], 'Adjusted TDS': []})
    chart_tds.plotly_chart(
        build_chart(empty_df, 'TDS', 'Raw TDS over Time'),
        use_container_width=True, key="tds_init"
    )
    chart_adj.plotly_chart(
        build_chart(empty_df, 'Adjusted TDS', 'Adjusted TDS over Time', "#b39ddb"),
        use_container_width=True, key="adj_init"
    )

draw_empty_charts()

# ─────────────────────────────────────────────
# MAIN READING LOOP
# ─────────────────────────────────────────────
# NOTE: Arduino should send exactly 2 space-separated values per line:
#       <TDS_float>  <light_int>
#       Example serial output from Arduino:
#           Serial.print(tdsValue);
#           Serial.print(" ");
#           Serial.println(lightValue);  // 0 or 1

if start_button:
    try:
        ser = serial.Serial(arduino_port, int(baud_rate), timeout=1)
        time.sleep(2)
        st.sidebar.success(f"✅ Connected to {arduino_port}")
        ser.reset_input_buffer()

        read_count = 0

        while start_button:
            if ser.in_waiting > 0:
                raw_line = ser.readline().decode('utf-8', errors='ignore').strip()
                ser.reset_input_buffer()

                parts = raw_line.split()

                # Expect: TDS(float)  Light(0 or 1)
                if len(parts) == 2:
                    try:
                        tds   = float(parts[0])
                        light = int(parts[1])

                        # Adjusted TDS using slider temperature
                        temp_c   = temperature          # already in °C from slider
                        adj_tds  = tds / (1 + 0.02 * (temp_c - 25))

                        # Append to history (keep last 100 points)
                        new_row = pd.DataFrame({
                            'Time':         [pd.Timestamp.now()],
                            'TDS':          [tds],
                            'Adjusted TDS': [adj_tds],
                        })
                        st.session_state['sensor_data'] = pd.concat(
                            [st.session_state['sensor_data'], new_row]
                        ).tail(100)

                        df = st.session_state['sensor_data']

                        # ── Metrics ──
                        render_static_metrics(temp_c, humidity, light)

                        # ── Charts ──
                        read_count += 1
                        chart_tds.plotly_chart(
                            build_chart(df, 'TDS', 'Raw TDS over Time'),
                            use_container_width=True,
                            key=f"tds_{read_count}"
                        )
                        chart_adj.plotly_chart(
                            build_chart(df, 'Adjusted TDS', 'Adjusted TDS over Time', "#b39ddb"),
                            use_container_width=True,
                            key=f"adj_{read_count}"
                        )

                        # ── Alert logic ──
                        if adj_tds > TDS_POOR:
                            alert_box.markdown(
                                f'<div class="alert-warn">⚠️ Adjusted TDS is HIGH: {adj_tds:.1f} ppm — water quality is poor.</div>',
                                unsafe_allow_html=True
                            )
                        elif adj_tds > TDS_GOOD:
                            alert_box.markdown(
                                f'<div class="alert-info">ℹ️ Adjusted TDS is moderate: {adj_tds:.1f} ppm — acceptable but watch it.</div>',
                                unsafe_allow_html=True
                            )
                        else:
                            alert_box.markdown(
                                f'<div class="alert-ok">✅ Adjusted TDS is good: {adj_tds:.1f} ppm</div>',
                                unsafe_allow_html=True
                            )

                    except ValueError:
                        pass  # Skip malformed lines silently

            time.sleep(0.05)

    except Exception as e:
        st.error(f"❌ Connection error: {e}")
    finally:
        if 'ser' in locals() and ser.is_open:
            ser.close()
        st.sidebar.warning("🔌 Disconnected")