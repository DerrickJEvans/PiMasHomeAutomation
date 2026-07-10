import time
from gpiozero import LED, Button, TonalBuzzer, LightSensor
from PIL import Image, ImageDraw, ImageFont

# Initialize components
# LED on GPIO 16, Button on GPIO 27, Buzzer on GPIO 22, LightSensor on GPIO 23
led = LED(16)
button = Button(27, pull_up=True, bounce_time=0.05)
buzzer = TonalBuzzer(22)
# LightSensor on GPIO 23 handles capacitor charging cycles
light_sensor = LightSensor(23)

# Try importing the Waveshare e-Paper driver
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
        image.save("theme_output.png")
        print("💾 [Mock Display] Screen updated (saved to 'theme_output.png')")
    def sleep(self): pass

# Setup Display
epd = epd2in9.EPD() if EPAPER_AVAILABLE else MockEPD()
width, height = epd.height, epd.width

def update_display(dark_mode=False):
    epd.init()
    
    # Theme configuration
    # In dark mode: background is black (0), foreground is white (255)
    # In light mode: background is white (255), foreground is black (0)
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

    # Theme description
    theme_name = "DARK THEME" if dark_mode else "LIGHT THEME"
    draw.text((20, 40), f"Active Theme: {theme_name}", font=font_large, fill=fg_color)
    
    # Read LDR value (0.0 to 1.0)
    light_val = light_sensor.value
    draw.text((20, 70), f"Room Light Level: {light_val:.2f}", font=font_small, fill=fg_color)
    draw.text((20, 90), "Auto-adjusting theme based on ambient light.", font=font_small, fill=fg_color)
    
    draw.line((0, 115, width, 115), fill=fg_color)

    if EPAPER_AVAILABLE:
        epd.display(epd.getbuffer(image))
    else:
        epd.display(image)
    epd.sleep()

print("--------------------------------------------------")
print("🎄 12 Days of PiMas - Day 7: Ambient UI Styling")
print("Adjusting screen colors dynamically using LDR values.")
print("Press Ctrl+C to exit.")
print("--------------------------------------------------")

# Track mode to avoid drawing unless it changes
current_dark_mode = None

try:
    while True:
        # Read normal value (0.0 = dark, 1.0 = bright)
        light_value = light_sensor.value
        print(f"LDR Reading: {light_value:.3f}")
        
        # Threshold: if value is below 0.35, switch to dark mode
        dark_mode_target = light_value < 0.35
        
        if dark_mode_target != current_dark_mode:
            current_dark_mode = dark_mode_target
            theme_str = "DARK" if current_dark_mode else "LIGHT"
            print(f"💡 Light level crossed threshold! Switching to {theme_str} mode.")
            update_display(dark_mode=current_dark_mode)
            
        time.sleep(3.0)  # Check sensor every 3 seconds

except KeyboardInterrupt:
    print("\nExiting program...")
