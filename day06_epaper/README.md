# Day 6: E-Paper Display (SPI Graphics & Climate Dashboard)

Today, we add the centerpiece display: a premium **2.9" e-Paper display module** with a Pi HAT. We will learn how to interface via SPI and render our local DHT11 climate readings onto a paper-like dashboard while keeping our NeoPixel color thermometer running.

---

## 🔌 Required Components
1. **Day 5 Setup**
2. **2.9" e-Paper Display Module with Raspberry Pi HAT**
3. **SPI Connection Cable/HAT Interface** (usually snaps directly onto the Pi Zero's 40-pin header)

---

## 🛠️ Wiring Instructions

Most e-Paper modules come with a HAT that slots directly onto the Raspberry Pi Zero's 40-pin GPIO header. If you are using jumper wires instead, connect as follows:

| E-Paper Pin | Wire Color | Raspberry Pi Zero Pin | GPIO Number | Description |
|---|---|---|---|---|
| **VCC** | Red | Pin 17 (3.3V) | - | Power |
| **GND** | Black | Pin 14 (GND) | - | Ground |
| **DIN** | Blue | Pin 19 (MOSI) | GPIO 10 | SPI Data Input |
| **CLK** | Yellow | Pin 23 (SCLK) | GPIO 11 | SPI Clock |
| **CS** | Orange | Pin 24 (CE0) | GPIO 8 | Chip Select |
| **DC** | Green | Pin 22 | GPIO 25 | Data / Command Control |
| **RST** | White | Pin 11 | GPIO 17 | Hardware Reset |
| **BUSY** | Purple | Pin 18 | GPIO 24 | Busy Status Output |

*Note: Since the e-Paper HAT uses GPIO 17 and 24, our other components (LED on GPIO 16, Button on 27, Buzzer on 22, NeoPixel Ring on 18, and DHT11 on 4) are completely conflict-free and do not need to be rewired!*

---

## 💻 Software Explanation

### SPI (Serial Peripheral Interface)
SPI is a high-speed synchronous serial communication protocol. It utilizes a clock pin (`SCLK`) to sync data bits, a data line (`MOSI`), and chip select (`CS`) to select the device.

### Integrating Display & NeoPixels
We write a clean, unified Python script that:
1. Polls the DHT11 climate sensor.
2. Updates the active arc and colors on the WS2812B NeoPixel Ring.
3. Renders a beautiful layout (Header bar, temperature, humidity) onto an image canvas using Python's `Pillow` library, and pushes it to the e-Paper display.

---

## 🏃 How to Run the Code

1. Navigate to the Day 6 directory:
   ```bash
   cd ../day06_epaper
   ```
2. Run the script with `sudo` (required for NeoPixel DMA access):
   ```bash
   sudo ../env/bin/python display_stats.py
   ```
3. Watch the display render the layout, while the NeoPixel Ring indicates comfort levels.
4. **No hardware?** The script runs in Mock Mode, outputting `epaper_output.png` and printing pixel values to the console.
5. Press `Ctrl + C` to stop.
