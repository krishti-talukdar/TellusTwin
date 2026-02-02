import paho.mqtt.client as mqtt
import json

def start_mqtt_listener(callback): 
    # Use the latest API version for stability
    client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
    
    # This internal function handles the 4 arguments from MQTT
    # then sends ONLY the data to your 'update_data' function
    def on_message(client, userdata, msg):
        try:
            # Decode the JSON from your friend's ESP32
            data = json.loads(msg.payload.decode())
            # Send the clean dictionary to app.py
            callback(data) 
        except Exception as e:
            print(f"MQTT Error: {e}")

    # Link the internal function to the client
    client.on_message = on_message
    
    # Connection settings
    client.connect("broker.hivemq.com", 1883, 60)
    
    # Must match the ESP32 code: tellustwin/farm/data
    client.subscribe("tellustwin/farm/data") 
    
    client.loop_start()
    return client