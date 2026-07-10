import time
from gpiozero import Servo
from gpiozero.tools import sin_values

# Initialize Servo on GPIO 12
# Most SG90 servos work best with custom pulse width limits (1ms to 2ms)
# min_pulse_width=1/1000, max_pulse_width=2/1000
servo = Servo(12, min_pulse_width=0.001, max_pulse_width=0.002)

def map_temp_to_servo(temp_c):
    """
    Maps a temperature range of 15C (cold) to 30C (hot) 
    to a servo value range of -1.0 (left) to 1.0 (right).
    """
    min_temp = 15.0
    max_temp = 30.0
    
    # Constrain temp within limits
    temp_c = max(min_temp, min(max_temp, temp_c))
    
    # Calculate ratio (0.0 to 1.0)
    ratio = (temp_c - min_temp) / (max_temp - min_temp)
    
    # Map to servo range (-1.0 to 1.0)
    servo_val = -1.0 + (ratio * 2.0)
    return servo_val

print("--------------------------------------------------")
print("🎄 12 Days of PiMas - Day 8: Servo Temperature Gauge")
print("Simulating temperature sweep from 15C to 30C...")
print("Press Ctrl+C to exit.")
print("--------------------------------------------------")

try:
    # We will simulate a temperature sweep to watch the gauge move back and forth
    while True:
        for temp in range(15, 31):
            servo_val = map_temp_to_servo(temp)
            print(f"🌡️ Temperature: {temp}°C | Servo Target: {servo_val:.2f}")
            servo.value = servo_val
            time.sleep(0.5)
            
        for temp in range(30, 14, -1):
            servo_val = map_temp_to_servo(temp)
            print(f"🌡️ Temperature: {temp}°C | Servo Target: {servo_val:.2f}")
            servo.value = servo_val
            time.sleep(0.5)

except KeyboardInterrupt:
    print("\nDetaching servo and exiting...")
    servo.value = None  # Detach servo to stop jittering and save power
