# Day 2: User Input (The Button Toggle)

Now we will make our project interactive! Today we add a push button to toggle our LED on and off.

---

## 🔌 Required Components
1. **Day 1 Setup** (LED on GPIO 16)
2. **Tactile Push Button** (x1)
3. **Male-to-Female Jumper Wire** (x1)
4. **Male-to-Male Jumper Wire** (x1)

---

## 🛠️ Wiring Instructions

Keep your LED circuit wired exactly as it was in Day 1 (GPIO 16, Pin 36). We will add the button to a new circuit on the breadboard:

1. **Mount the Button**: Place the tactile push button on the breadboard so it straddles the center dividing channel.
2. **Ground the Button**: Connect one leg of the button to the negative (`-`) ground rail on your breadboard using a male-to-male jumper wire.
3. **Connect to Pi**: Connect the other leg of the button (on the opposite side of the channel) to Raspberry Pi **GPIO 27** (physical **Pin 13**) using a male-to-female jumper wire.

---

## 💻 Software Explanation

### Pull-Up Resistors
When a GPIO pin is configured as an input, it behaves like an electrical antenna. If it is not connected to anything, it will fluctuate randomly between high (3.3V) and low (0V) due to electromagnetic noise. This is called a **floating pin**.

To fix this, we configure the Pi to activate an internal **pull-up resistor**. This pulls the voltage up to 3.3V (HIGH) by default. When we press the button, it bridges the pin to the Ground rail (0V), forcing the pin state to LOW. Therefore:
* Button **Not Pressed** = Input reads `True` (HIGH/3.3V)
* Button **Pressed** = Input reads `False` (LOW/0V)

### Debouncing
Inside the push button, metal contacts bounce against each other for a fraction of a millisecond when pressed. To Python, this looks like the button is pressed 10 times in a microsecond! We configure `bounce_time=0.05` (50 milliseconds) to filter out these bounces.

---

## 🏃 How to Run the Code

1. Navigate to the Day 2 directory:
   ```bash
   cd ../day02_button
   ```
2. Run the script:
   ```bash
   python button_toggle.py
   ```
3. Press the physical button to toggle the LED state. Press `Ctrl + C` to stop.
