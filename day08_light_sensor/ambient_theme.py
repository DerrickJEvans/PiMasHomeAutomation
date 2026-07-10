import time
import sys
from gpiozero import LED, Button, TonalBuzzer, LightSensor
from PIL import Image, ImageDraw, ImageFont

# Initialize basic devices
led = LED(16)
button = Button(27, pull_up=True, bounce_time=0.05)
buzzer = TonalBuzzer(22)
# LightSensor on GPIO 23
light_sensor = LightSensor(23)

# Try imports with mock fallbacks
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
        image.save("theme_output.png")
        print("💾 [Mock Display] Screen updated (saved to 'theme_output.png')")
    def sleep(self): pass

NUM_PIXELS = 8
class MockNeoPixel:
    def __init__(self):
        self.pixels = [(0, 0, 0)] * NUM_PIXELS
    def __setitem__(self, index, val):
        self.pixels[index] = val
    def show(self):
        colors = [f"({r},{g},{b})" for r, g, b in self.pixels]
        print(f"Mock Ring nightlight: {' -> '.join(colors)}", end="\r")
        sys.stdout.flush()

epd = epd2in9.EPD() if EPAPER_AVAILABLE else MockEPD()
pixels = neopixel.NeoPixel(board.D18, NUM_PIXELS, brightness=0.2, auto_write=False) if NEOPIXEL_AVAILABLE else MockNeoPixel()

width, height = epd.height, epd.width

def update_display(dark_mode=False, light_level=0.5):
    epd.init()
    
    # UI Color Theme
    bg_color = 0 if dark_mode else 255
    fg_color = 255 if dark_mode else 0
    
    image = Image.new('1', (width, height), bg_color)
    draw = ImageDraw.Draw(image)
    
    try:
        font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
        font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
    except IOError:
        font_large = ImageFont.load_default()
        font_small = ImageFont.load_default()

    # Draw header bar
    draw.rectangle((0, 0, width, 24), fill=fg_color)
    draw.text((10, 4), "🌓 Ambient UI Dashboard", font=font_small, fill=bg_color)

    theme_name = "DARK THEME" if dark_mode else "LIGHT THEME"
    draw.text((20, 40), f"Active Theme: {theme_name}", font=font_large, fill=fg_color)
    draw.text((20, 70), f"Room Light Level: {light_level:.2f}", font=font_small, fill=fg_color)
    
    nightlight_status = "ON (Glowing Halo)" if dark_mode else "OFF"
    draw.text((20, 90), f"Auto-Nightlight: {nightlight_status}", font=font_small, fill=fg_color)
    
    draw.line((0, 115, width, 115), fill=fg_color)

    if EPAPER_AVAILABLE:
        epd.display(epd.getbuffer(image))
    else:
        epd.display(image)
    epd.sleep()

def update_nightlight(active):
    """
    Toggles the NeoPixel Ring nightlight.
    If active, glows soft warm orange (candle color). If not, turns off.
    """
    if active:
        # Warm orange nightlight
        for i in range(NUM_PIXELS):
            pixels[i] = (120, 45, 0)
    else:
        # Off
        for i in range(NUM_PIXELS):
            pixels[i] = (0, 0, 0)
    pixels.show()

print("--------------------------------------------------")
print("🎄 Day 8: Ambient Light UI & Auto-Nightlight Ring")
print("Press Ctrl+C to exit.")
print("--------------------------------------------------")

current_dark_mode = None

try:
    while True:
        # Read LDR value (0.0 = dark, 1.0 = bright)
        light_value = light_sensor.value
        print(f"LDR Reading: {light_value:.3f}")
        
        # Threshold: if value is below 0.35, we trigger dark mode and nightlight
        dark_mode_target = light_value < 0.35
        
        if dark_mode_target != current_dark_mode:
            current_dark_mode = dark_mode_target
            theme_str = "DARK" if current_dark_mode else "LIGHT"
            print(f"💡 Light level crossed threshold! Switching to {theme_str} theme.")
            update_nightlight(active=current_dark_mode)
            update_display(dark_mode=current_dark_mode, light_level=light_value)
            
        time.sleep(3.0)  # Check LDR every 3 seconds

except KeyboardInterrupt:
    print("\n\nCleaning up outputs...")
    for i in range(NUM_PIXELS):
        pixels[i] = (0, 0, 0)
    pixels.show()
