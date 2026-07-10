# Day 8: Ambient UI & Nightlight (Capacitor Charging Trick)

Today, we will read ambient room light levels using a photoresistor (LDR) and a capacitor. We will program our companion to invert its screen style (Light Mode vs. Dark Mode) and automatically turn on a soft, warm orange **nightlight halo** on our NeoPixel Ring when the room goes dark!

---

## 🔌 Required Components
1. **Day 7 Setup**
2. **Photoresistor (LDR)** (x1)
3. **1µF Electrolytic Capacitor** (x1)
4. **Male-to-Male Jumper Wires** (x2)
5. **Male-to-Female Jumper Wire** (x1)

---

## 🛠️ Wiring Instructions

Keep your existing components. We will add the light-sensing circuit:

1. **Mount the Capacitor**: Insert the 1µF capacitor into the breadboard.
   * **WARNING**: The **longer leg** is positive (`+`). The **shorter leg** (marked with a stripe on the body) is negative (`-`).
2. **Ground the Capacitor**: Connect the negative (`-`) leg of the capacitor to the ground rail.
3. **Connect to Pi**: Connect the positive (`+`) leg of the capacitor to Raspberry Pi **GPIO 23** (physical **Pin 16**) using a male-to-female jumper wire.
4. **Mount the Photoresistor**: Insert the photoresistor (LDR) into the breadboard. Connect one leg to the positive (`+`) leg of the capacitor, and the other leg to the **3.3V** power rail.

---

## 💻 Software Explanation

### The RC Timing Circuit
As learned previously, the Pi Zero lacks an Analog-to-Digital Converter (ADC). We measure the LDR's light-dependent resistance by tracking how many milliseconds it takes to charge our $1\mu\text{F}$ capacitor from 0V to a digital high threshold (approx. 1.6V). 

`gpiozero`'s `LightSensor` abstracts this calculation, returning a value from `0.0` (pitch black) to `1.0` (fully bright).

### Auto-Nightlight Functionality
We define a threshold (e.g. 0.35):
* **When Light drops below 0.35**: The e-Paper display switches to **Dark Mode** (white text on a black background) so it isn't harsh on the eyes in the dark. Simultaneously, the NeoPixel Ring turns on all 8 pixels to a low-intensity, warm candle-like orange `(120, 45, 0)`.
* **When Light rises above 0.35**: The display returns to **Light Mode**, and the NeoPixel Ring turns off completely to conserve power.

---

## 🏃 How to Run the Code

1. Navigate to the Day 8 directory:
   ```bash
   cd ../day08_light_sensor
   ```
2. Run the script with `sudo` (required for NeoPixel DMA access):
   ```bash
   sudo ../env/bin/python ambient_theme.py
   ```
3. Cover the photoresistor with your hand. The e-Paper screen will invert, and the NeoPixel Ring will glow with a soft orange nightlight!
4. Remove your hand or shine a light on it to turn the nightlight off.
5. Press `Ctrl + C` to stop.
