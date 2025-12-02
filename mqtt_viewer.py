#!/usr/bin/env python3
"""
Simple MQTT Web Viewer
Run this script and open http://localhost:5000 in your browser
"""

from flask import Flask, render_template_string
import paho.mqtt.client as mqtt
import json
from datetime import datetime
import threading

app = Flask(__name__)

# Store received messages
messages = []
max_messages = 100

# HTML template
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>MQTT Message Viewer</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 20px;
            background: #f5f5f5;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
        }
        .stats {
            background: #e3f2fd;
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 20px;
        }
        .message {
            background: #f9f9f9;
            border-left: 4px solid #2196F3;
            padding: 15px;
            margin: 10px 0;
            border-radius: 4px;
        }
        .timestamp {
            color: #666;
            font-size: 0.9em;
        }
        .topic {
            color: #1976D2;
            font-weight: bold;
            margin-bottom: 10px;
        }
        pre {
            background: #263238;
            color: #aed581;
            padding: 15px;
            border-radius: 4px;
            overflow-x: auto;
            font-size: 0.9em;
        }
        .clear-btn {
            background: #f44336;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 4px;
            cursor: pointer;
            margin-bottom: 20px;
        }
        .clear-btn:hover {
            background: #d32f2f;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔌 MQTT Message Viewer</h1>
        <div class="stats">
            <strong>Broker:</strong> localhost:1883<br>
            <strong>Topic:</strong> warehouse/+/+/+/+<br>
            <strong>Messages Received:</strong> {{ message_count }}<br>
            <strong>Status:</strong> <span style="color: green;">● Connected</span>
        </div>
        <button class="clear-btn" onclick="clearMessages()">Clear Messages</button>
        <div id="messages">
            {% for msg in messages %}
            <div class="message">
                <div class="timestamp">{{ msg.timestamp }}</div>
                <div class="topic">📡 {{ msg.topic }}</div>
                <pre>{{ msg.payload }}</pre>
            </div>
            {% endfor %}
        </div>
    </div>
    <script>
        function clearMessages() {
            if (confirm('Clear all messages?')) {
                fetch('/clear', {method: 'POST'}).then(() => location.reload());
            }
        }
        // Auto-refresh every 2 seconds
        setTimeout(() => location.reload(), 2000);
    </script>
</body>
</html>
"""

# MQTT callback functions
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("✅ Connected to MQTT broker")
        # Subscribe to warehouse topics
        client.subscribe("warehouse/+/+/+/+")
        client.subscribe("warehouse/#")
    else:
        print(f"❌ Failed to connect, return code {rc}")

def on_message(client, userdata, msg):
    try:
        # Try to parse as JSON for pretty printing
        payload = msg.payload.decode('utf-8')
        try:
            payload_json = json.loads(payload)
            payload = json.dumps(payload_json, indent=2)
        except:
            pass  # Keep as plain text if not JSON
        
        message_data = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'topic': msg.topic,
            'payload': payload
        }
        
        messages.insert(0, message_data)
        if len(messages) > max_messages:
            messages.pop()
            
        print(f"📨 Received message on {msg.topic}")
    except Exception as e:
        print(f"Error processing message: {e}")

# Setup MQTT client
mqtt_client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION1)
mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message

# Flask routes
@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE, 
                                 messages=messages, 
                                 message_count=len(messages))

@app.route('/clear', methods=['POST'])
def clear_messages():
    global messages
    messages.clear()
    return "Cleared", 200

def start_mqtt():
    """Start MQTT client in a separate thread"""
    try:
        mqtt_client.connect("localhost", 1883, 60)
        mqtt_client.loop_start()
    except Exception as e:
        print(f"❌ Error connecting to MQTT: {e}")
        print("Make sure mosquitto is running on localhost:1883")

if __name__ == '__main__':
    print("🚀 Starting MQTT Web Viewer...")
    print("📡 Connecting to MQTT broker at localhost:1883")
    
    # Start MQTT client
    start_mqtt()
    
    print("🌐 Starting web server...")
    print("👉 Open http://localhost:5000 in your browser")
    print("📨 Waiting for MQTT messages...")
    print("\nPress Ctrl+C to stop\n")
    
    try:
        app.run(host='0.0.0.0', port=5000, debug=False)
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")
        mqtt_client.loop_stop()
        mqtt_client.disconnect()




