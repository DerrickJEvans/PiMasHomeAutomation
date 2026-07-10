import time
import sys

# Mock imports check
try:
    import board
    import neopixel
    NEOPIXEL_AVAILABLE = True
except (ImportError, OSError):
    NEOPIXEL_AVAILABLE = False

try:
    import adafruit_dht
    # DHT11 on GPIO 4 (board.D4)
    dht_device = adafruit_dht.DHT11(board.D4)
    DHT_AVAILABLE = True
except (ImportError, OSError):
    DHT_AVAILABLE = False

NUM_PIXELS = 8
BRIGHTNESS = 0.2

class MockNeoPixel:
    def __init__(self):
        self.pixels = [(0, 0, 0)] * NUM_PIXELS
    def __setitem__(self, index, val):
        self.pixels[index] = val
    def show(self):
        # Console output representation of the ring
        colors = [f"\033[38;2;{r};{g};{b}m●\033[0m" if (r,g,b) != (0,0,0) else "○" for r, g, b in self.pixels]
        print(f"Thermometer Ring: {' '.join(colors)}", end="\r")
        sys.stdout.flush()

# Initialize pixels
pixels = neopixel.NeoPixel(board.D18, NUM_PIXELS, brightness=BRIGHTNESS, auto_write=False) if NEOPIXEL_AVAILABLE else MockNeoPixel()

def get_temp_feedback(temp_c):
    """
    Returns (num_pixels_to_light, rgb_color_tuple)
    Maps temperature range (16C to 30C) to 8 ring pixels.
    """
    min_temp = 16.0
    max_temp = 30.0
    
    # Clamping
    temp_c = max(min_temp, min(max_temp, temp_c))
    
    # Calculate how many of the 8 pixels to light up (at least 1, max 8)
    ratio = (temp_c - min_temp) / (max_temp - min_temp)
    num_lit = int(round(ratio * 7)) + 1 # 1 to 8 pixels
    
    # Set color category
    if temp_c < 18.0:
        color = (0, 0, 255)       # Cold: Blue
    elif temp_c < 21.0:
        color = (0, 255, 255)     # Cool: Cyan
    elif temp_c < 24.0:
        color = (0, 255, 0)       # Comfortable: Green
    elif temp_c < 27.0:
        color = (255, 255, 0)     # Warm: Yellow
    else:
        color = (255, 0, 0)       # Hot: Red
        
    return num_lit, color

print("--------------------------------------------------")
print("🎄 Day 5: NeoPixel Thermometer Dial")
if not DHT_AVAILABLE:
    print("⚠️ Running in simulated sensor mode.")
print("Press Ctrl+C to exit.")
print("--------------------------------------------------")

# Simulated temperature variables if sensor isn't present
sim_temp = 16.0
sim_direction = 0.5

try:
    while True:
        # Get temperature reading
        if DHT_AVAILABLE:
            try:
                temp = dht_device.temperature
            except RuntimeError:
                # Retry on typical timing hiccups
                time.sleep(2.0)
                continue
        else:
            # Simulate a rising/falling room temperature sweep
            sim_temp += sim_direction
            if sim_temp >= 31.0 or sim_temp <= 15.0:
                sim_direction *= -1
            temp = sim_temp

        if temp is not None:
            num_lit, color = get_temp_feedback(temp)
            print(f"🌡️ Room Temperature: {temp:.1f}°C | Lighting {num_lit} pixels in RGB {color}          ", end="\n" if DHT_AVAILABLE else "\r")
            
            # Clear all pixels
            for i in range(NUM_PIXELS):
                pixels[i] = (0, 0, 0)
            
            # Light up the calculated arc of pixels
            for i in range(num_lit):
                pixels[i] = color
                
            pixels.show()

        # Poll climate once every 3 seconds
        time.sleep(3.0)

except KeyboardInterrupt:
    print("\n\nClearing display and exiting...")
    for i in range(NUM_PIXELS):
        pixels[i] = (0, 0, 0)
    pixels.show()
    if DHT_AVAILABLE:
        dht_device.exit()
