import time
from gpiozero import LED, Button, TonalBuzzer
from gpiozero.tones import Tone
from signal import pause

# Initialize devices
# LED on GPIO 16, Button on GPIO 27, Buzzer on GPIO 22
led = LED(16)
button = Button(27, pull_up=True, bounce_time=0.05)
buzzer = TonalBuzzer(22)

# Jingle Bells note-duration pairs: (Note, Duration in seconds)
# Tone frequencies: E5 = 659Hz, G5 = 784Hz, C5 = 523Hz, D5 = 587Hz
melody = [
    ('E5', 0.15),
    ('E5', 0.15),
    ('E5', 0.30),
    ('E5', 0.15),
    ('E5', 0.15),
    ('E5', 0.30),
    ('E5', 0.15),
    ('G5', 0.15),
    ('C5', 0.22),
    ('D5', 0.08),
    ('E5', 0.50)
]

def play_chime():
    # Toggle the LED
    led.toggle()
    state_str = "ON" if led.is_active else "OFF"
    print(f"🎄 Button pressed! LED is {state_str}. Playing chime...")
    
    # Play the melody notes
    for note, duration in melody:
        try:
            buzzer.play(Tone(note))
            time.sleep(duration)
            buzzer.stop()
            time.sleep(0.03)  # Tiny pause between notes to make them distinct
        except ValueError:
            # Handle out of range tones gracefully
            time.sleep(duration + 0.03)

# Assign action
button.when_pressed = play_chime

print("--------------------------------------------------")
print("🎄 12 Days of PiMas - Day 3: Buzzer & Melodies")
print("Press the push button to toggle the LED and play music.")
print("Press Ctrl+C to exit.")
print("--------------------------------------------------")

try:
    pause()
except KeyboardInterrupt:
    print("\nExiting program...")
