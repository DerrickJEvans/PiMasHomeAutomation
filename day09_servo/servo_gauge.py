import time
from gpiozero import Servo

# Initialize Servo on GPIO 12
# We configure standard SG90 pulse width boundaries (1ms to 2ms)
servo = Servo(12, min_pulse_width=0.001, max_pulse_width=0.002)

def sweep_gauge():
    """
    Sweeps the servo arm from left (-1.0) to right (1.0) and back.
    """
    print("Sweeping pointer from COLD (-1.0) to HOT (1.0)...")
    for pos in [x * 0.1 for x in range(-10, 11)]:
        servo.value = pos
        time.sleep(0.1)
        
    time.sleep(1.0)
    
    print("Sweeping pointer from HOT (1.0) to COLD (-1.0)...")
    for pos in [x * -0.1 for x in range(-10, 11)]:
        servo.value = pos
        time.sleep(0.1)
        
    time.sleep(1.0)

print("--------------------------------------------------")
print("🎄 Day 9: Servo Pointer Dial Test")
print("Press Ctrl+C to exit.")
print("--------------------------------------------------")

try:
    while True:
        sweep_gauge()

except KeyboardInterrupt:
    print("\nDetaching servo and exiting...")
    servo.value = None # Stop sending signals to prevent servo jitter
