import os
import json
import time
import threading
import requests
import pandas as pd
import numpy as np
import streamlit as st
import paho.mqtt.client as mqtt
from datetime import datetime
from sklearn.linear_model import LinearRegression
from dotenv import load_dotenv
from streamlit_autorefresh import st_autorefresh
import matplotlib.pyplot as plt
import base64
from PIL import Image

# Set font for matplotlib to avoid glyph warnings - use a font that supports emojis
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'DejaVu Sans', 'Arial']

# Function to convert image to base64
def convert_image_to_base64(image_path):
    try:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    except FileNotFoundError:
        st.warning(f"Background image not found: {image_path}")
        return None

# Load background image
image_base64 = convert_image_to_base64("C:/Users/user/Desktop/IOT PROJECT/images/pexels-ekamelev-813872.jpg")

# Set up Streamlit UI
st.set_page_config(page_title="IoT Environmental Dashboard", layout="wide")

# Set background image using base64 - FIXED VERSION
if image_base64:
    st.markdown(f"""
        <style>
            .stApp {{
                background-image: url(data:image/jpeg;base64,{image_base64});
                background-size: auto;
                background-repeat: no-repeat;
                background-attachment: fixed;
                background-position: center;
            }}
            
            /* Make content more readable on background */
            .stApp > header {{
                background-color: transparent;
            }}
            
            /* Optional: Add semi-transparent overlay for better text readability */
            .stApp::before {{
                content: "";
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background-color: rgba(0, 0, 0, 0.3);
                z-index: -1;
            }}
            
            /* Ensure text is readable */
            .stMarkdown, .stWrite {{
                color: white !important;
            }}
            
            h1, h2, h3, h4, h5, h6 {{
                color: white !important;
            }}
        </style>
    """, unsafe_allow_html=True)

# Load environment variables
load_dotenv()

THINGSPEAK_CHANNEL_ID = os.getenv("THINGSPEAK_CHANNEL_ID")
THINGSPEAK_READ_API_KEY = os.getenv("THINGSPEAK_READ_API_KEY")

MQTT_BROKER = "eu1.cloud.thethings.network"
MQTT_PORT = 8883
TTN_APP_ID = os.getenv("TTN_APP_ID")
TTN_DEVICE_ID = os.getenv("TTN_DEVICE_ID")
TTN_API_KEY = os.getenv("TTN_API_KEY")

st.title("🌡️ Environmental Dashboard📊")

# Auto-refresh every 120 seconds
count = st_autorefresh(interval=120 * 1000, limit=None, key="datarefresh")
st.write("🔄 Dashboard refresh interval: 120 seconds")
st.write("---")

# Function to fetch historical data from ThingSpeak
@st.cache_data(ttl=30)
def fetch_thingspeak_data():
    url = f"https://api.thingspeak.com/channels/{THINGSPEAK_CHANNEL_ID}/feeds.json"
    params = {"api_key": THINGSPEAK_READ_API_KEY, "results": 8000}
    resp = requests.get(url, params=params)
    if resp.status_code != 200:
        st.error("❌ Failed to fetch ThingSpeak data")
        return pd.DataFrame()

    data = resp.json()["feeds"]
    df = pd.DataFrame(data)
    df["received_at"] = pd.to_datetime(df["created_at"])
    df["battery_voltage"] = pd.to_numeric(df["field1"], errors="coerce")
    df["temperature"] = pd.to_numeric(df["field2"], errors="coerce")
    df["humidity"] = pd.to_numeric(df["field3"], errors="coerce")
    df["motion"] = pd.to_numeric(df["field4"], errors="coerce")
    df["last_battery_percentage"] = pd.to_numeric(df["field5"], errors="coerce")
    return df

@st.cache_data(ttl=30)
def fetch_latest_data():
    url = f"https://api.thingspeak.com/channels/{THINGSPEAK_CHANNEL_ID}/feeds.json"
    params = {"api_key": THINGSPEAK_READ_API_KEY, "results": 1}
    resp = requests.get(url, params=params)
    if resp.status_code != 200:
        st.error("❌ Failed to fetch latest data from ThingSpeak")
        return None
    return resp.json()["feeds"][0]

df = fetch_thingspeak_data()
latest_data = fetch_latest_data()

# Live Sensor Readings Section
st.write("## 📡 Live Sensor Readings")

