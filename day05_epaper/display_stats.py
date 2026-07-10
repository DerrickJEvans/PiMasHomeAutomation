import sys
import os
import time
from PIL import Image, ImageDraw, ImageFont

# Try importing the Waveshare e-Paper driver
# If not available (e.g. testing on PC), use a mock class that saves display output as a PNG file.
try:
    from waveshare_epd import epd2in9
    EPAPER_AVAILABLE = True
except (ImportError, OSError):
    EPAPER_AVAILABLE = False
    print("--------------------------------------------------")
    print("⚠️  Waveshare e-Paper library not found / SPI disabled.")
    print("Running in MOCK MODE: Output will be saved as 'epaper_output.png'.")
    print("--------------------------------------------------")

class MockEPD:
    width = 128
    height = 296
    def init(self):
        pass
    def Clear(self, color):
        pass
    def display(self, image):
        # Save image to disk so the student can preview it
        image.save("epaper_output.png")
        print("💾 Mock e-Paper: Updated display (saved to 'epaper_output.png')")
    def sleep(self):
        pass

# Initialize display
if EPAPER_AVAILABLE:
    epd = epd2in9.EPD()
    epd.init()
    epd.Clear(0xFF)  # Clear screen (0xFF is white)
else:
    epd = MockEPD()

# Define screen dimensions
# Waveshare 2.9" e-Paper is 128x296 pixels (usually rotated to landscape 296x128)
width = epd.height  # 296
height = epd.width  # 128

# Create a blank image for drawing (1-bit pixels, black and white)
image = Image.new('1', (width, height), 255)  # 255 = White
draw = ImageDraw.Draw(image)

# Use default font or load standard Raspberry Pi DejaVu font if available
try:
    font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
except IOError:
    font_large = ImageFont.load_default()
    font_small = ImageFont.load_default()

print("Rendering Day 5 Dashboard...")

# 1. Draw header black bar
draw.rectangle((0, 0, width, 24), fill=0)  # 0 = Black
draw.text((10, 4), "🎄 PiMas IoT Companion", font=font_small, fill=255)  # 255 = White text

# 2. Draw content (simulating climate readings)
draw.text((15, 35), "Temp: 21.5°C (70.7°F)", font=font_large, fill=0)
draw.text((15, 65), "Humidity: 45.2%", font=font_large, fill=0)

# 3. Draw a state status string
draw.text((15, 95), "Status: System Active", font=font_small, fill=0)

# 4. Draw a decorative bottom border line
draw.line((0, 115, width, 115), fill=0)

# Push the image buffer to the e-paper display
if EPAPER_AVAILABLE:
    epd.display(epd.getbuffer(image))
else:
    epd.display(image)

# Put screen to sleep to prevent burn-in (keeps static image shown!)
print("Display updated. Putting screen to sleep...")
epd.sleep()
