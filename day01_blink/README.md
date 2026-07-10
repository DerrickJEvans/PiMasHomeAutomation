# Day 1: Hello World of Hardware (Blinking LED)

Today, we will set up our first basic circuit and write a Python script to blink a Light Emitting Diode (LED).

---

## 🔌 Required Components
1. **Red LED** (x1)
2. **220Ω Resistor** (x1) (Color bands: Red-Red-Brown-Gold)
3. **Solderless Breadboard** (x1)
4. **Male-to-Female Jumper Wires** (x2)
5. **Raspberry Pi Zero** (with power supply)

---

## 🛠️ Wiring Instructions

We want to build a loop where electrical current flows out of a Raspberry Pi GPIO pin, through the LED (lighting it up), and back to the Pi's Ground pin.

1. **Connect Ground**: Connect a female-to-male jumper wire from a Raspberry Pi Ground (`GND`) pin (e.g., **Pin 39** or **Pin 6**) to the blue negative (`-`) power rail on your breadboard.
2. **Mount the LED**: Insert the LED into the breadboard. 
   * **Note**: LEDs are directional. The **longer leg** is the positive terminal (anode). The **shorter leg** (and the flat edge of the plastic bulb) is the negative terminal (cathode).
3. **Current-Limiting Resistor**: Connect one end of the 220Ω resistor to the negative leg of the LED, and the other end to the breadboard's ground rail.
   * *Why?* Without a resistor, the LED will draw too much electrical current from the Pi and burn out!
4. **Connect Control Pin**: Connect a jumper wire from Raspberry Pi **GPIO 16** (which is physical **Pin 36**) to the positive leg of the LED.

### Pi Zero GPIO Pin Reference
```
                             [ o o ] Pin 34 (GND)
              Pin 36 (GPIO 16)[ o o ] Pin 35 (GPIO 19)
                             [ o o ] Pin 38 (GPIO 20)
              Pin 39 (GND)    [ o o ] Pin 40 (GPIO 21)
```

---

## 💻 Software Explanation

We use the library `gpiozero` because it is simple and powerful. Instead of manually setting pin modes and registries, we can create an `LED` object and use simple commands like `.on()`, `.off()`, and `.blink()`.

### Code Walkthrough
We initialize our LED with `led = LED(16)`. Inside a `while True` loop, we call `led.on()`, pause for 1 second with `time.sleep(1)`, and call `led.off()`.

---

## 🏃 How to Run the Code

1. Navigate to this directory on your Pi:
   ```bash
   cd day01_blink
   ```
2. Activate your virtual environment if not already active:
   ```bash
   source ../env/bin/activate
   ```
3. Run the script:
   ```bash
   python blink.py
   ```
4. Press `Ctrl + C` in your terminal to stop the script.
