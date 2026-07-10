# Day 12: The Grand Finale (System Integration)

Congratulations on reaching Day 12! Today, we integrate all our components—LED, Button, Buzzer, NeoPixel Ring, Climate Sensor, e-Paper Screen, Light Sensor, Servo Motor, API Client, and Web Server—into a unified, multi-threaded **IoT Smart Home Companion**.

We will also mount the hardware in a custom shell.

---

## 🛠️ Complete System Pin Layout

Because we designed this project to be conflict-free from Day 1, you do not need to change any wiring!

| Component | Pin Function | Raspberry Pi Pin | GPIO Number |
|---|---|---|---|
| **e-Paper Screen** | SPI Bus | Pins 19, 23, 24, 22, 11, 18 | GPIO 10, 11, 8, 25, 17, 24 |
| **Red LED** | Digital Output | Pin 36 | GPIO 16 |
| **Push Button** | Digital Input (Pull-up) | Pin 13 | GPIO 27 |
| **Piezo Buzzer** | PWM Output | Pin 15 | GPIO 22 |
| **WS2812B NeoPixel Ring** | DMA PWM High-speed Output | Pin 12 | GPIO 18 |
| **DHT11 Sensor** | Single-Bus Data | Pin 7 | GPIO 4 |
| **PIR Motion Sensor** | Digital Interrupt | Pin 29 | GPIO 5 |
| **Photoresistor (LDR)** | RC Capacitor Trigger | Pin 16 | GPIO 23 |
| **SG90 Servo Motor** | Position PWM | Pin 32 | GPIO 12 |

---

## 💻 Software Explanation

### The NeoPixel Priority Engine
To prevent different sensors from fighting over what color the NeoPixel Ring should show, we program a **Priority Engine** inside the main thread loop. Every 100 milliseconds, it checks the system state and sets the ring colors according to this hierarchy:

1. **Priority 1: Alarm Active** $\rightarrow$ Flash rotating Red and Blue police siren beacon.
2. **Priority 2: Auto-Nightlight (Dark Room)** $\rightarrow$ Glow a warm orange halo `(120, 45, 0)` for safety.
3. **Priority 3: Web Custom Color** $\rightarrow$ Display whatever color the user picked on the web dashboard.
4. **Priority 4: Climate Thermometer (Default)** $\rightarrow$ Light up pixels clockwise matching room comfort levels.

---

## 📦 Enclosure Assembly

### Option A: Cardboard House (Craft Path)
1. Find a small box (approx. $15\text{cm} \times 10\text{cm} \times 8\text{cm}$).
2. Cut a rectangular window in the front panel to reveal the 2.9" e-Paper screen.
3. Cut a circular aperture (approx $50\text{mm}$ diameter) to fit the **NeoPixel Ring** so it glows around a central lens.
4. Cut slots for the PIR sensor dome, servo arm, and route your power cables out the back.

### Option B: 3D-Printed Desktop Console (3D Printing Path)
Model or download a custom case with these specific mounting slots:
* **Pi Zero Base**: Standoffs with a $58\text{mm} \times 23\text{mm}$ layout.
* **Ring Aperture**: A circular slot fitting a standard 8-LED ring ($32\text{mm}$ inner diameter, $45\text{mm}$ outer diameter) with routing slots for the wires.
* **Vents**: Slat openings around the DHT11 sensor to allow airflow for accurate readings.

---

## 🏃 How to Run the Final Project

1. Navigate to the Day 12 directory:
   ```bash
   cd ../day12_final
   ```
2. Start the integrated system with `sudo`, passing your credentials:
   ```bash
   DISCORD_WEBHOOK_URL="your_webhook" API_KEY="your_api_key" CITY="London" sudo -E ../env/bin/python companion.py
   ```
3. Open your smartphone browser to `http://pimas.local:5000` to control your smart dashboard!
