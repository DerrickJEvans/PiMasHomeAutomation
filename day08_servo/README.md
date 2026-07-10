# Day 8: The Physical Gauge (Servo Motor)

Today we will add mechanical movement to our project! We will wire up an SG90 micro servo motor and program it to act as an analog indicator dial (like a physical thermometer pointer) showing the current temperature.

---

## 🔌 Required Components
1. **Day 7 Setup**
2. **SG90 Micro Servo Motor** (x1)
3. **Male-to-Male Jumper Wires** (x3)
4. **Cardboard / Paper dial pointer** (to attach to the servo horn)

---

## 🛠️ Wiring Instructions

Keep all previous sensors connected. We will connect the servo motor:

1. **Power (Red wire)**: Connect this to a **5V** pin on the Raspberry Pi (e.g., **Pin 4**). 
   * *Note*: Servos contain dc motors and require 5V to run with enough torque.
2. **Ground (Brown or Black wire)**: Connect this to the breadboard ground rail.
3. **Signal (Orange or Yellow wire)**: Connect this to Raspberry Pi **GPIO 12** (physical **Pin 32**) using a male-to-female jumper wire.

---

## 💻 Software Explanation

### How Servo Motors Work
Standard DC motors spin continuously when powered. Servo motors, however, are designed to rotate to a specific angle (usually between 0° and 180°) and hold that position.

They are controlled using a specific type of PWM signal:
* A pulse is sent every 20 milliseconds ($50\text{ Hz}$).
* The width (duration) of the pulse tells the motor where to turn:
  * A **1.0ms** pulse turns it to $0^\circ$ (Minimum position).
  * A **1.5ms** pulse turns it to $90^\circ$ (Middle position).
  * A **2.0ms** pulse turns it to $180^\circ$ (Maximum position).

### Software Mapping
We use `gpiozero.Servo`, which abstracts the pulse width calculations. It allows us to set the position using a value between `-1.0` (fully left) and `1.0` (fully right).

We write a Python mapping function to convert our temperature readings to a servo value:
* **Cold room** ($15^\circ\text{C}$ or below) $\rightarrow$ Servo value = `-1.0`
* **Hot room** ($30^\circ\text{C}$ or above) $\rightarrow$ Servo value = `1.0`
* **Comfortable room** ($22.5^\circ\text{C}$) $\rightarrow$ Servo value = `0.0`

---

## 🏃 How to Run the Code

1. Navigate to the Day 8 directory:
   ```bash
   cd ../day08_servo
   ```
2. Run the script:
   ```bash
   python servo_gauge.py
   ```
3. The script reads the temperature (using simulated data if the sensor isn't wired, or real readings from Day 4). It will print the values and move the servo arm accordingly.
4. Press `Ctrl + C` to stop.
