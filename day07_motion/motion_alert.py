import time
import sys
import threading
from gpiozero import LED, Button, TonalBuzzer, MotionSensor
from gpiozero.tones import Tone
from PIL import Image, ImageDraw, ImageFont
from signal import pause

# Initialize GPIO components
led = LED(16)
button = Button(27, pull_up=True, bounce_time=0.05)
buzzer = TonalBuzzer(22)

try:
    pir = MotionSensor(5)
except Exception:
    pir = None

# Try importing Waveshare e-Paper driver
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

# Setup Mock Display
class MockEPD:
    width = 128
    height = 296
    def init(self): pass
    def Clear(self, color): pass
    def display(self, image):
        image.save("security_output.png")
        print("💾 [Mock Display] Screen updated (saved to 'security_output.png')")
    def sleep(self): pass

NUM_PIXELS = 8
class MockNeoPixel:
    def __init__(self):
        self.pixels = [(0, 0, 0)] * NUM_PIXELS
    def __setitem__(self, index, val):
        self.pixels[index] = val
    def show(self):
        colors = [f"\033[38;2;{r};{g};{b}m●\033[0m" if (r,g,b) != (0,0,0) else "○" for r, g, b in self.pixels]
        print(f"Siren Ring: {' '.join(colors)}", end="\r")
        sys.stdout.flush()

epd = epd2in9.EPD() if EPAPER_AVAILABLE else MockEPD()
pixels = neopixel.NeoPixel(board.D18, NUM_PIXELS, brightness=0.2, auto_write=False) if NEOPIXEL_AVAILABLE else MockNeoPixel()

width, height = epd.height, epd.width

# System States
system_armed = True
alarm_active = False

def update_screen(alert_mode=False):
    epd.init()
    image = Image.new('1', (width, height), 255)
    draw = ImageDraw.Draw(image)
    
    try:
        font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
        font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
    except IOError:
        font_large = ImageFont.load_default()
        font_small = ImageFont.load_default()

    draw.rectangle((0, 0, width, 24), fill=0)
    draw.text((10, 4), "🛡️ PiMas Security System", font=font_small, fill=255)

    if alert_mode:
        draw.text((20, 45), "⚠️ ALERT: INTRUDER!", font=font_large, fill=0)
        draw.text((20, 75), "Motion detected in room!", font=font_small, fill=0)
    else:
        status_text = "ARMED" if system_armed else "DISARMED"
        draw.text((20, 45), f"Status: {status_text}", font=font_large, fill=0)
        draw.text((20, 75), "System monitoring active." if system_armed else "System offline.", font=font_small, fill=0)

    draw.line((0, 115, width, 115), fill=0)
    
    if EPAPER_AVAILABLE:
        epd.display(epd.getbuffer(image))
    else:
        epd.display(image)
    epd.sleep()

def alarm_cycle_thread():
    """
    Background thread that rotates the police colors on the NeoPixel Ring
    and sounds the piezo siren. Runs only while alarm_active is True.
    """
    global alarm_active
    offset = 0
    
    while alarm_active:
        # Toggle primary LED
        led.toggle()
        
        # 1. Sound Siren Tone (A5 -> F5 alternating)
        try:
            tone = 'A5' if offset % 2 == 0 else 'F5'
            buzzer.play(Tone(tone))
        except Exception:
            pass
            
        # 2. Rotate NeoPixel Police Colors (half red, half blue)
        for i in range(NUM_PIXELS):
            if (i + offset) % NUM_PIXELS < NUM_PIXELS // 2:
                pixels[i] = (255, 0, 0)  # Red
            else:
                pixels[i] = (0, 0, 255)  # Blue
        pixels.show()
        
        offset = (offset + 1) % NUM_PIXELS
        time.sleep(0.15) # Pulse rate
        
    # Clear outputs when alarm finishes
    led.off()
    try:
        buzzer.stop()
    except Exception:
        pass
    for i in range(NUM_PIXELS):
        pixels[i] = (0, 0, 0)
    pixels.show()

def toggle_arm():
    global system_armed, alarm_active
    if alarm_active:
        # If alarm is currently going off, disarm and silence it
        alarm_active = False
        system_armed = False
        print("\n[Action] Alarm silenced & disarmed.")
        update_screen()
        return
        
    system_armed = not system_armed
    print(f"\n[Action] System armed state: {system_armed}")
    update_screen()
    
    # Simple chime feedback
    try:
        if system_armed:
            buzzer.play(Tone('C6'))
            time.sleep(0.1)
            buzzer.play(Tone('G6'))
            time.sleep(0.1)
        else:
            buzzer.play(Tone('G6'))
            time.sleep(0.1)
            buzzer.play(Tone('C6'))
            time.sleep(0.1)
        buzzer.stop()
    except Exception:
        pass

def trigger_alarm():
    global alarm_active
    if not system_armed or alarm_active:
        return
        
    print("\n🚨 MOTION DETECTED! Starting alarm sequence...")
    alarm_active = True
    update_screen(alert_mode=True)
    
    # Start alarm animation thread
    threading.Thread(target=alarm_cycle_thread, daemon=True).start()

# Connect button callback
button.when_pressed = toggle_arm
if pir:
    pir.when_motion = trigger_alarm

print("--------------------------------------------------")
print("🎄 Day 7: Intruder Alarm with rotating Police Ring")
print("Press button to Toggle ARM/DISARM.")
print("Press Ctrl+C to exit.")
print("--------------------------------------------------")

# Draw initial dashboard
update_screen()

try:
    if pir:
        pause()
    else:
        # Mock motion trigger in loop if physical sensor missing
        while True:
            time.sleep(10)
            if system_armed:
                trigger_alarm()
except KeyboardInterrupt:
    print("\n\nExiting program...")
    alarm_active = False
