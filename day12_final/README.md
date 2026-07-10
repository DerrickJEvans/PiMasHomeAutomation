# Day 12: The Grand Finale (System Integration)

Congratulations! You have reached Day 12. Today, we will integrate all our modules—LED, Button, Buzzer, DHT11 Climate Sensor, LDR Light Sensor, e-Paper Display, Servo Motor, API integrations, Web Server, and Push Notifications—into a single, multi-threaded **IoT Smart Home Companion**.

We will also package it into its final physical housing (Cardboard or 3D-Printed).

---

## 🛠️ Complete System Pin Layout

Ensure all your jumper wires are connected correctly. Because we designed this system to be conflict-free, you do not need to rewire anything!

| Component | Pin Function | Raspberry Pi Pin | GPIO Number |
|---|---|---|---|
| **e-Paper Screen** | SPI Bus | Pins 19, 23, 24, 22, 11, 18 | GPIO 10, 11, 8, 25, 17, 24 |
| **Red LED** | Digital Output | Pin 36 | GPIO 16 |
| **Push Button** | Digital Input (Pull-up) | Pin 13 | GPIO 27 |
| **Piezo Buzzer** | PWM Output | Pin 15 | GPIO 22 |
| **DHT11 Sensor** | Single-Bus Data | Pin 7 | GPIO 4 |
| **PIR Motion Sensor** | Digital Interrupt | Pin 29 | GPIO 5 |
| **Photoresistor (LDR)** | RC Capacitor Trigger | Pin 16 | GPIO 23 |
| **SG90 Servo Motor** | Position PWM | Pin 32 | GPIO 12 |

---

## 💻 Software Explanation

### The Problem: Blocking Code
If we put all our Day 1 to Day 11 code into a single `while True` loop, our system will fail:
1. `requests.get()` blocks execution while waiting for the internet (freezing the display).
2. Flask web server `app.run()` locks the program completely to listen for incoming connections.
3. Reading the DHT11 requires a 2-second sleep, during which the motion sensor would be ignored.

### The Solution: Multi-Threaded Asynchronous Multitasking
To make everything run smoothly at the same time:
1. We run the **Flask Web Server** on a background thread.
2. We run the **Weather API Fetcher** on a background thread, querying the web only once every 10 minutes.
3. We run the **DHT11 Sensor** on a background thread, polling it once every 3 seconds.
4. We run the **Main Loop** on the main thread, updating the e-Paper display, adjusting the servo motor dial, and scanning light levels.
5. All threads read/write to a thread-safe **Shared State** object protected by a threading `Lock` to prevent data collisions.

---

## 📦 Enclosure Design Blueprints

Once your code is running, build the home for your companion:

### Option A: Cardboard House (Craft Path)
1. Find a small cardboard box (about the size of a tea box or small tissue box).
2. Cut out a $67\text{mm} \times 30\text{mm}$ window in the front panel to view the e-Paper screen.
3. Cut a circular hole on top to expose the white PIR motion dome.
4. Cut a slot for the servo arm, and glue a paper dial template behind the arm.
5. Secure your breadboard and Pi Zero inside the box using tape or hot glue, routing the power cable through a small slot in the back.

### Option B: 3D-Printed Desktop Console (3D Printing Path)
If you have access to a 3D printer:
1. Model or download a custom desktop console chassis (like a mini classic computer housing).
2. **Pi Zero Mounting**: Incorporate four $2.5\text{mm}$ mounting standoffs spaced $58\text{mm} \times 23\text{mm}$ to screw the Pi Zero down.
3. **Friction Fits**: Model slots with a $0.2\text{mm}$ clearance tolerance for the e-Paper HAT and the PIR sensor dome to slide in and lock.
4. **Air Ventilation**: Cut small slats near the bottom and top so that air can circulate past your DHT11 sensor for accurate room climate readings.

---

## 🏃 How to Run the Finished Project

1. Navigate to the final day directory:
   ```bash
   cd ../day12_final
   ```
2. Start the integrated system, passing your credentials:
   ```bash
   DISCORD_WEBHOOK_URL="your_webhook" API_KEY="your_api_key" CITY="London" python companion.py
   ```
3. Open your phone browser to `http://pimas.local:5000` to control your system. Check the physical servo gauge turn as temperature changes, and watch the screen automatically invert themes when you turn off the lights!
