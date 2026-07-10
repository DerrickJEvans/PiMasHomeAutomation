# Day 5: Sensing the Room (Climate Sensor & LED Dial)

Today, we add the **DHT11 Temperature and Humidity sensor** and write a Python script that turns our NeoPixel Ring into a visual thermometer dial.

---

## 🔌 Required Components
1. **Day 4 Setup** (LED, Button, Buzzer, NeoPixel Ring)
2. **DHT11 Climate Sensor**
3. **Male-to-Female Jumper Wires** (x3)

---

## 🛠️ Wiring Instructions

Keep all existing components wired up. We will connect the DHT11 sensor:

1. **Power (`VCC` or `+`)**: Connect this pin to a **3.3V** pin on the Raspberry Pi (e.g., **Pin 1** or **Pin 17**).
2. **Ground (`GND` or `-`)**: Connect this pin to the breadboard ground rail.
3. **Data (`OUT` or `S`)**: Connect this pin to Raspberry Pi **GPIO 4** (physical **Pin 7**) using a male-to-female jumper wire.

---

## 💻 Software Explanation

### The NeoPixel Thermometer Dial
Instead of printing raw text numbers to the terminal, we want a physical representation. We will program our 8-LED NeoPixel Ring to behave like a circular gauge:

1. **Pixel Count (Quantity)**: The number of lit LEDs will represent the current temperature value.
   * 1 LED lit = Cold ($16^\circ\text{C}$ or below)
   * 8 LEDs lit = Hot ($30^\circ\text{C}$ or above)
2. **Pixel Color (Quality)**: The color of the LEDs will change depending on comfort levels:
   * **Blue** = Cold (Below $18^\circ\text{C}$)
   * **Green** = Comfortable ($19^\circ\text{C}$ to $23^\circ\text{C}$)
   * **Red** = Hot (Above $24^\circ\text{C}$)

### Mapping Math
We write a utility function in Python to take a temperature value, clamp it between $16^\circ\text{C}$ and $30^\circ\text{C}$, and calculate:
* The active number of pixels: `int((temp - 16) / (30 - 16) * 8)`.
* The color blend between Red, Green, and Blue.

---

## 🏃 How to Run the Code

1. Navigate to the Day 5 directory:
   ```bash
   cd ../day05_dht11
   ```
2. Run the script with `sudo` to support NeoPixel DMA controls:
   ```bash
   sudo ../env/bin/python climate_pixels.py
   ```
3. Breathe on the sensor to warm it up. Watch the ring light up more pixels and transition from green to yellow, and then to red!
4. Press `Ctrl + C` to stop.
