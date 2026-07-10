import os
import sys
import time
import threading
import requests
from flask import Flask, render_template, redirect, url_for, request, jsonify
from gpiozero import LED, Button, TonalBuzzer, LightSensor, Servo, MotionSensor
from gpiozero.tones import Tone
from PIL import Image, ImageDraw, ImageFont

# --------------------------------------------------
# CONFIGURATION & CREDENTIALS
# --------------------------------------------------
API_KEY = os.environ.get("API_KEY")
CITY = os.environ.get("CITY", "London")
DISCORD_WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL")

# --------------------------------------------------
# SHARED SYSTEM STATE
# --------------------------------------------------
class SystemState:
    def __init__(self):
        self.lock = threading.Lock()
        self.temp_in = 22.2
        self.humidity_in = 45.0
        self.temp_out = 14.5
        self.humidity_out = 65.0
        self.weather_desc = "Fetch Pending"
        self.system_armed = True
        self.alarm_active = False
        self.light_level = 0.5
        self.dark_mode = False
        self.led_active = False
        
        # NeoPixel mode priority states
        self.pixel_mode = "climate" # "climate" or "custom"
        self.custom_color = (0, 150, 200) # Default custom color

state = SystemState()

# --------------------------------------------------
# HARDWARE INITIALIZATION & FALLBACKS
# --------------------------------------------------
try:
    from waveshare_epd import epd2in9
    EPAPER_AVAILABLE = True
except (ImportError, OSError):
    EPAPER_AVAILABLE = False

try:
    import board
    import neopixel
    NEOPIXEL_AVAILABLE = True
except (ImportError, OSError):
    NEOPIXEL_AVAILABLE = False

class MockEPD:
    width = 128
    height = 296
    def init(self): pass
    def Clear(self, color): pass
    def display(self, image):
        image.save("companion_dashboard.png")
    def sleep(self): pass

NUM_PIXELS = 8
class MockNeoPixel:
    def __init__(self):
        self.pixels = [(0, 0, 0)] * NUM_PIXELS
    def __setitem__(self, index, val):
        self.pixels[index] = val
    def show(self): pass

epd = epd2in9.EPD() if EPAPER_AVAILABLE else MockEPD()
pixels = neopixel.NeoPixel(board.D18, NUM_PIXELS, brightness=0.2, auto_write=False) if NEOPIXEL_AVAILABLE else MockNeoPixel()
width, height = epd.height, epd.width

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
    button = None
    buzzer = MockBuzzer()
    light_sensor = MockLightSensor()
    servo = MockServo()
    pir = MockMotionSensor()

try:
    import board
    import adafruit_dht
    dht_device = adafruit_dht.DHT11(board.D4)
    DHT_AVAILABLE = True
except (ImportError, OSError):
    DHT_AVAILABLE = False

# --------------------------------------------------
# BACKGROUND TASK 1: FLASK WEB SERVER
# --------------------------------------------------
server_app = Flask(__name__)

@server_app.route('/')
def home():
    with state.lock:
        color_hex = f"{state.custom_color[0]:02x}{state.custom_color[1]:02x}{state.custom_color[2]:02x}"
        return render_template('index.html',
                               temp_in=state.temp_in,
                               humid_in=state.humidity_in,
                               temp_out=state.temp_out,
                               humid_out=state.humidity_out,
                               weather_desc=state.weather_desc,
                               armed=state.system_armed,
                               alarm=state.alarm_active,
                               led_state="ON" if led.is_active else "OFF",
                               pixel_mode=state.pixel_mode,
                               color_hex=color_hex)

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
        state.alarm_active = False # Arming/disarming silences active alarm
        armed = state.system_armed
    trigger_arm_chime(armed)
    return redirect(url_for('home'))

@server_app.route('/silence')
def silence():
    with state.lock:
        state.alarm_active = False
    return redirect(url_for('home'))

@server_app.route('/set_color')
def set_color():
    hex_code = request.args.get('hex', '000000').replace('#', '')
    try:
        r = int(hex_code[0:2], 16)
        g = int(hex_code[2:4], 16)
        b = int(hex_code[4:6], 16)
    except ValueError:
        r, g, b = 0, 0, 0
    with state.lock:
        state.pixel_mode = "custom"
        state.custom_color = (r, g, b)
    return jsonify(status="success")

@server_app.route('/reset_pixels')
def reset_pixels():
    with state.lock:
        state.pixel_mode = "climate"
    return redirect(url_for('home'))

@server_app.route('/buzz')
def buzz():
    try:
        buzzer.play(Tone('C6'))
        time.sleep(0.2)
        buzzer.stop()
    except Exception: pass
    return redirect(url_for('home'))

def run_flask_server():
    server_app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)

