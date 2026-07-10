# Day 6: Intruder Alert! (PIR Motion Sensor)

Today we add a security sensor: a Passive Infrared (PIR) motion detector. We will write an event-driven script that flashes the LED, plays a siren tone on the buzzer, and displays a red-alert style screen warning if someone moves in the room.

---

## 🔌 Required Components
1. **Day 5 Setup** (LED, Button, Buzzer, e-Paper screen)
2. **HC-SR501 PIR Motion Sensor** (x1)
3. **Male-to-Female Jumper Wires** (x3)

---

## 🛠️ Wiring Instructions

Keep your existing circuits wired up. We will connect the PIR sensor:

1. **Power (`VCC`)**: Connect this pin to a **5V** pin on the Raspberry Pi (e.g., **Pin 2** or **Pin 4**). 
   * *Note*: The HC-SR501 requires 5V to run its internal voltage regulators, though its output data pin is safely 3.3V (perfect for the Pi).
2. **Ground (`GND`)**: Connect this pin to the breadboard ground rail.
3. **Data (`OUT`)**: Connect this pin to Raspberry Pi **GPIO 5** (physical **Pin 29**).

---

## 💻 Software Explanation

### Pyroelectric Passive Infrared (PIR) Sensors
PIR sensors measure infrared light radiating from objects in their field of view. When an object with a heat signature (like a human or dog) moves past, it changes the IR profile across the sensor's two halves, triggering a digital high pulse on the `OUT` pin.

### Event-Driven Callback Programming
Instead of running a constant `while True` loop that consumes 100% CPU checking the sensor, we use hardware **interrupts**. 

The Linux kernel registers the pin state changes. When GPIO 5 goes HIGH:
1. It pauses the current python execution line.
2. It runs our `trigger_alarm()` callback function.
3. It resumes the main loop.

This is highly efficient and is the standard way to write professional embedded systems code. We use `gpiozero.MotionSensor`'s event property `when_motion` to configure this callback.

---

## 🏃 How to Run the Code

1. Navigate to the Day 6 directory:
   ```bash
   cd ../day06_motion
   ```
2. Run the script:
   ```bash
   python motion_alert.py
   ```
3. The e-Paper display will refresh and show "Status: ARMED".
4. Wave your hand in front of the white dome of the PIR sensor. The LED will flash, a siren melody will play, and the display will show "ALERT: INTRUDER!".
5. Press the physical breadboard button to disarm the system (status text updates to DISARMED, and motion checks are ignored). Press the button again to re-arm.
6. Press `Ctrl + C` to stop.
