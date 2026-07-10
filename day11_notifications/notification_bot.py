import os
import sys
import time
import requests
from gpiozero import MotionSensor
from signal import pause

# Get Discord Webhook URL from environment variables
webhook_url = os.environ.get("DISCORD_WEBHOOK_URL")

# Initialize PIR motion sensor on GPIO 5
try:
    # Using the non-conflicting GPIO 5 pin
    pir = MotionSensor(5)
except Exception as e:
    print(f"⚠️ Physical PIR sensor error: {e}. Running in MOCK MODE.")
    pir = None

# Notification timing settings to prevent API spam
last_alert_time = 0
COOLDOWN_SECONDS = 30  # Only send a message once every 30 seconds

def send_discord_alert(message):
    """
    Sends a POST request containing a message payload to our Discord channel webhook.
    """
    if not webhook_url:
        print(f"📡 [Mock Alert] (No webhook URL set). Payload: '{message}'")
        return
        
    payload = {
        "username": "PiMas Companion",
        "avatar_url": "https://raw.githubusercontent.com/gpiozero/gpiozero/master/docs/images/logo.png",
        "content": message
    }
    
    try:
        response = requests.post(webhook_url, json=payload, timeout=5)
        # Discord returns HTTP 204 No Content on a successful webhook post
        if response.status_code == 204:
            print("🚀 Push alert sent to Discord successfully!")
        else:
            print(f"❌ Webhook returned error code: {response.status_code}")
    except requests.exceptions.RequestException as error:
        print(f"❌ Network connection failed: {error}")

def on_motion():
    global last_alert_time
    current_time = time.time()
    
    # Check if we are outside the cooldown window
    if current_time - last_alert_time >= COOLDOWN_SECONDS:
        print("🚨 Intruder Alert triggered!")
        send_discord_alert("⚠️ **ALERT**: Motion detected in the room! The PiMas Companion security system has been tripped.")
        last_alert_time = current_time
    else:
        print("🚨 Motion detected, but notification was suppressed due to cooldown window.")

if pir:
    # Connect callback to rising-edge interrupt
    pir.when_motion = on_motion

print("--------------------------------------------------")
print("🎄 12 Days of PiMas - Day 11: Real-time Notifications")
if not webhook_url:
    print("⚠️  Warning: DISCORD_WEBHOOK_URL environment variable is not set.")
    print("Running in simulated notification mode.")
else:
    print("✅ Discord Webhook URL loaded successfully. Live alerts enabled.")
print("Press Ctrl+C to exit.")
print("--------------------------------------------------")

try:
    if pir:
        pause()
    else:
        # If no physical sensor, simulate triggers in a loop
        while True:
            time.sleep(10)
            print("\n[Simulation] Mimicking sensor trigger...")
            on_motion()
            
except KeyboardInterrupt:
    print("\nExiting program...")