# --------------------------------------------------
# BACKGROUND TASK 2: CLIMATE SENSOR LOOP
# --------------------------------------------------
def climate_sensor_loop():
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
                pass
        else:
            import random
            with state.lock:
                state.temp_in += random.uniform(-0.15, 0.15)
                state.humidity_in += random.uniform(-0.3, 0.3)
                state.temp_in = max(16.0, min(30.0, state.temp_in))
                state.humidity_in = max(30.0, min(70.0, state.humidity_in))
        time.sleep(4.0)

# --------------------------------------------------
# BACKGROUND TASK 3: WEATHER API CLIENT
# --------------------------------------------------
def weather_api_loop():
    while True:
        if API_KEY:
            url = f"https://api.openweathermap.org/data/2.5/weather?q={CITY}&appid={API_KEY}&units=metric"
            try:
                response = requests.get(url, timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    temp = data["main"]["temp"]
                    humid = data["main"]["humidity"]
                    desc = data["weather"][0]["main"]
                    with state.lock:
                        state.temp_out = temp
                        state.humidity_out = humid
                        state.weather_desc = desc
            except Exception as e:
                print(f"Weather API error: {e}")
        else:
            with state.lock:
                state.weather_desc = "Clear (Demo)"
        time.sleep(600.0) # Check every 10 minutes

# --------------------------------------------------
# SIREN SOUND LOOP THREAD
# --------------------------------------------------
def alarm_sound_loop():
    while True:
        with state.lock:
            active = state.alarm_active
        if not active:
            break
        led.on()
        try: buzzer.play(Tone('A5'))
        except Exception: pass
        time.sleep(0.2)
        
        led.off()
        try: buzzer.play(Tone('F5'))
        except Exception: pass
        time.sleep(0.2)
        
    try: buzzer.stop()
    except Exception: pass

# --------------------------------------------------
# ACTION HANDLERS
# --------------------------------------------------
def send_discord_webhook():
    if not DISCORD_WEBHOOK_URL:
        print("📡 [Discord Sim] Push Alert: Motion detected in armed room!")
        return
    payload = {
        "content": f"🚨 **PiMas Security Alert**: Intruder motion detected in room! Current temperature inside is {state.temp_in:.1f}°C."
    }
    try:
        requests.post(DISCORD_WEBHOOK_URL, json=payload, timeout=5)
    except Exception as e:
        print(f"Webhook error: {e}")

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
    except Exception: pass

def on_motion_detected():
    with state.lock:
        armed = state.system_armed
        alarm = state.alarm_active
    if armed and not alarm:
        with state.lock:
            state.alarm_active = True
        print("\n🚨 Motion detected! Sounding alarm siren...")
        threading.Thread(target=send_discord_webhook, daemon=True).start()
        threading.Thread(target=alarm_sound_loop, daemon=True).start()

def on_button_pressed():
    with state.lock:
        alarm = state.alarm_active
        armed = state.system_armed
    if alarm:
        with state.lock:
            state.alarm_active = False
    else:
        with state.lock:
            state.system_armed = not state.system_armed
            armed_now = state.system_armed
        trigger_arm_chime(armed_now)

# --------------------------------------------------
# DASHBOARD DRAWING
# --------------------------------------------------
def draw_dashboard(dark_mode, temp_in, humid_in, temp_out, humid_out, desc, armed, alarm):
    epd.init()
    bg = 0 if dark_mode else 255
    fg = 255 if dark_mode else 0
    image = Image.new('1', (width, height), bg)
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
    draw.rectangle((0, 0, width, 22), fill=fg)
    status_str = "ALARM ACTIVE!" if alarm else ("ARMED" if armed else "DISARMED")
    draw.text((10, 3), f"🎄 PiMas Smart Hub | {status_str}", font=font_title, fill=bg)

    if alarm:
        draw.text((30, 45), "⚠️ SECURITY ALARM TRIPPED!", font=font_large, fill=fg)
        draw.text((30, 75), "Press button or check app to silence.", font=font_small, fill=fg)
    else:
        # Left Panel: Inside Climate
        draw.rectangle((5, 27, 142, 110), outline=fg, fill=bg)
        draw.text((10, 32), "INDOORS (DHT11)", font=font_small, fill=fg)
        draw.text((10, 52), f"Temp: {temp_in:.1f}°C", font=font_large, fill=fg)
        draw.text((10, 78), f"Humid: {humid_in:.0f}%", font=font_large, fill=fg)

        # Right Panel: Outside Weather
        draw.rectangle((152, 27, 290, 110), outline=fg, fill=bg)
        draw.text((157, 32), f"OUTDOORS ({CITY})", font=font_small, fill=fg)
        draw.text((157, 52), f"Temp: {temp_out:.1f}°C", font=font_large, fill=fg)
        draw.text((157, 78), f"Humid: {humid_out:.0f}%", font=font_large, fill=fg)

    draw.line((0, 115, width, 115), fill=fg)
    draw.text((10, 116), f"Outside condition: {desc}", font=font_small, fill=fg)

    if EPAPER_AVAILABLE:
        epd.display(epd.getbuffer(image))
    else:
        epd.display(image)
    epd.sleep()

# --------------------------------------------------
# MAIN COORDINATOR LOOP & PRIORITY LIGHT ENGINE
# --------------------------------------------------
def main():
    print("--------------------------------------------------")
    print("🎄 Day 12: Integrated IoT Smart Companion 🎄")
    print("Starting priority light and display engine...")
    print("--------------------------------------------------")

    if HARDWARE_OK:
        button.when_pressed = on_button_pressed
        pir.when_motion = on_motion_detected

    # Start threads
    threading.Thread(target=run_flask_server, daemon=True).start()
    threading.Thread(target=climate_sensor_loop, daemon=True).start()
    threading.Thread(target=weather_api_loop, daemon=True).start()

    prev_gui_state = None
    police_offset = 0

    def update_servo_gauge(temp):
        min_t, max_t = 15.0, 30.0
        val = max(min_t, min(max_t, temp))
        ratio = (val - min_t) / (max_t - min_t)
        try:
            servo.value = -1.0 + (ratio * 2.0)
        except Exception: pass

    try:
        while True:
            # 1. Read Light Sensor
            light_val = light_sensor.value
            dark_mode_target = light_val < 0.35
            
            with state.lock:
                state.light_level = light_val
                state.dark_mode = dark_mode_target
                
                # Fetch state variables for decision logic
                cur_temp_in = state.temp_in
                cur_humid_in = state.humidity_in
                cur_temp_out = state.temp_out
                cur_humid_out = state.humidity_out
                cur_desc = state.weather_desc
                cur_armed = state.system_armed
                cur_alarm = state.alarm_active
                cur_pixel_mode = state.pixel_mode
                cur_custom_color = state.custom_color

            # 2. Update physical servo dial position
            update_servo_gauge(cur_temp_in)

            # 3. NEOPIXEL PRIORITY LIGHT ENGINE
            if cur_alarm:
                # Priority 1: Alarm Active (spinning red/blue siren)
                for i in range(NUM_PIXELS):
                    if (i + police_offset) % NUM_PIXELS < NUM_PIXELS // 2:
                        pixels[i] = (255, 0, 0)
                    else:
                        pixels[i] = (0, 0, 255)
                pixels.show()
                police_offset = (police_offset + 1) % NUM_PIXELS
                
            elif dark_mode_target:
                # Priority 2: Dark Mode Nightlight (warm orange glow halo)
                for i in range(NUM_PIXELS):
                    pixels[i] = (120, 45, 0)
                pixels.show()
                
            elif cur_pixel_mode == "custom":
                # Priority 3: Custom Web-controlled color
                for i in range(NUM_PIXELS):
                    pixels[i] = cur_custom_color
                pixels.show()
                
            else:
                # Priority 4: Climate Thermometer Dial (lit pixels count = temp, color = comfort)
                # Map 16C-30C to 1-8 pixels
                min_t, max_t = 16.0, 30.0
                ratio = (max(min_t, min(max_t, cur_temp_in)) - min_t) / (max_t - min_t)
                num_lit = int(round(ratio * 7)) + 1
                
                if cur_temp_in < 18.0: c = (0, 0, 255)
                elif cur_temp_in < 21.0: c = (0, 255, 255)
                elif cur_temp_in < 24.0: c = (0, 255, 0)
                elif cur_temp_in < 27.0: c = (255, 255, 0)
                else: c = (255, 0, 0)
                
                for i in range(NUM_PIXELS):
                    pixels[i] = (0, 0, 0)
                for i in range(num_lit):
                    pixels[i] = c
                pixels.show()

            # 4. Update e-Paper dashboard only when UI variables change to prevent wear
            gui_state = (dark_mode_target, round(cur_temp_in, 1), round(cur_humid_in, 0),
                         round(cur_temp_out, 1), cur_armed, cur_alarm)
                         
            if gui_state != prev_gui_state:
                print(f"🔄 GUI Screen Update: Theme={'DARK' if dark_mode_target else 'LIGHT'} | Temp={cur_temp_in:.1f}°C")
                draw_dashboard(dark_mode_target, cur_temp_in, cur_humid_in,
                               cur_temp_out, cur_humid_out, cur_desc,
                               cur_armed, cur_alarm)
                prev_gui_state = gui_state

            # Mock simulation loops for testing on PC
            if not HARDWARE_OK:
                import random
                if cur_armed and not cur_alarm and random.random() < 0.05:
                    on_motion_detected()

            # Tick rate of state engine: 200ms allows smooth alarm animation and responsive light updates
            time.sleep(0.200)

    except KeyboardInterrupt:
        print("\nStopping Smart Home Companion...")
        try:
            servo.value = None
            for i in range(NUM_PIXELS):
                pixels[i] = (0, 0, 0)
            pixels.show()
            epd.init()
            epd.Clear(0xFF)
            epd.sleep()
        except Exception: pass
        sys.exit(0)

if __name__ == '__main__':
    main()
