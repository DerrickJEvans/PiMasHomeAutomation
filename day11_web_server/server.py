import time
from flask import Flask, render_template, request, jsonify
from gpiozero import LED, Button, TonalBuzzer

app = Flask(__name__)

# Initialize hardware outputs
led = LED(16)
buzzer = TonalBuzzer(22)

# Try imports with mock fallbacks
try:
    import board
    import neopixel
    NEOPIXEL_AVAILABLE = True
except (ImportError, OSError):
    NEOPIXEL_AVAILABLE = False

NUM_PIXELS = 8
class MockNeoPixel:
    def __init__(self):
        self.pixels = [(0, 0, 0)] * NUM_PIXELS
    def __setitem__(self, index, val):
        self.pixels[index] = val
    def show(self):
        colors = [f"({r},{g},{b})" for r, g, b in self.pixels]
        print(f"Mock RGB: {' -> '.join(colors)}")

pixels = neopixel.NeoPixel(board.D18, NUM_PIXELS, brightness=0.2, auto_write=False) if NEOPIXEL_AVAILABLE else MockNeoPixel()

# Climate variables
temp_val = 22.4
humidity_val = 45.0
current_color_hex = "ff3300"

@app.route('/')
def home():
    led_state = "ON" if led.is_active else "OFF"
    return render_template('index.html', 
                           temp=temp_val, 
                           humidity=humidity_val, 
                           led_state=led_state,
                           color_hex=current_color_hex)

@app.route('/toggle_led')
def toggle_led():
    led.toggle()
    print(f"Web Action: LED toggled to {'ON' if led.is_active else 'OFF'}")
    return redirect_url_home()

@app.route('/buzz')
def buzz():
    print("Web Action: Sounding buzzer chime...")
    try:
        from gpiozero.tones import Tone
        buzzer.play(Tone('A5'))
        time.sleep(0.3)
        buzzer.stop()
    except Exception:
        pass
    return redirect_url_home()

@app.route('/set_color')
def set_color():
    global current_color_hex
    hex_code = request.args.get('hex', '000000')
    current_color_hex = hex_code
    
    # Strip any leading '#' if present
    hex_code = hex_code.replace('#', '')
    
    # Parse hex color string to RGB values (base 16)
    try:
        r = int(hex_code[0:2], 16)
        g = int(hex_code[2:4], 16)
        b = int(hex_code[4:6], 16)
    except ValueError:
        r, g, b = 0, 0, 0

    print(f"Web Action: Setting NeoPixel Ring to RGB: ({r}, {g}, {b})")
    
    # Update physical NeoPixels
    for i in range(NUM_PIXELS):
        pixels[i] = (r, g, b)
    pixels.show()
    
    return jsonify(status="success", hex=current_color_hex)

def redirect_url_home():
    # Helper to return a redirect or simple status check
    return """
    <html><head><script>window.location.href = '/';</script></head><body>Redirecting...</body></html>
    """

if __name__ == '__main__':
    print("--------------------------------------------------")
    print("🎄 Day 11: Web Server with RGB Color Picker")
    print("Starting Flask server on port 5000...")
    print("--------------------------------------------------")
    app.run(host='0.0.0.0', port=5000, debug=False)
