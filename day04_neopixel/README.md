# Day 4: Addressable RGB (WS2812B NeoPixel Ring)

Today, we introduce one of the most exciting components in physical computing: addressable RGB LEDs! We will connect an **8-NeoPixel Ring** and write code to run circular color patterns like a spinning rainbow loading wheel.

---

## 🔌 Required Components
1. **Day 3 Setup**
2. **WS2812B 8-NeoPixel Ring** (x1)
3. **Male-to-Male Jumper Wires** (x2)
4. **Male-to-Female Jumper Wire** (x1)

---

## 🛠️ Wiring Instructions

Keep all existing components wired up. We will connect the NeoPixel Ring:

1. **Power (`VCC` or `5V`)**: Connect this pin to a **5V** pin on the Raspberry Pi (e.g., **Pin 2** or **Pin 4**).
   * *Note*: WS2812B LEDs require 5V to display colors at correct brightness and color balance.
2. **Ground (`GND`)**: Connect this pin to the breadboard ground rail.
3. **Data Input (`DIN` or `DI`)**: Connect this pin to Raspberry Pi **GPIO 18** (physical **Pin 12**) using a male-to-female jumper wire.

---

## 💻 Software Explanation

### Addressable LEDs
Standard LEDs are simple: power them, and they light up a single color. If you connect them in series, they all turn on together.

NeoPixels are different: each LED in the ring has a tiny built-in microchip. This allows us to control the color and brightness of **every individual LED** independently using a single data wire.

### The WS2812B Protocol
To update the ring, the Pi Zero sends a high-speed data stream of pulses at 800,000 bits per second. 
* The first LED reads the first 24 bits of color data (8 bits Red, 8 bits Green, 8 bits Blue—supporting over 16 million colors!).
* It locks that color in, and passes the remaining bits to the second LED, which does the same.
* Because the timing of these pulses must be accurate down to nanoseconds, the code uses the Raspberry Pi's internal **DMA (Direct Memory Access)** controller on **GPIO 18** to generate the pulses.

### Sudo Permissions
Because the `neopixel` library accesses the Pi's internal DMA hardware channels directly, Python scripts controlling NeoPixels **must be run with root privileges (using `sudo`)**.

---

## 🏃 How to Run the Code

1. Navigate to the Day 4 directory:
   ```bash
   cd ../day04_neopixel
   ```
2. Run the script using `sudo` to grant hardware DMA access:
   ```bash
   sudo ../env/bin/python neopixels.py
   ```
   *(Running `sudo ../env/bin/python` ensures the script runs with root permissions while still using the libraries installed in your virtual environment).*
3. Watch the ring spin in a smooth rainbow animation!
4. **No hardware?** The script runs in Mock Mode, printing the RGB tuples to the terminal console so you can see how the colors shift.
5. Press `Ctrl + C` to stop.
