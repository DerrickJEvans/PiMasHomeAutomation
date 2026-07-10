# Day 3: Play a Tune (Passive Buzzer)

Today, we will add audio feedback to our device by wiring a passive piezo buzzer and programming it to play a holiday chime using Pulse Width Modulation (PWM).

---

## 🔌 Required Components
1. **Day 2 Setup** (LED on GPIO 16, Button on GPIO 27)
2. **Passive Piezo Buzzer** (x1)
3. **Male-to-Female Jumper Wire** (x1)
4. **Male-to-Male Jumper Wire** (x1)

---

## 🛠️ Wiring Instructions

Keep your existing LED and Button connections. We will add the buzzer:

1. **Mount the Buzzer**: Insert the passive piezo buzzer into the breadboard.
   * **Note**: Buzzers have polarity. The top side usually has a "+" sign marking the positive leg. The negative leg is shorter.
2. **Ground the Buzzer**: Connect the negative leg of the buzzer to the ground rail (`-`) on your breadboard.
3. **Connect to Pi**: Connect the positive leg of the buzzer to Raspberry Pi **GPIO 22** (physical **Pin 15**) using a male-to-female jumper wire.

---

## 💻 Software Explanation

### Active vs. Passive Buzzers
* **Active Buzzers**: Have a built-in sound-generating chip. You give them a steady DC voltage, and they immediately beep at a single fixed tone.
* **Passive Buzzers**: Do not have an internal chip. To make sound, you must send an alternating electrical signal (AC waves). By changing the speed (frequency) of this signal, you can vibrate the piezo crystal at different rates to create different musical notes.

### Pulse Width Modulation (PWM)
We use the Pi's internal timer to rapidly switch GPIO 22 on and off. The speed of this oscillation defines the pitch. For example, vibrating the pin 440 times per second ($440\text{ Hz}$) outputs the musical note **A4**.

We use `gpiozero.TonalBuzzer`, which simplifies notes by letting us write name strings like `'E5'` or `'G5'` directly!

---

## 🏃 How to Run the Code

1. Navigate to the Day 3 directory:
   ```bash
   cd ../day03_buzzer
   ```
2. Run the script:
   ```bash
   python buzzer_melody.py
   ```
3. Press the button. The LED will toggle, and the buzzer will play a snippet of "Jingle Bells"!
4. Press `Ctrl + C` to stop.
