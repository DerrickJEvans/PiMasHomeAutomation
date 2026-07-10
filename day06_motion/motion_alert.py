import time
from gpiozero import LED, Button, TonalBuzzer, MotionSensor
from gpiozero.tones import Tone
from PIL import Image, ImageDraw, ImageFont
from signal import pause

# Initialize devices
# LED on GPIO 16, Button on GPIO 27, Buzzer on GPIO 22, PIR on GPIO 5
led = LED(16)
button = Button(27, pull_up=True, bounce_time=0.05)
buzzer = TonalBuzzer(22)
pir = MotionSensor(5)

system_armed = True
alarm_active = False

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
        image.save("security_output.png")
        print("💾 [Mock Display] Screen updated (saved to 'security_output.png')")
    def sleep(self): pass

# Setup Display
epd = epd2in9.EPD() if EPAPER_AVAILABLE else MockEPD()
width, height = epd.height, epd.width

def update_screen(alert_mode=False):
    epd.init()
    # Create blank 1-bit image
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
    draw.text((10, 4), "🛡️ PiMas Security System", font=font_small, fill=255)

    if alert_mode:
        # High contrast alarm layout
        draw.text((20, 40), "⚠️ ALERT: INTRUDER!", font=font_large, fill=0)
        draw.text((20, 70), "Motion detected in workspace!", font=font_small, fill=0)
    else:
        # Standard status layout
        status_text = "ARMED" if system_armed else "DISARMED"
        draw.text((20, 40), f"Status: {status_text}", font=font_large, fill=0)
        draw.text((20, 70), "System monitoring active." if system_armed else "System offline.", font=font_small, fill=0)

    draw.line((0, 115, width, 115), fill=0)
    
    if EPAPER_AVAILABLE:
        epd.display(epd.getbuffer(image))
    else:
        epd.display(image)
    epd.sleep()

def toggle_arm():
    global system_armed, alarm_active
    if alarm_active:
        # Button disarms active alarm
        alarm_active = False
        print("Alarm silenced.")
        return
        
    system_armed = not system_armed
    print(f"System armed status toggled: {system_armed}")
    update_screen()
    
    # Play chime feedback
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
        
    print("🚨 INTRUDER DETECTED! Sounding alarm...")
    alarm_active = True
    update_screen(alert_mode=True)
    
    # Sound alarm and flash LED
    # Loop can be interrupted if user presses button to disarm
    count = 0
    while alarm_active and count < 10:
        led.on()
        try:
            buzzer.play(Tone('A5'))
        except Exception:
            pass
        time.sleep(0.2)
        
        led.off()
        try:
            buzzer.play(Tone('F5'))
        except Exception:
            pass
        time.sleep(0.2)
        count += 1
        
    try:
        buzzer.stop()
    except Exception:
        pass
        
    alarm_active = False
    update_screen(alert_mode=False)

# Register callbacks
button.when_pressed = toggle_arm
pir.when_motion = trigger_alarm

print("--------------------------------------------------")
print("🎄 12 Days of PiMas - Day 6: Motion Sensor Alert")
print("Press the button to toggle ARM/DISARM.")
print("Wave near the sensor to trigger the alarm.")
print("Press Ctrl+C to exit.")
print("--------------------------------------------------")

# Draw initial screen
update_screen()

try:
    pause()
except KeyboardInterrupt:
    print("\nCleaning up and exiting program...")
