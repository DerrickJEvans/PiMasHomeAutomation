import time
import sys

# Try importing the CircuitPython NeoPixel library
try:
    import board
    import neopixel
    NEOPIXEL_AVAILABLE = True
except (ImportError, OSError):
    NEOPIXEL_AVAILABLE = False
    print("--------------------------------------------------")
    print("⚠️  NeoPixel library not found or running on a PC.")
    print("Running in MOCK MODE (RGB tuples will print to console).")
    print("--------------------------------------------------")

# Configuration
NUM_PIXELS = 8
# Using GPIO 18 (board.D18)
# We set brightness to 0.2 (20%) to protect eyes and prevent high current draw.
BRIGHTNESS = 0.2

class MockNeoPixel:
    def __init__(self):
        self.pixels = [(0, 0, 0)] * NUM_PIXELS
    def __setitem__(self, index, val):
        self.pixels[index] = val
    def show(self):
        # Print a short representation of the ring state
        color_strings = [f"({r},{g},{b})" for r, g, b in self.pixels]
        print(f"Ring State: {' -> '.join(color_strings)}", end="\r")
        sys.stdout.flush()

# Initialize pixels
if NEOPIXEL_AVAILABLE:
    # auto_write=False means changes don't show until we call pixels.show()
    # This makes animations much smoother!
    pixels = neopixel.NeoPixel(board.D18, NUM_PIXELS, brightness=BRIGHTNESS, auto_write=False)
else:
    pixels = MockNeoPixel()

def wheel(pos):
    """
    Input a value 0 to 255 to get a color value.
    The colors are a transition r - g - b - back to r.
    """
    if pos < 0 or pos > 255:
        return (0, 0, 0)
    if pos < 85:
        return (int(pos * 3), int(255 - pos * 3), 0)
    elif pos < 170:
        pos -= 85
        return (int(255 - pos * 3), 0, int(pos * 3))
    else:
        pos -= 170
        return (0, int(pos * 3), int(255 - pos * 3))

def rainbow_cycle(wait):
    """
    Draws a rainbow pattern that rotates around the ring.
    """
    for j in range(256): # Cycle through colors of the wheel
        for i in range(NUM_PIXELS):
            # Calculate pixel color based on its index and offset
            pixel_index = (i * 256 // NUM_PIXELS) + j
            pixels[i] = wheel(pixel_index & 255)
        pixels.show()
        time.sleep(wait)

print("--------------------------------------------------")
print("🎄 Day 4: WS2812B NeoPixel Ring Rainbow Spinner")
print("Press Ctrl+C to stop.")
print("--------------------------------------------------")

try:
    while True:
        # Spin the rainbow slowly
        rainbow_cycle(0.05)

except KeyboardInterrupt:
    print("\n\nCleaning up and clearing LEDs...")
    # Turn off all pixels on exit
    for i in range(NUM_PIXELS):
        pixels[i] = (0, 0, 0)
    pixels.show()