if latest_data:
    # Define custom CSS for sensor cards
    st.markdown("""
        <style>
        .sensor-card {
            background: linear-gradient(135deg, #f5f5f5 0%, #e8e8e8 100%);
            border-radius: 12px;
            padding: 25px;
            text-align: center;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
            border: 2px solid #ddd;
        }
        
        .sensor-label {
            font-size: 14px;
            font-weight: 600;
            color: #666;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 12px;
        }
        
        .sensor-value {
            font-size: 42px;
            font-weight: bold;
            margin: 10px 0;
        }
        
        .sensor-icon {
            font-size: 48px;
            margin-bottom: 10px;
        }
        
        .temp-value {
            color: #E74C3C;
        }
        
        .humidity-value {
            color: #3498DB;
        }
        
        .battery-value {
            color: #27AE60;
        }
        
        .motion-value {
            color: #F39C12;
        }
        
        .sensor-unit {
            font-size: 18px;
            color: #555;
            font-weight: 500;
        }
        
        .sensor-timestamp {
            font-size: 11px;
            color: #999;
            margin-top: 10px;
            font-style: italic;
        }
        </style>
    """, unsafe_allow_html=True)

    # Create 4 columns for sensor cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
            <div class='sensor-card'>
                <div class='sensor-icon'>🌡️</div>
                <div class='sensor-label'>Temperature</div>
                <div class='sensor-value temp-value'>{float(latest_data['field2']):.1f}</div>
                <div class='sensor-unit'>°C</div>
                <div class='sensor-timestamp'>{latest_data['created_at']}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
            <div class='sensor-card'>
                <div class='sensor-icon'>💧</div>
                <div class='sensor-label'>Humidity</div>
                <div class='sensor-value humidity-value'>{float(latest_data['field3']):.1f}</div>
                <div class='sensor-unit'>%</div>
                <div class='sensor-timestamp'>{latest_data['created_at']}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
            <div class='sensor-card'>
                <div class='sensor-icon'>🔋</div>
                <div class='sensor-label'>Battery</div>
                <div class='sensor-value battery-value'>{float(latest_data['field1']):.2f}</div>
                <div class='sensor-unit'>V</div>
                <div class='sensor-timestamp'>{latest_data['created_at']}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
            <div class='sensor-card'>
                <div class='sensor-icon'>⚡</div>
                <div class='sensor-label'>Motion Events</div>
                <div class='sensor-value motion-value'>{int(float(latest_data['field4'])) if latest_data['field4'] else 0}</div>
                <div class='sensor-unit'>events</div>
                <div class='sensor-timestamp'>{latest_data['created_at']}</div>
            </div>
        """, unsafe_allow_html=True)

st.write("---")

# Function to predict time of day
def predict_time_of_day(df, field):
    df = df.dropna(subset=[field])
    df = df.copy()  # Make a copy to avoid the warning
    df["hour"] = df["received_at"].dt.hour
    X = df[["hour"]]
    y = df[field]
    model = LinearRegression()
    model.fit(X, y)
    times = pd.DataFrame({"hour": [6, 12, 18, 0]})  # morning, noon, evening, night
    predictions = model.predict(times)
    return dict(zip(["Morning", "Noon", "Evening", "Night"], predictions))

# Function to load images safely
def load_image(image_path):
    try:
        return Image.open(image_path)
    except Exception as e:
        st.error(f"Failed to load image: {image_path}. Error: {e}")
        return None

# Load temperature and humidity images
temperature_images = {
    "Morning": load_image("C:/Users/user/Desktop/IOT PROJECT/images/Morning.png"),
    "Noon": load_image("C:/Users/user/Desktop/IOT PROJECT/images/Noon.png"),
    "Evening": load_image("C:/Users/user/Desktop/IOT PROJECT/images/Evening.png"),
    "Night": load_image("C:/Users/user/Desktop/IOT PROJECT/images/Night.png")
}

humidity_images = temperature_images.copy()

# Prediction Display Section
if not df.empty:
    temp_predictions = predict_time_of_day(df, "temperature")
    hum_predictions = predict_time_of_day(df, "humidity")

    # Define shared card CSS
    st.markdown("""
        <style>
        .prediction-card {
            background-color: rgba(249, 249, 249, 0.95);
            border-radius: 15px;
            box-shadow: 2px 2px 8px rgba(0,0,0,0.3);
            padding: 15px;
            text-align: center;
            margin-bottom: 10px;
        }
        .prediction-title {
            font-weight: bold;
            font-size: 18px;
            margin-bottom: 10px;
            color: #333;
        }
        .prediction-value {
            font-size: 22px;
            font-weight: bold;
            color: #333;
        }
        </style>
    """, unsafe_allow_html=True)

    # Temperature Prediction
    st.write("## 🌡️ Temperature Predictions (°C)")
    temp_cols = st.columns(len(temp_predictions))
    for i, (period, value) in enumerate(temp_predictions.items()):
        with temp_cols[i]:
            st.markdown("<div class='prediction-card'>", unsafe_allow_html=True)
            if temperature_images[period]:
                st.image(temperature_images[period], width='stretch')
            st.markdown(f"<div class='prediction-title'>{period}</div>", unsafe_allow_html=True)
            st.markdown(f"<div class='prediction-value'>{value:.2f} °C</div>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

    # Humidity Prediction
    st.write("## 💧 Humidity Predictions (%)")
    hum_cols = st.columns(len(hum_predictions))
    for i, (period, value) in enumerate(hum_predictions.items()):
        with hum_cols[i]:
            st.markdown("<div class='prediction-card'>", unsafe_allow_html=True)
            if humidity_images[period]:
                st.image(humidity_images[period], width='stretch')
            st.markdown(f"<div class='prediction-title'>{period}</div>", unsafe_allow_html=True)
            st.markdown(f"<div class='prediction-value'>{value:.2f} %</div>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

# Calculate Daily Averages
st.write("### 📈 Daily Averages for Temperature, Humidity, and Battery Voltage")
df['date'] = df['received_at'].dt.date
daily_avg = df.groupby('date').agg({
    'temperature': 'mean',
    'humidity': 'mean',
    'battery_voltage': 'mean',
    'motion': 'sum',
    'last_battery_percentage': 'mean'
}).reset_index()

daily_avg.columns = ['Date', 'Average Temperature (°C)', 'Average Humidity (%)', 
                     'Average Battery Voltage (V)', 'Total Motion', 
                     'Average Battery Percentage (%)']
daily_avg['Date'] = pd.to_datetime(daily_avg['Date']).dt.strftime('%d/%m/%Y')

st.dataframe(daily_avg, width='stretch')

# Plot Daily Averages
st.write("### 📊 Daily Trends")
if not daily_avg.empty:
    plots = [
        ("Date", "Average Temperature (°C)", daily_avg['Average Temperature (°C)'], 'orange', "Daily Average Temperature"),
        ("Date", "Average Humidity (%)", daily_avg['Average Humidity (%)'], 'blue', "Daily Average Humidity"),
        ("Date", "Average Battery Voltage (V)", daily_avg['Average Battery Voltage (V)'], 'green', "Daily Average Battery Voltage"),
        ("Date", "Total Motion", daily_avg['Total Motion'], 'red', "Total Motion per Day"),
        ("Date", "Average Battery Percentage (%)", daily_avg['Average Battery Percentage (%)'], 'purple', "Average Battery Percentage per Day")
    ]

    st.markdown("""
        <style>
        .chart-card {
            background-color: rgba(249, 249, 249, 0.95);
            border-radius: 15px;
            box-shadow: 2px 2px 8px rgba(0,0,0,0.3);
            padding: 15px;
            margin-bottom: 25px;
        }
        </style>
    """, unsafe_allow_html=True)

    for i in range(0, len(plots), 2):
        cols = st.columns(2)
        for j, col in enumerate(cols):
            if i + j < len(plots):
                with col:
                    x_label, y_label, y_data, color, title = plots[i + j]
                    fig, ax = plt.subplots(figsize=(7, 4))
                    ax.plot(daily_avg[x_label], y_data, marker='o', color=color, linewidth=2)
                    ax.set_title(title, fontsize=13, fontweight='bold')
                    ax.set_xlabel('Date')
                    ax.set_ylabel(y_label)
                    ax.tick_params(axis='x', rotation=45)
                    ax.grid(True, linestyle='--', alpha=0.6)

                    st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
                    st.pyplot(fig)
                    st.markdown("</div>", unsafe_allow_html=True)
                    plt.close(fig)  # Close figure to free memory
else:
    st.warning("⚠️ No daily average data available for plotting.")

# Historical Data Preview
if df.empty:
    st.warning("⚠️ No historical data found.")
else:
    st.write("### 📜 Historical Data Preview")
    columns_to_show = [
        "battery_voltage",
        "temperature",
        "humidity",
        "motion",
        "received_at",
        "last_battery_percentage"
    ]
    st.dataframe(df[columns_to_show].tail(10), width='stretch')

    last_historical_data = df.iloc[-1][columns_to_show].to_frame().T
    last_historical_data.columns = [
        'Battery Voltage (V)',
        'Temperature (°C)',
        'Humidity (%)',
        'Motion',
        'Received At',
        'Last Battery Percentage (%)'
    ]
    last_historical_data = last_historical_data.T
    last_historical_data.columns = ['Value']

    st.write("### 🕒 Last Historical Data Entry")
    st.dataframe(last_historical_data.T, width='stretch')

# MQTT Real-Time Publishing - Fixed threading context issues
mqtt_connected = False

def on_connect(client, userdata, flags, rc, properties=None):
    global mqtt_connected
    if rc == 0:
        mqtt_connected = True
    else:
        mqtt_connected = False

client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
client.username_pw_set(username=TTN_APP_ID, password=TTN_API_KEY)
client.tls_set()
client.on_connect = on_connect

def start_mqtt():
    try:
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        client.loop_forever()
    except Exception as e:
        pass  # Silently handle connection errors in thread

# Only start MQTT thread once using session state
if 'mqtt_started' not in st.session_state:
    mqtt_thread = threading.Thread(target=start_mqtt, daemon=True)
    mqtt_thread.start()
    st.session_state.mqtt_started = True

# Display MQTT status
if mqtt_connected:
    st.success("✅ Connected to TTN MQTT broker")
else:
    st.info("🔄 Connecting to TTN MQTT broker...")

st.write("🚀 Dashboard Ready — Predictions auto-refresh every 120 seconds.")