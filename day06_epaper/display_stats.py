import time
import sys
from PIL import Image, ImageDraw, ImageFont

# Try imports for e-Paper, NeoPixels, and DHT11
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

try:
    import adafruit_dht
    dht_device = adafruit_dht.DHT11(board.D4)
    DHT_AVAILABLE = True
except (ImportError, OSError):
    DHT_AVAILABLE = False

# Setup Mock classes
class MockEPD:
    width = 128
    height = 296
    def init(self): pass
    def Clear(self, color): pass
    def display(self, image):
        image.save("epaper_output.png")
        print("💾 [Mock Display] Screen updated (saved to 'epaper_output.png')")
    def sleep(self): pass

NUM_PIXELS = 8
class MockNeoPixel:
    def __init__(self):
        self.pixels = [(0, 0, 0)] * NUM_PIXELS
    def __setitem__(self, index, val):
        self.pixels[index] = val
    def show(self):
        colors = [f"({r},{g},{b})" for r, g, b in self.pixels]
        print(f"Mock Ring: {' -> '.join(colors)}", end="\r")
        sys.stdout.flush()

# Initialize devices
epd = epd2in9.EPD() if EPAPER_AVAILABLE else MockEPD()
pixels = neopixel.NeoPixel(board.D18, NUM_PIXELS, brightness=0.2, auto_write=False) if NEOPIXEL_AVAILABLE else MockNeoPixel()

width, height = epd.height, epd.width

def update_neopixels(temp_c):
    min_temp = 16.0
    max_temp = 30.0
    temp_c = max(min_temp, min(max_temp, temp_c))
    
    ratio = (temp_c - min_temp) / (max_temp - min_temp)
    num_lit = int(round(ratio * 7)) + 1
    
    if temp_c < 18.0:
        color = (0, 0, 255)       # Blue
    elif temp_c < 21.0:
        color = (0, 255, 255)     # Cyan
    elif temp_c < 24.0:
        color = (0, 255, 0)       # Green
    elif temp_c < 27.0:
        color = (255, 255, 0)     # Yellow
    else:
        color = (255, 0, 0)       # Red
        
    for i in range(NUM_PIXELS):
        pixels[i] = (0, 0, 0)
    for i in range(num_lit):
        pixels[i] = color
    pixels.show()

def draw_epaper_dashboard(temp_c, humidity):
    epd.init()
    image = Image.new('1', (width, height), 255)
    draw = ImageDraw.Draw(image)
    
    try:
        font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
        font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
    except IOError:
        font_large = ImageFont.load_default()
        font_small = ImageFont.load_default()

    # Draw header bar
    draw.rectangle((0, 0, width, 24), fill=0)
    draw.text((10, 4), "🎄 PiMas IoT Companion", font=font_small, fill=255)

    # Draw readings
    draw.text((20, 35), f"Temp: {temp_c:.1f}°C ({temp_c * 9/5 + 32:.1f}°F)", font=font_large, fill=0)
    draw.text((20, 65), f"Humidity: {humidity:.1f}%", font=font_large, fill=0)
    draw.text((20, 95), "Status: Dashboard Active", font=font_small, fill=0)

    draw.line((0, 115, width, 115), fill=0)
    
    if EPAPER_AVAILABLE:
        epd.display(epd.getbuffer(image))
    else:
        epd.display(image)
    epd.sleep()

print("--------------------------------------------------")
print("🎄 Day 6: e-Paper Climate Dashboard with NeoPixels")
print("Press Ctrl+C to exit.")
print("--------------------------------------------------")

# Simulated sensor values
sim_temp = 21.0
sim_humid = 50.0

try:
    while True:
        # Get sensor data
        if DHT_AVAILABLE:
            try:
                temp = dht_device.temperature
                humid = dht_device.humidity
            except RuntimeError:
                time.sleep(2.0)
                continue
        else:
            temp = sim_temp
            humid = sim_humid
            
        if temp is not None and humid is not None:
            print(f"\n[Updating] Temp: {temp:.1f}°C | Humidity: {humid:.1f}%")
            # Update physical indicators
            update_neopixels(temp)
            draw_epaper_dashboard(temp, humid)
            
        # Limit updates to every 10 seconds to keep e-paper display stable
        time.sleep(10.0)

except KeyboardInterrupt:
    print("\n\nCleaning up outputs...")
    for i in range(NUM_PIXELS):
        pixels[i] = (0, 0, 0)
    pixels.show()
    if DHT_AVAILABLE:
        dht_device.exit()
