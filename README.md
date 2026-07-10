# 🎄 12 Days of PiMas: IoT Home Companion (e-Paper Edition)

Welcome to the **12 Days of PiMas**! This repository is a step-by-step, 12-day curriculum designed for high school students (and hobbyists of all ages) to build a fully functional, desktop-friendly **IoT Smart Home Companion** using a Raspberry Pi Zero (W or 2 W).

Each day introduces a single new electronic component, explains a core software/hardware engineering concept, and integrates directly with the code from previous days.

---

## 🛠️ The Final Project: What We Are Building
By Day 12, you will have a complete desktop smart station that:
* **Monitors Room Climate**: Tracks indoor temperature and humidity.
* **Outputs Beautiful RGB Color**: Uses a **WS2812B 8-NeoPixel Ring** to provide visual status (temperature color scale, spinning loading rings, rotating red-and-blue police beacons for security, and auto-nightlight glow).
* **Displays a Custom UI**: Uses a premium, low-power **2.9" e-Paper display** to show graphs, local stats, and custom themes (Light Mode vs. Dark Mode).
* **Shows Real-time Weather**: Connects to the internet to pull live forecasts for your city.
* **Acts as a Security System**: Uses a motion sensor to sound an alarm, flash the NeoPixel ring, and alert your smartphone (via Discord/Telegram).
* **Features an Analog Gauge**: Uses a servo motor to control a physical needle showing the temperature level.
* **Has a Web Interface**: Hosts a local Flask web page, allowing you to monitor values and change the color of the NeoPixel Ring using an **RGB color wheel** from your phone!
* **Is Beautifully Packaged**: Housed in a custom craft cardboard or 3D-printed enclosure with a circular viewing port for the NeoPixel Ring.

---

## 📋 Bill of Materials & Components

| Day | Component | Key Concept | Estimated Cost |
|---|---|---|---|
| **Base** | Raspberry Pi Zero W or Zero 2 W (with headers) | Linux, SSH Setup | ~$15.00 |
| **Day 1** | Red LED, 220Ω Resistor, Breadboard, Jumper wires | GPIO Outputs, circuits | ~$3.00 |
| **Day 2** | Tactile Push Button | GPIO Inputs, debouncing | ~$0.50 |
| **Day 3** | Passive Piezo Buzzer | PWM (Pulse Width Modulation) | ~$1.00 |
| **Day 4** | WS2812B 8-NeoPixel Ring | Addressable RGB, DMA, Colorspace | ~$2.50 |
| **Day 5** | DHT11 Temperature & Humidity Sensor | Single-wire communication | ~$2.00 |
| **Day 6** | 2.9" e-Paper Display Module (with Pi HAT) | SPI Protocol, e-ink physics | ~$18.00 |
| **Day 7** | HC-SR501 PIR Motion Sensor | Hardware interrupts | ~$1.50 |
| **Day 8** | Photoresistor (LDR) & 1µF Capacitor | RC timing, analog-to-digital | ~$0.80 |
| **Day 9** | SG90 Micro Servo Motor | Angles, duty cycles | ~$2.00 |
| **Day 10** | Internet access (Built-in WiFi) | HTTP requests, API keys | Free |
| **Day 11** | Flask Web Server & RGB Color Picker | Web interface, color control | Free |
| **Day 12** | Cardboard/Crafts OR 3D Filament | Packaging, Alerts & Webhooks | ~$0.00 - $3.00 |

---

## 🚀 Raspberry Pi Initial Setup Guide

### 1. Flash the SD Card
1. Download the [Raspberry Pi Imager](https://www.raspberrypi.com/software/).
2. Insert your micro SD card into your computer.
3. Choose **Raspberry Pi OS (Legacy, 32-bit) Lite** (highly recommended for performance on Pi Zero) or **Raspberry Pi OS (64-bit)**.
4. Click the gear icon (Settings) and configure:
   * **Host Name**: `pimas.local`
   * **Enable SSH**: Set a username and password.
   * **Configure Wireless LAN**: Enter your home WiFi SSID and password.
5. Write/flash the OS.

### 2. Connect via SSH
Insert the SD card into your Pi Zero, power it up, and open a terminal on your computer. Connect via SSH:
```bash
ssh username@pimas.local
```

### 3. Enable SPI and I2C Protocols
The e-Paper display and other sensors require SPI/I2C communication. Enable them:
```bash
sudo raspi-config
```
1. Navigate to **Interface Options**.
2. Select **SPI** and choose **Yes** to enable it.
3. Select **I2C** and choose **Yes** to enable it.
4. Finish and reboot the Pi (`sudo reboot`).

### 4. Install System Dependencies & Setup Python
After logging back in, install the essential build dependencies (necessary for compiler plugins used by NeoPixel libraries):
```bash
sudo apt update
sudo apt install -y python3-pip python3-venv git libopenjp2-7 libtiff6 python3-pil gcc make python3-dev
```

Navigate to your workspace directory, create a virtual environment, and activate it:
```bash
python3 -m venv env
source env/bin/activate
```

Install the project libraries:
```bash
pip install --upgrade pip
pip install gpiozero rpi.gpio adafruit-circuitpython-dht requests Flask Pillow spidev rpi_ws281x adafruit-circuitpython-neopixel
```

---

## 📅 Day-by-Day Tutorials

* **[Day 1: Hello World of Hardware (Blinking LED)](./day01_blink/)**
* **[Day 2: User Input (The Button Toggle)](./day02_button/)**
* **[Day 3: Play a Tune (Passive Buzzer)](./day03_buzzer/)**
* **[Day 4: Addressable RGB (WS2812B NeoPixel Ring)](./day04_neopixel/)**
* **[Day 5: Sensing the Room (Climate Sensor)](./day05_dht11/)**
* **[Day 6: e-Paper Display (SPI Graphics)](./day06_epaper/)**
* **[Day 7: Intruder Alert! (Motion Sensor)](./day07_motion/)**
* **[Day 8: Ambient UI & Nightlight (Capacitor Charging)](./day08_light_sensor/)**
* **[Day 9: The Physical Gauge (Servo Motor)](./day09_servo/)**
* **[Day 10: Fetching the Cloud (Internet Weather API)](./day10_weather_api/)**
* **[Day 11: Hosting a Local Dashboard (Flask Web Server)](./day11_web_server/)**
* **[Day 12: Crafting the Companion & System Integration](./day12_final/)**
