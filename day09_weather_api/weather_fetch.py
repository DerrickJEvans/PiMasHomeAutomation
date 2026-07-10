import os
import sys
import time
import requests
from PIL import Image, ImageDraw, ImageFont

# Check for environment variables (OpenWeatherMap config)
API_KEY = os.environ.get("API_KEY")
CITY = os.environ.get("CITY", "London")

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
        image.save("weather_output.png")
        print("💾 [Mock Display] Screen updated (saved to 'weather_output.png')")
    def sleep(self): pass

# Setup Display
epd = epd2in9.EPD() if EPAPER_AVAILABLE else MockEPD()
width, height = epd.height, epd.width

def get_outside_weather():
    """
    Fetches real-time weather data from OpenWeatherMap API.
    Returns (temp_c, humidity, description) if successful, otherwise None.
    """
    if not API_KEY:
        print("⚠️ No API_KEY provided in environment. Using demo weather data.")
        return 12.0, 78, "Scattered Clouds"
        
    url = f"https://api.openweathermap.org/data/2.5/weather?q={CITY}&appid={API_KEY}&units=metric"
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status() # Raise error for bad responses (404, 500, etc.)
        data = response.json()
        
        temp = data["main"]["temp"]
        humidity = data["main"]["humidity"]
        desc = data["weather"][0]["description"].title()
        return temp, humidity, desc
    except Exception as e:
        print(f"Error fetching API weather: {e}")
        return None

def update_display(in_temp, in_hum, out_temp, out_hum, out_desc):
    epd.init()
    image = Image.new('1', (width, height), 255) # White canvas
    draw = ImageDraw.Draw(image)
    
    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
        font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
        font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    except IOError:
        font_title = ImageFont.load_default()
        font_large = ImageFont.load_default()
        font_small = ImageFont.load_default()

    # Draw header bar
    draw.rectangle((0, 0, width, 24), fill=0)
    draw.text((10, 4), f"☁️ Weather Dashboard ({CITY})", font=font_title, fill=255)

    # Left Column: Indoor climate (from local sensors)
    draw.rectangle((5, 30, 142, 110), outline=0, fill=255)
    draw.text((12, 35), "INDOOR STATUS", font=font_small, fill=0)
    draw.text((12, 55), f"Temp: {in_temp:.1f}°C", font=font_large, fill=0)
    draw.text((12, 80), f"Humid: {in_hum:.1f}%", font=font_large, fill=0)

    # Right Column: Outdoor climate (from API)
    draw.rectangle((152, 30, 290, 110), outline=0, fill=255)
    draw.text((159, 35), "OUTDOOR STATUS", font=font_small, fill=0)
    draw.text((159, 55), f"Temp: {out_temp:.1f}°C", font=font_large, fill=0)
    draw.text((159, 80), f"Humid: {out_hum:.1f}%", font=font_large, fill=0)

    # Bottom status bar
    draw.line((0, 115, width, 115), fill=0)
    draw.text((10, 116), f"Outside condition: {out_desc}", font=font_small, fill=0)

    if EPAPER_AVAILABLE:
        epd.display(epd.getbuffer(image))
    else:
        epd.display(image)
    epd.sleep()

print("--------------------------------------------------")
print("🎄 12 Days of PiMas - Day 9: Weather API Client")
print(f"Fetching outdoor weather for: {CITY}")
print("Press Ctrl+C to exit.")
print("--------------------------------------------------")

try:
    # 1. Fetch outdoor weather
    weather_data = get_outside_weather()
    
    if weather_data:
        out_temp, out_hum, out_desc = weather_data
        
        # 2. Simulate Indoor Weather readings (Day 4 sensor fallback)
        in_temp, in_hum = 22.4, 48.0
        
        # 3. Update Display
        print(f"Inside: Temp={in_temp}°C Humid={in_hum}%")
        print(f"Outside: Temp={out_temp}°C Humid={out_hum}% Desc='{out_desc}'")
        update_display(in_temp, in_hum, out_temp, out_hum, out_desc)
    else:
        print("Could not update dashboard due to connection issues.")

except KeyboardInterrupt:
    print("\nExiting program...")
