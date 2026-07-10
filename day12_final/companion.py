import os
import sys
import time
import threading
import requests
from flask import Flask, render_template, redirect, url_for
from gpiozero import LED, Button, TonalBuzzer, LightSensor, Servo, MotionSensor
from gpiozero.tones import Tone
from PIL import Image, ImageDraw, ImageFont

# --------------------------------------------------
# CONFIGURATION & ENVIRONMENT VARIABLES
# --------------------------------------------------
API_KEY = os.environ.get("API_KEY")
CITY = os.environ.get("CITY", "London")
DISCORD_WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL")

# --------------------------------------------------
# THREAD-SAFE SHARED SYSTEM STATE
# --------------------------------------------------
class SystemState:
    def __init__(self):
        self.lock = threading.Lock()
        self.temp_in = 22.0
        self.humidity_in = 45.0
        self.temp_out = 15.0
        self.humidity_out = 60.0
        self.weather_desc = "Pending Fetch"
        self.system_armed = True
        self.alarm_active = False
        self.light_level = 0.5
        self.dark_mode = False
        self.led_active = False

state = SystemState()

# --------------------------------------------------
# HARDWARE SETUP WITH MOCK FALLBACKS
# --------------------------------------------------
# Try importing Waveshare e-Paper driver
try:
    from waveshare_epd import epd2in9
    EPAPER_AVAILABLE = True
except (ImportError, OSError):
    EPAPER_AVAILABLE = False

class MockEPD:
    width = 128
    height = 296
    def init(self): pass
    def Clear(self, color): pass
    def display(self, image):
        image.save("companion_dashboard.png")
    def sleep(self): pass

epd = epd2in9.EPD() if EPAPER_AVAILABLE else MockEPD()
width, height = epd.height, epd.width

# Setup standard GPIO components
try:
    led = LED(16)
    button = Button(27, pull_up=True, bounce_time=0.05)
    buzzer = TonalBuzzer(22)
    light_sensor = LightSensor(23)
    servo = Servo(12, min_pulse_width=0.001, max_pulse_width=0.002)
    pir = MotionSensor(5)
    HARDWARE_OK = True
except Exception as e:
    print(f"⚠️ Physical hardware error: {e}. Running in MOCK MODE.")
    HARDWARE_OK = False
    
    # Mock classes
    class MockLED:
        is_active = False
        def on(self): self.is_active = True
        def off(self): self.is_active = False
        def toggle(self): self.is_active = not self.is_active
    class MockBuzzer:
        def play(self, tone): pass
        def stop(self): pass
    class MockLightSensor:
        value = 0.6
    class MockServo:
        value = None
    class MockMotionSensor:
        when_motion = None

    led = MockLED()
    button = None  # Handled programmatically
    buzzer = MockBuzzer()
    light_sensor = MockLightSensor()
    servo = MockServo()
    pir = MockMotionSensor()

# Try importing board/dht for DHT11
try:
    import board
    import adafruit_dht
    dht_device = adafruit_dht.DHT11(board.D4)
    DHT_AVAILABLE = True
except (ImportError, OSError):
    DHT_AVAILABLE = False
    print("⚠️ DHT11 Python library not found. Simulating climate data.")

# --------------------------------------------------
# BACKGROUND TASK 1: LOCAL FLASK SERVER
# --------------------------------------------------
server_app = Flask(__name__)

@server_app.route('/')
def home():
    with state.lock:
        return render_template('index.html',
                               temp_in=state.temp_in,
                               humid_in=state.humidity_in,
                               temp_out=state.temp_out,
                               humid_out=state.humidity_out,
                               weather_desc=state.weather_desc,
                               armed=state.system_armed,
                               alarm=state.alarm_active,
                               led_state="ON" if led.is_active else "OFF")

@server_app.route('/toggle_led')
def toggle_led():
    led.toggle()
    with state.lock:
        state.led_active = led.is_active
    return redirect(url_for('home'))

@server_app.route('/toggle_arm')
def toggle_arm():
    with state.lock:
        state.system_armed = not state.system_armed
        state.alarm_active = False
        armed_state = state.system_armed
    
    trigger_arm_chime(armed_state)
    return redirect(url_for('home'))

@server_app.route('/silence')
def silence():
    with state.lock:
        state.alarm_active = False
    return redirect(url_for('home'))

def run_flask_server():
    server_app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)

# --------------------------------------------------
# BACKGROUND TASK 2: CLIMATE SENSOR THREAD
# --------------------------------------------------
def climate_sensor_loop():
    """
    Reads the DHT11 sensor periodically and saves stats to shared state.
    """
    global DHT_AVAILABLE
    while True:
        if DHT_AVAILABLE:
            try:
                temp = dht_device.temperature
                humid = dht_device.humidity
                if temp is not None and humid is not None:
                    with state.lock:
                        state.temp_in = temp
                        state.humidity_in = humid
            except RuntimeError:
                # DHT sensors fail reading frequently; ignore and retry
                pass
        else:
            # Simulate a slow drift in temperature/humidity
            import random
            with state.lock:
                state.temp_in += random.uniform(-0.1, 0.1)
                state.humidity_in += random.uniform(-0.2, 0.2)
                state.temp_in = max(16.0, min(28.0, state.temp_in))
                state.humidity_in = max(35.0, min(65.0, state.humidity_in))
                
        time.sleep(3.0)

