# Day 7: Intruder Alert! (PIR Motion & Police Beacon Ring)

Today, we add a **PIR motion sensor** to turn our dashboard into a security alarm system. When motion is detected, we will trigger a loud audio alert on the buzzer, flash our primary status LED, and animate the NeoPixel Ring in a rotating **red-and-blue police beacon** pattern.

---

## 🔌 Required Components
1. **Day 6 Setup**
2. **HC-SR501 PIR Motion Sensor** (x1)
3. **Male-to-Female Jumper Wires** (x3)

---

## 🛠️ Wiring Instructions

Keep your existing circuit wired as is. We will connect the PIR sensor:

1. **Power (`VCC`)**: Connect this pin to a **5V** pin on the Raspberry Pi (e.g., **Pin 2** or **Pin 4**).
2. **Ground (`GND`)**: Connect this pin to the breadboard ground rail.
3. **Data (`OUT`)**: Connect this pin to Raspberry Pi **GPIO 5** (physical **Pin 29**) using a male-to-female jumper wire.

---

## 💻 Software Explanation

### The Police Beacon Animation
To create a rotating police-style beacon on a circular 8-LED ring:
* We split the ring into two halves: 4 pixels red and 4 pixels blue.
* We shift the offset index every $100\text{ ms}$, rotating the colors clockwise around the circle.

### Threaded Siren Loop
If we ran the siren sound and NeoPixel rotation inside the main thread, the program would freeze and we wouldn't be able to press the button to "disarm" the system. 

We write the alarm animation to run in a temporary **background thread** that loops *only* while the system state is set to `alarm_active = True`. If the user presses the button, `alarm_active` becomes `False`, which instantly exits the background loop and silences the system.

---

## 🏃 How to Run the Code

1. Navigate to the Day 7 directory:
   ```bash
   cd ../day07_motion
   ```
2. Run the script with `sudo` (required for NeoPixel DMA access):
   ```bash
   sudo ../env/bin/python motion_alert.py
   ```
3. The display will show "Status: ARMED".
4. Wave your hand in front of the PIR sensor dome. The LED will flash, a loud dual-tone alarm will play, and the NeoPixel Ring will spin red and blue.
5. Press the breadboard button to silence the alarm and disarm the monitor. Press again to re-arm.
6. Press `Ctrl + C` to stop.
