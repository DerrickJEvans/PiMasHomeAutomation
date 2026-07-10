import time
import board
import adafruit_dht

# Initialize DHT11 sensor on GPIO 4 (board.D4)
dht_device = adafruit_dht.DHT11(board.D4)

print("--------------------------------------------------")
print("🎄 12 Days of PiMas - Day 4: Climate Readings")
print("Reading temperature and humidity values...")
print("Press Ctrl+C to exit.")
print("--------------------------------------------------")

try:
    while True:
        try:
            # Poll the sensor
            temperature_c = dht_device.temperature
            humidity = dht_device.humidity
            
            # Print readings if they are valid numbers
            if temperature_c is not None and humidity is not None:
                temperature_f = (temperature_c * 9/5) + 32
                print(f"🌡️ Temperature: {temperature_c:.1f}°C ({temperature_f:.1f}°F) | 💧 Humidity: {humidity:.1f}%")
            
        except RuntimeError as error:
            # DHT11 sensors are extremely timing-sensitive.
            # Temporary errors are normal and expected; we ignore them and retry.
            pass
        except Exception as error:
            # If a more severe error occurs, raise it or print it
            print(f"Error: {error}")
            
        # The DHT11 needs at least 2 seconds between readings to stay stable
        time.sleep(2.0)

except KeyboardInterrupt:
    print("\nCleaning up sensor configuration and exiting...")
    dht_device.exit()