# --------------------------------------------------
# BACKGROUND TASK 3: WEATHER API FETCH THREAD
# --------------------------------------------------
def weather_api_loop():
    """
    Queries OpenWeatherMap API once every 10 minutes (600 seconds) to avoid rate limits.
    """
    while True:
        if API_KEY:
            url = f"https://api.openweathermap.org/data/2.5/weather?q={CITY}&appid={API_KEY}&units=metric"
            try:
                response = requests.get(url, timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    temp = data["main"]["temp"]
                    humid = data["main"]["humidity"]
                    desc = data["weather"][0]["description"].title()
                    with state.lock:
                        state.temp_out = temp
                        state.humidity_out = humid
                        state.weather_desc = desc
                    print(f"🌦️ API Update: {CITY} weather is {temp}°C, {desc}")
            except Exception as e:
                print(f"⚠️ Weather API fetch failed: {e}")
        else:
            # Demo values
            with state.lock:
                state.weather_desc = "Scattered Clouds (Demo)"
                
        time.sleep(600.0)

# --------------------------------------------------
# SYSTEM ACTIONS (NOTIFICATIONS, ALARMS, & CHIMES)
# --------------------------------------------------
def send_discord_alert():
    if not DISCORD_WEBHOOK_URL:
        print("📡 [Discord Sim] Alert: Motion detected in room!")
        return
        
    payload = {
        "username": "PiMas Security Bot",
        "content": f"🚨 **Intruder Alert!** Motion has been detected in the room at {CITY}. Live temperature is {state.temp_in:.1f}°C."
    }
    try:
        requests.post(DISCORD_WEBHOOK_URL, json=payload, timeout=5)
    except Exception as e:
        print(f"Failed to send webhook notification: {e}")

def trigger_arm_chime(armed):
    try:
        if armed:
            buzzer.play(Tone('C6'))
            time.sleep(0.1)
            buzzer.play(Tone('E6'))
            time.sleep(0.1)
        else:
            buzzer.play(Tone('E6'))
            time.sleep(0.1)
            buzzer.play(Tone('C6'))
            time.sleep(0.1)
        buzzer.stop()
    except Exception:
        pass

# Trigger alarm on motion interrupt
def on_motion_detected():
    with state.lock:
        is_armed = state.system_armed
        is_alarm_active = state.alarm_active
        
    if is_armed and not is_alarm_active:
        with state.lock:
            state.alarm_active = True
        print("🚨 Intruder Alert! Sounding local alarm...")
        
        # 1. Send push alert
        threading.Thread(target=send_discord_alert).start()
        
        # 2. Cycle alarm hardware in a separate thread so it doesn't block GUI
        threading.Thread(target=alarm_sound_loop).start()

def alarm_sound_loop():
    while True:
        with state.lock:
            active = state.alarm_active
        if not active:
            break
            
        led.on()
        try:
            buzzer.play(Tone('A5'))
        except Exception: pass
        time.sleep(0.2)
        
        led.off()
        try:
            buzzer.play(Tone('F5'))
        except Exception: pass
        time.sleep(0.2)
        
    try:
        buzzer.stop()
    except Exception: pass

# Physical Button Callback
def on_button_pressed():
    with state.lock:
        is_alarm = state.alarm_active
        is_armed = state.system_armed
        
    if is_alarm:
        # Silence alarm
        with state.lock:
            state.alarm_active = False
        print("Alarm silenced via button.")
    else:
        # Toggle Armed State
        with state.lock:
            state.system_armed = not state.system_armed
            current_armed = state.system_armed
        trigger_arm_chime(current_armed)
        print(f"System state toggled via button: Armed={current_armed}")

# --------------------------------------------------
# DISPLAY REDRAWING FUNCTION
# --------------------------------------------------
def draw_dashboard(dark_mode, temp_in, humid_in, temp_out, humid_out, desc, armed, alarm):
    epd.init()
    bg_color = 0 if dark_mode else 255
    fg_color = 255 if dark_mode else 0
    
    image = Image.new('1', (width, height), bg_color)
    draw = ImageDraw.Draw(image)
    
    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
        font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
        font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    except IOError:
        font_title = ImageFont.load_default()
        font_large = ImageFont.load_default()
        font_small = ImageFont.load_default()

    # Draw Title Bar
    draw.rectangle((0, 0, width, 22), fill=fg_color)
    status_str = "ALARM ACTIVE!" if alarm else ("ARMED" if armed else "DISARMED")
    draw.text((10, 3), f"🎄 PiMas Smart Hub | {status_str}", font=font_title, fill=bg_color)

    if alarm:
        # Emergency intruder layout
        draw.text((30, 45), "⚠️ SECURITY ALARM TRIPPED!", font=font_large, fill=fg_color)
        draw.text((30, 75), "Check your mobile app to silence.", font=font_small, fill=fg_color)
    else:
        # Left Panel: Inside Climate
        draw.rectangle((5, 27, 142, 110), outline=fg_color, fill=bg_color)
        draw.text((10, 32), "INDOORS (DHT11)", font=font_small, fill=fg_color)
        draw.text((10, 52), f"Temp: {temp_in:.1f}°C", font=font_large, fill=fg_color)
        draw.text((10, 78), f"Humid: {humid_in:.1f}%", font=font_large, fill=fg_color)

        # Right Panel: Outside Weather
        draw.rectangle((152, 27, 290, 110), outline=fg_color, fill=bg_color)
        draw.text((157, 32), f"OUTDOORS ({CITY})", font=font_small, fill=fg_color)
        draw.text((157, 52), f"Temp: {temp_out:.1f}°C", font=font_large, fill=fg_color)
        draw.text((157, 78), f"Humid: {humid_out:.1f}%", font=font_large, fill=fg_color)

    # Bottom status line
    draw.line((0, 115, width, 115), fill=fg_color)
    draw.text((10, 116), f"Outside condition: {desc}", font=font_small, fill=fg_color)

    if EPAPER_AVAILABLE:
        epd.display(epd.getbuffer(image))
    else:
        epd.display(image)
    epd.sleep()

# --------------------------------------------------
# MAIN COORDINATOR LOOP
# --------------------------------------------------
def main():
    print("--------------------------------------------------")
    print("🎄 Starting Day 12: Integrated IoT Companion 🎄")
    print("Press Ctrl+C to exit.")
    print("--------------------------------------------------")

    # Connect hardware interrupts
    if HARDWARE_OK:
        button.when_pressed = on_button_pressed
        pir.when_motion = on_motion_detected

    # Launch background threads
    threading.Thread(target=run_flask_server, daemon=True).start()
    threading.Thread(target=climate_sensor_loop, daemon=True).start()
    threading.Thread(target=weather_api_loop, daemon=True).start()

    # Track display state to avoid redundant refreshes (e-paper can wear out)
    prev_state = None

    # Map function for Servo physical pointer
    def set_servo_temp(temp):
        min_t, max_t = 15.0, 30.0
        val = max(min_t, min(max_t, temp))
        ratio = (val - min_t) / (max_t - min_t)
        # -1.0 is left (cold), 1.0 is right (hot)
        servo_pos = -1.0 + (ratio * 2.0)
        try:
            servo.value = servo_pos
        except Exception: pass

    try:
        while True:
            # 1. Read light sensor and estimate ambient lighting
            # In gpiozero, LightSensor return value is 0 (dark) to 1 (bright)
            light_val = light_sensor.value
            dark_mode_target = light_val < 0.35
            
            with state.lock:
                state.light_level = light_val
                state.dark_mode = dark_mode_target
                
                # Fetch variables for UI rendering
                cur_temp_in = state.temp_in
                cur_humid_in = state.humidity_in
                cur_temp_out = state.temp_out
                cur_humid_out = state.humidity_out
                cur_desc = state.weather_desc
                cur_armed = state.system_armed
                cur_alarm = state.alarm_active

            # Update physical servo pointer
            set_servo_temp(cur_temp_in)

            # Compare current state with previous to check if screen redraw is required
            current_gui_state = (dark_mode_target, round(cur_temp_in, 1), round(cur_humid_in, 0),
                                 round(cur_temp_out, 1), cur_armed, cur_alarm)
            
            if current_gui_state != prev_state:
                print(f"🔄 Updating Display Dashboard: Mode={'DARK' if dark_mode_target else 'LIGHT'} | Armed={cur_armed} | Alarm={cur_alarm}")
                draw_dashboard(dark_mode_target, cur_temp_in, cur_humid_in, 
                               cur_temp_out, cur_humid_out, cur_desc, 
                               cur_armed, cur_alarm)
                prev_state = current_gui_state

            # If not in hardware mode, simulate occasional motion events for testing
            if not HARDWARE_OK:
                # Every now and then, trigger a simulated motion if armed
                import random
                if cur_armed and not cur_alarm and random.random() < 0.05:
                    print("\n[Simulation] Tripping security sensor...")
                    on_motion_detected()

            # Main loop tick rate (e-paper shouldn't refresh faster than every 3-5 seconds anyway)
            time.sleep(5.0)

    except KeyboardInterrupt:
        print("\nStopping smart companion, cleaning up...")
        try:
            servo.value = None # Detach servo
            epd.init()
            epd.Clear(0xFF) # Clear e-paper screen
            epd.sleep()
        except Exception: pass
        sys.exit(0)

if __name__ == '__main__':
    main()
