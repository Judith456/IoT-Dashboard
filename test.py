
import os
import time
import paho.mqtt.client as mqtt
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# --- TTN MQTT CONFIG ---
MQTT_BROKER = "eu1.cloud.thethings.network"
MQTT_PORT = 8883
TTN_APP_ID = os.getenv("TTN_APP_ID")
TTN_DEVICE_ID = os.getenv("TTN_DEVICE_ID")
TTN_API_KEY = os.getenv("TTN_API_KEY")


connected_flag = False

# MQTT Callbacks
def on_connect(client, userdata, flags, rc, properties=None):
    global connected_flag
    if rc == 0:
        connected_flag = True
        print("✅ Connected to TTN MQTT broker!")
        topic = f"v3/{TTN_APP_ID}@ttn/devices/{TTN_DEVICE_ID}/up"
        client.subscribe(topic)
        print(f"📡 Subscribed to: {topic}")
    elif rc == 4:
        print("❌ MQTT connection failed: Bad username or password (check API key)")
    elif rc == 5:
        print("❌ MQTT connection failed: Not authorized (check App ID or API key)")
    else:
        print(f"❌ MQTT connection failed with code: {rc}")

def on_message(client, userdata, msg):
    print("📩 Message received:")
    print(msg.topic, msg.payload.decode())

def test_connection():
    client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
    client.username_pw_set(username=TTN_APP_ID, password=TTN_API_KEY)
    client.tls_set()  # TTN requires TLS
    client.on_connect = on_connect
    client.on_message = on_message

    print("🔌 Connecting to TTN MQTT broker...")
    try:
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
    except Exception as e:
        print(f"❌ Connection error: {e}")
        return False

    client.loop_start()
    time.sleep(5)  # Wait for connection attempt
    client.loop_stop()

    return connected_flag

if __name__ == "__main__":
    if not TTN_APP_ID or not TTN_DEVICE_ID or not TTN_API_KEY:
        print("❌ Missing TTN_APP_ID, TTN_DEVICE_ID, or TTN_API_KEY in .env")
    else:
        success = test_connection()
        if success:
            print("🎉 MQTT credentials are valid!")
        else:
            print("⚠️ MQTT credential check failed. Please double-check your .env file.")
