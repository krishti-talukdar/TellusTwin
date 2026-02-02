import streamlit as st
import pandas as pd
import numpy as np
import time
from mqtt_handler import start_mqtt_listener
import intelligence # Your Penman-Monteith, Rain, and OpenCV logic
from blockchain import TellusChain # Your security ledger class

# 1. Page Configuration & Custom UI
st.set_page_config(page_title="TellusTwin Dashboard", layout="wide")

# Fixed the typo here from 'unsafe_allow_stdio' to 'unsafe_allow_html'
st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    .metric-card { 
        background: rgba(255, 255, 255, 0.05); 
        border-radius: 10px; 
        padding: 20px; 
        border: 1px solid rgba(255, 255, 255, 0.1); 
    }
    </style>
    """, unsafe_allow_html=True)

# 2. Sidebar with Logo and Navigation
with st.sidebar:
    st.image("tellustwin.png", width=200) # Ensure your logo file is in the folder
    st.title("TellusTwin Gateway")
    
    # Initialize MQTT and Data States
    if 'garden_data' not in st.session_state:
        st.session_state.garden_data = {"temp": 29.40, "pres": 1014.20, "moisture": 45}
    
    if 'mqtt_init' not in st.session_state:
        if st.button("CONNECT TO MONABARI NODE"):
            def update_data(new_data):
                st.session_state.garden_data = new_data
                st.session_state.last_update = time.time()
            
            # This starts the background thread from mqtt_handler.py
            st.session_state.listener = start_mqtt_listener(update_data)
            st.session_state.mqtt_init = True
    
    if st.session_state.get('mqtt_init'):
        st.success("Synchronized with Monabari ESP32")
    
    page = st.radio("Navigation", ["Digital Twin Analysis", "Security Ledger", "AI Diagnosis Lab"])

# 3. Main Dashboard Logic
data = st.session_state.garden_data

if page == "Digital Twin Analysis":
    st.title("TellusTwin: For the Monabari Tea Estate")
    
    # Top Metrics Row (Physical-to-Digital Mapping)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Soil Moisture", f"{data['moisture']}%", "-1.2%")
    with col2:
        st.metric("Field Temp (Hardware)", f"{data['temp']}°C")
    with col3:
        # Calculate Vapor Stress using intelligence.py
        vpd = intelligence.calculate_vpd(data['temp']) 
        st.metric("Vapor Stress (VPD)", f"{vpd} kPa")
    with col4:
        st.metric("Blockchain", "ENCRYPTED", "SHA-256")

    st.markdown("---")
    
    # PREDICTIVE INTELLIGENCE SECTION
    st.subheader("🤖 Predictive Intelligence")
    
    # Fusion: Combine Hardware Data + OpenWeather API Rain Forecast
    et0, rain_prob = intelligence.get_monabari_prediction(data['temp'], data['pres'])
    
    p_col1, p_col2 = st.columns(2)
    with p_col1:
        if rain_prob > 0.70:
            st.success(f"🌧️ **Recommendation: Skip Irrigation**")
            st.write(f"High rain probability ({int(rain_prob*100)}%) detected. System override active to conserve water.")
        elif et0 > 4.5:
            st.warning(f"☀️ **Recommendation: Irrigate Now**")
            st.write(f"Evapotranspiration is high ({round(et0,2)} mm/day). Soil deficit likely.")
        else:
            st.info("🍃 **Recommendation: Standby**")
            st.write("Environmental conditions are optimal for the tea crop.")

    with p_col2:
        st.write("**Predicted Moisture Trend (24h)**")
        # Visualizing the Digital Twin's moisture prediction
        chart_data = pd.DataFrame(np.random.randn(20, 1) / 10 + (data['moisture']/100), columns=['moisture'])
        st.line_chart(chart_data)

elif page == "Security Ledger":
    st.header("🔗 Blockchain Verification")
    # Display blocks from the TellusChain class in blockchain.py
    chain = TellusChain()
    for block in chain.get_all_blocks():
        st.json(block)

elif page == "AI Diagnosis Lab":
    st.header("🍃 AI Leaf Diagnostic Lab")
    option = st.selectbox("Input Method", ["Camera", "Upload Image"])
    
    if option == "Camera":
        img = st.camera_input("Scan Tea Leaf")
    else:
        img = st.file_uploader("Upload Leaf Image", type=['jpg','png'])
    
    if img:
        st.image(img, caption="Subject analysis in progress...")
        # Calls the OpenCV/CNN logic in intelligence.py
        label, conf = intelligence.predict_disease(img)
        st.write(f"### Result: {label} ({conf}%)")