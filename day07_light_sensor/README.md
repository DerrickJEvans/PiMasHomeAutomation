# Day 7: Ambient UI Styling (Capacitor Charging Trick)

Today, we will read analog values from a Photoresistor (LDR) without an Analog-to-Digital Converter (ADC). We will use the sensor to measure room light and automatically switch the e-Paper display between **Light Mode** and **Dark Mode**.

---

## 🔌 Required Components
1. **Day 6 Setup**
2. **Photoresistor (LDR)** (x1)
3. **1µF Electrolytic Capacitor** (x1)
4. **Male-to-Male Jumper Wires** (x2)
5. **Male-to-Female Jumper Wire** (x1)

---

## 🛠️ Wiring Instructions

Keep your existing components. We will add the light-sensing circuit to a clean area on the breadboard:

1. **Mount the Capacitor**: Insert the 1µF capacitor into the breadboard.
   * **WARNING**: Electrolytic capacitors have polarity! The **longer leg** is positive (`+`). The **shorter leg** (marked with a light stripe on the body) is negative (`-`).
2. **Ground the Capacitor**: Connect the negative (`-`) leg of the capacitor to the ground rail.
3. **Connect to Pi**: Connect the positive (`+`) leg of the capacitor to Raspberry Pi **GPIO 23** (physical **Pin 16**) using a male-to-female jumper wire.
4. **Mount the Photoresistor**: Insert the photoresistor (LDR) into the breadboard. Connect one leg to the positive (`+`) leg of the capacitor, and the other leg to the **3.3V** power rail.

*Wiring verification check: The positive leg of the capacitor, one leg of the photoresistor, and the wire to GPIO 23 must all meet in the same breadboard column.*

---

## 💻 Software Explanation

### Analog Sensing on a Digital Board
Unlike Arduino, the Raspberry Pi Zero does not have any analog input pins. It can only read binary states: HIGH (3.3V) or LOW (0V). How do we measure a photoresistor, whose electrical resistance changes continuously based on light?

We use a **Resistor-Capacitor (RC) charging circuit**:
1. We set GPIO 23 as an **output** and drive it **LOW**. This drains all the charge out of the capacitor to ground (0V).
2. We then switch GPIO 23 to an **input** (with no internal pull-up resistor).
3. Current begins flowing from 3.3V, through the photoresistor, charging up the capacitor.
4. We measure how long it takes for the capacitor's voltage to cross the threshold (approx. 1.6V) where the Pi registers it as a digital **HIGH**.

### The Timing Physics
A capacitor charges at a rate determined by the formula:
$$\tau = R \times C$$

Where $C$ is our fixed $1\mu\text{F}$ capacitor, and $R$ is the variable resistance of the photoresistor.
* **Bright Light** $\rightarrow$ Low Resistance ($R \approx 500\Omega$) $\rightarrow$ Capacitor charges **very fast** (microseconds).
* **Pitch Dark** $\rightarrow$ High Resistance ($R \approx 1\text{ M}\Omega$) $\rightarrow$ Capacitor charges **very slowly** (milliseconds).

`gpiozero`'s `LightSensor` class automatically performs this discharge-and-time loop in a background thread, converting the charge speed into a value between `0.0` (dark) and `1.0` (bright).

---

## 🏃 How to Run the Code

1. Navigate to the Day 7 directory:
   ```bash
   cd ../day07_light_sensor
   ```
2. Run the script:
   ```bash
   python ambient_theme.py
   ```
3. The display will render.
4. Cover the photoresistor with your hand. The terminal will show the light level drop below the threshold (0.4), and the e-Paper display will invert to **Dark Mode** (white text on a black canvas).
5. Shine a flashlight or phone screen on it, and it will return to **Light Mode**.
6. Press `Ctrl + C` to stop.
