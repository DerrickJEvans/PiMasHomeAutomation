# Day 9: The Physical Gauge (Servo Motor Pointer)

Today, we add a physical mechanical movement to our dashboard: a **Servo Motor**. We will program it to move an analog needle/pointer back and forth, simulating a retro-style physical thermometer.

---

## 🔌 Required Components
1. **Day 8 Setup**
2. **SG90 Micro Servo Motor** (x1)
3. **Male-to-Male Jumper Wires** (x3)
4. **Cardboard needle / pointer** (to attach to the motor)

---

## 🛠️ Wiring Instructions

Keep all previous sensors connected. We will connect the servo motor:

1. **Power (Red wire)**: Connect this to a **5V** pin on the Raspberry Pi (e.g., **Pin 4**). 
   * *Note*: The Servo and the NeoPixel Ring will share the 5V power rail.
2. **Ground (Brown or Black wire)**: Connect this to the breadboard ground rail.
3. **Signal (Orange or Yellow wire)**: Connect this to Raspberry Pi **GPIO 12** (physical **Pin 32**) using a male-to-female jumper wire.

---

## 💻 Software Explanation

### PWM Angular Control
A servo motor contains a small DC motor, a gearbox, and a feedback potentiometer. Instead of spinning continuously, it rotates to a specific angle (between $0^\circ$ and $180^\circ$) based on a command pulse width:
* A pulse is sent every 20 milliseconds ($50\text{ Hz}$).
* Pulse width controls angle:
  * **1.0ms** pulse = $0^\circ$ (Minimum position)
  * **1.5ms** pulse = $90^\circ$ (Middle position)
  * **2.0ms** pulse = $180^\circ$ (Maximum position)

We use `gpiozero.Servo`, which maps these pulses to a convenient float value range from `-1.0` (fully left) to `1.0` (fully right).

---

## 🏃 How to Run the Code

1. Navigate to the Day 9 directory:
   ```bash
   cd ../day09_servo
   ```
2. Run the script (this does not control NeoPixels directly, so it can be run without `sudo` if desired, but running with `sudo` is fine):
   ```bash
   python servo_gauge.py
   ```
3. Watch the servo sweep the pointer back and forth from cold (left) to hot (right).
4. Press `Ctrl + C` to stop.
