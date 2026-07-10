from gpiozero import LED, Button
from signal import pause

# Initialize the LED on GPIO 16 and Button on GPIO 27
# We enable internal pull-up and a bounce time of 50ms (0.05 seconds) to filter noise.
led = LED(16)
button = Button(27, pull_up=True, bounce_time=0.05)

def toggle_led():
    led.toggle()
    if led.is_active:
        print("🔴 LED toggled ON")
    else:
        print("⚪ LED toggled OFF")

# Register the toggle function to run when the button is pressed
button.when_pressed = toggle_led

print("--------------------------------------------------")
print("🎄 12 Days of PiMas - Day 2: Button Toggle")
print("Press the push button to toggle the LED.")
print("Press Ctrl+C to exit.")
print("--------------------------------------------------")

try:
    pause()  # Block and wait for events (callbacks)
except KeyboardInterrupt:
    print("\nExiting program...")
