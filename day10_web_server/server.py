import os
import time
from flask import Flask, render_template, redirect, url_for
from gpiozero import LED, Button, TonalBuzzer

app = Flask(__name__)

# Initialize hardware (using non-conflicting pins)
# LED on GPIO 16, Button on GPIO 27, Buzzer on GPIO 22
try:
    led = LED(16)
    buzzer = TonalBuzzer(22)
except Exception as e:
    print(f"⚠️ Physical hardware error: {e}. Running in MOCK MODE.")
    class DummyLED:
        is_active = False
        def toggle(self):
            self.is_active = not self.is_active
    class DummyBuzzer:
        def play(self, tone):
            print(f"🔊 [Mock Buzzer] Playing tone: {tone}")
        def stop(self):
            print("🔊 [Mock Buzzer] Stopped")
    led = DummyLED()
    buzzer = DummyBuzzer()

# Simulated climate variables (simulates dht11 reads)
temp_val = 21.8
humidity_val = 46.2

@app.route('/')
def home():
    led_state = "ON" if led.is_active else "OFF"
    return render_template('index.html', 
                           temp=temp_val, 
                           humidity=humidity_val, 
                           led_state=led_state)

@app.route('/toggle_led')
def toggle_led():
    led.toggle()
    print(f"Web Action: LED toggled to {'ON' if led.is_active else 'OFF'}")
    return redirect(url_for('home'))

@app.route('/buzz')
def buzz():
    print("Web Action: Playing buzzer sound...")
    try:
        from gpiozero.tones import Tone
        buzzer.play(Tone('E5'))
        time.sleep(0.3)
        buzzer.stop()
    except Exception:
        pass
    return redirect(url_for('home'))

if __name__ == '__main__':
    print("--------------------------------------------------")
    print("🎄 12 Days of PiMas - Day 10: Flask Web Server")
    print("Starting Flask server on port 5000...")
    print("Access this from your phone/browser on the same WiFi network.")
    print("--------------------------------------------------")
    
    # host='0.0.0.0' binds the server to all network adapters, 
    # making it accessible to other machines on the network.
    app.run(host='0.0.0.0', port=5000, debug=False)
