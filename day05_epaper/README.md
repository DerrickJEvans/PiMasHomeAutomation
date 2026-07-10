# Day 5: E-Paper Display (SPI Graphics)

Today we connect the centerpiece of our project: a premium **2.9" e-Paper display module** with a Pi HAT. We will learn how to interface via SPI and render custom text and shapes.

---

## 🔌 Required Components
1. **Day 4 Setup**
2. **2.9" e-Paper Display Module with Raspberry Pi HAT** (e.g., Waveshare 2.9inch e-Paper HAT)
3. **SPI Connection Cable/HAT Interface** (usually snaps directly onto the Pi Zero's 40-pin header)

---

## 🛠️ Wiring Instructions

Most e-Paper modules come with a HAT that slots directly onto the Raspberry Pi Zero's 40-pin GPIO header. If you are using jumper wires instead, connect as follows:

| E-Paper Pin | Wire Color | Raspberry Pi Zero Pin | GPIO Number | Description |
|---|---|---|---|---|
| **VCC** | Red | Pin 1 or 17 (3.3V) | - | Power |
| **GND** | Black | Pin 6, 9, or 14 (GND) | - | Ground |
| **DIN** | Blue | Pin 19 (MOSI) | GPIO 10 | SPI Data Input |
| **CLK** | Yellow | Pin 23 (SCLK) | GPIO 11 | SPI Clock |
| **CS** | Orange | Pin 24 (CE0) | GPIO 8 | Chip Select |
| **DC** | Green | Pin 22 | GPIO 25 | Data / Command Control |
| **RST** | White | Pin 11 | GPIO 17 | Hardware Reset |
| **BUSY** | Purple | Pin 18 | GPIO 24 | Busy Status Output |

*Note: If you plug the HAT directly onto the header, it automatically connects these pins. Ensure you move your Day 1-4 jumper wires to unused GPIO pins if there is a conflict!*

---

## 💻 Software Explanation

### The Serial Peripheral Interface (SPI) Protocol
SPI is a high-speed synchronous serial data link. Unlike single-wire (DHT11) or I2C (where devices share wires), SPI uses a dedicated **Master Out Slave In (MOSI)** line, a **Serial Clock (SCLK)** to align bits, and a **Chip Select (CS)** line to tell the display "I am talking to you now."

### How E-Paper Works
Electronic paper displays use microcapsules containing charged black and white pigments suspended in fluid. Applying a voltage moves the pigments to the surface, creating a static, paper-like display.
* **Pro**: Zero power consumption when showing a static image. You can unplug the Pi, and the image stays forever!
* **Con**: Slow refresh rates. Redrawing the whole screen takes 1–2 seconds and involves visual flashes (full refresh) to prevent "ghosting" (relics of past images).

---

## 🏃 How to Run the Code

1. Navigate to the Day 5 directory:
   ```bash
   cd ../day05_epaper
   ```
2. If you are using physical hardware, install the official Waveshare Python library:
   ```bash
   pip install waveshare-epaper
   ```
3. Run the script:
   ```bash
   python display_stats.py
   ```
4. **No hardware?** No problem! The script detects if the library is missing and runs in **Mock Mode**, saving the display output to a file named `epaper_output.png` in the current folder so you can preview the design.
