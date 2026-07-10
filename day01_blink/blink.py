import time
from gpiozero import LED

# Initialize the LED connected to GPIO 16 (Pin 36)
led = LED(16)

print("--------------------------------------------------")
print("🎄 12 Days of PiMas - Day 1: Blinking LED")
print("Press Ctrl+C to exit the program.")
print("--------------------------------------------------")

try:
    while True:
        led.on()
        print("LED is ON")
        time.sleep(1.0)
        
        led.off()
        print("LED is OFF")
        time.sleep(1.0)

except KeyboardInterrupt:
    print("\nExiting program and cleaning up GPIO pins...")
    # gpiozero automatically handles cleanup when the program exits.
