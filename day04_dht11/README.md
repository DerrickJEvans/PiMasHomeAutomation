# Day 4: Sensing the Room (Climate Sensor)

Today we connect our first active digital sensor: the DHT11 Temperature and Humidity sensor. We will read local room measurements and output them to the terminal.

---

## 🔌 Required Components
1. **Day 3 Setup** (LED, Button, Buzzer)
2. **DHT11 Sensor** (typically on a 3-pin breakout board, but a bare 4-pin version works with a 10kΩ resistor)
3. **Male-to-Female Jumper Wires** (x3)

---

## 🛠️ Wiring Instructions

Keep your existing circuit running. We will add the DHT11 sensor:

### For a 3-Pin Breakout Board (Most Common):
1. **Power (`+` or `VCC`)**: Connect this pin to a **3.3V** pin on the Raspberry Pi (e.g., **Pin 1**).
2. **Ground (`-` or `GND`)**: Connect this pin to the breadboard ground rail.
3. **Data (`S` or `OUT`)**: Connect this pin to Raspberry Pi **GPIO 4** (physical **Pin 7**) using a male-to-female jumper wire.

### For a Bare 4-Pin DHT11 Sensor:
1. Pin 1 (leftmost, looking at grid face): Connect to **3.3V**.
2. Pin 2 (data): Connect to **GPIO 4**. Place a **10kΩ resistor** between Pin 1 (3.3V) and Pin 2 (Data) as a pull-up resistor.
3. Pin 3: Not Connected.
4. Pin 4 (rightmost): Connect to **Ground**.

---

## 💻 Software Explanation

### Single-Bus Communication
Unlike simple LEDs or buttons, the DHT11 is a microchip itself. It communicates digital data packets over a single wire. It sends a sequence of high and low voltage pulses representing bits (1s and 0s) to transmit 40 bits of temperature and humidity measurements.

### Reading Pitfalls
The DHT11 is slow and very timing-sensitive. Reading the sensor can fail if the Pi Zero is busy handling other OS tasks. In our Python code, we wrap the sensor polling inside a `try-except` block to ignore these temporary timing `RuntimeError` messages and try again.

> [!WARNING]
> Do not poll the DHT11 faster than once every 2 seconds. Polling it too quickly will cause the sensor to overheat, leading to inaccurate readings or communication errors.

---

## 🏃 How to Run the Code

1. Navigate to the Day 4 directory:
   ```bash
   cd ../day04_dht11
   ```
2. Run the script:
   ```bash
   python read_climate.py
   ```
3. Breathe on the sensor to watch the temperature and humidity values rise in real-time!
4. Press `Ctrl + C` to stop.
