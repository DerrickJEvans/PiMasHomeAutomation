import os
import sys
import time
import requests
import threading
from PIL import Image, ImageDraw, ImageFont

# Check environment variables
API_KEY = os.environ.get("API_KEY")
CITY = os.environ.get("CITY", "London")

# Imports and mock setups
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
        image.save("weather_output.png")
    def sleep(self): pass

NUM_PIXELS = 8
class MockNeoPixel:
    def __init__(self):
        self.pixels = [(0, 0, 0)] * NUM_PIXELS
    def __setitem__(self, index, val):
        self.pixels[index] = val
    def show(self):
        colors = [f"({r},{g},{b})" for r, g, b in self.pixels]
        print(f"Mock Weather Ring: {' -> '.join(colors)}", end="\r")
        sys.stdout.flush()

epd = epd2in9.EPD() if EPAPER_AVAILABLE else MockEPD()
pixels = neopixel.NeoPixel(board.D18, NUM_PIXELS, brightness=0.2, auto_write=False) if NEOPIXEL_AVAILABLE else MockNeoPixel()
width, height = epd.height, epd.width

# Animation Control State
current_weather_type = "Clear"
animation_running = True

def get_weather():
    if not API_KEY:
        return 12.5, 78, "Clear"
    url = f"https://api.openweathermap.org/data/2.5/weather?q={CITY}&appid={API_KEY}&units=metric"
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            temp = data["main"]["temp"]
            humid = data["main"]["humidity"]
            desc = data["weather"][0]["main"] # e.g. "Clear", "Rain", "Clouds", "Snow"
            return temp, humid, desc
    except Exception as e:
        print(f"API Error: {e}")
    return None

def animate_weather_ring():
    """
    Background thread running animations matching current outdoor weather.
    """
    global current_weather_type, animation_running
    pulse_val = 0
    pulse_dir = 5
    spin_index = 0
    
    while animation_running:
        w_type = current_weather_type
        
        if w_type == "Clear":
            # Solid warm yellow
            for i in range(NUM_PIXELS):
                pixels[i] = (150, 100, 0)
            pixels.show()
            time.sleep(0.5)
            
        elif w_type == "Rain" or w_type == "Drizzle":
            # Pulse blue up and down
            pulse_val += pulse_dir
            if pulse_val >= 150 or pulse_val <= 10:
                pulse_dir *= -1
            for i in range(NUM_PIXELS):
                pixels[i] = (0, 0, pulse_val)
            pixels.show()
            time.sleep(0.05)
            
        elif w_type == "Clouds":
            # Solid dim white-gray
            for i in range(NUM_PIXELS):
                pixels[i] = (80, 80, 80)
            pixels.show()
            time.sleep(0.5)
            
        elif w_type == "Snow":
            # Spinning cyan loading circle
            for i in range(NUM_PIXELS):
                pixels[i] = (0, 0, 0)
            pixels[spin_index] = (0, 150, 150)
            pixels[(spin_index + 1) % NUM_PIXELS] = (0, 100, 100)
            pixels.show()
            spin_index = (spin_index + 1) % NUM_PIXELS
            time.sleep(0.15)
            
        else: # Night / Default
            # Solid Purple
            for i in range(NUM_PIXELS):
                pixels[i] = (40, 0, 120)
            pixels.show()
            time.sleep(0.5)

def draw_weather_dashboard(in_temp, in_hum, out_temp, out_hum, out_main):
    epd.init()
    image = Image.new('1', (width, height), 255)
    draw = ImageDraw.Draw(image)
    
    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
        font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
        font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    except IOError:
        font_title = ImageFont.load_default()
        font_large = ImageFont.load_default()
        font_small = ImageFont.load_default()

    # Title bar
    draw.rectangle((0, 0, width, 24), fill=0)
    draw.text((10, 4), f"☁️ Weather Dashboard ({CITY})", font=font_title, fill=255)

    # Local stats (mocked/simulated)
    draw.rectangle((5, 30, 142, 110), outline=0, fill=255)
    draw.text((12, 35), "INDOOR STATUS", font=font_small, fill=0)
    draw.text((12, 55), f"Temp: {in_temp:.1f}°C", font=font_large, fill=0)
    draw.text((12, 80), f"Humid: {in_hum:.0f}%", font=font_large, fill=0)

    # Cloud weather stats
    draw.rectangle((152, 30, 290, 110), outline=0, fill=255)
    draw.text((159, 35), "OUTDOOR STATUS", font=font_small, fill=0)
    draw.text((159, 55), f"Temp: {out_temp:.1f}°C", font=font_large, fill=0)
    draw.text((159, 80), f"Humid: {out_out_hum:.0f}%" if 'out_out_hum' in locals() else f"Humid: {out_hum:.0f}%", font=font_large, fill=0)

    draw.line((0, 115, width, 115), fill=0)
    draw.text((10, 116), f"Outside condition: {out_main}", font=font_small, fill=0)

    if EPAPER_AVAILABLE:
        epd.display(epd.getbuffer(image))
    else:
        epd.display(image)
    epd.sleep()

print("--------------------------------------------------")
print("🎄 Day 10: Weather API Fetch & NeoPixel Ring Visuals")
print("Press Ctrl+C to exit.")
print("--------------------------------------------------")

# Launch animation background thread
threading.Thread(target=animate_weather_ring, daemon=True).start()

try:
    if API_KEY:
        # Pull live data
        data = get_weather()
        if data:
            temp_out, humid_out, desc = data
            current_weather_type = desc
            draw_weather_dashboard(22.1, 45, temp_out, humid_out, desc)
            print(f"Weather loaded. Light Ring set to: {desc}")
            # Keep running to maintain light animations
            while True:
                time.sleep(1)
        else:
            print("Failed to pull weather API data.")
    else:
        # Cycle through animations for demonstration
        demo_modes = ["Clear", "Rain", "Clouds", "Snow", "Other"]
        for mode in demo_modes:
            current_weather_type = mode
            print(f"\n[Demo Mode] Simulating weather condition: {mode}")
            draw_weather_dashboard(22.1, 45, 14.5, 62, mode)
            time.sleep(8.0) # Show each mode for 8 seconds

except KeyboardInterrupt:
    print("\n\nStopping script...")
    animation_running = False
    time.sleep(0.5)
    for i in range(NUM_PIXELS):
        pixels[i] = (0, 0, 0)
    pixels.show()
