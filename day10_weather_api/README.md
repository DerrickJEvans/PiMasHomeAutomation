# Day 10: Fetching the Cloud (Weather API & Forecast Ring)

Today, we connect our dashboard to the internet using the OpenWeatherMap API. We will fetch live outdoor climate data for our city, display it side-by-side with our indoor sensors on the e-Paper screen, and map the forecast to color patterns on our NeoPixel Ring!

---

## 🔌 Required Components
1. **Day 9 Setup**
2. **Built-in WiFi Connection**
3. **Free OpenWeatherMap API Key** (Refer to root README setup)

---

## 💻 Software Explanation

### Mapping Weather to Lights
Instead of just static colors, we will animate our NeoPixel Ring to reflect the sky outside:
* ☀️ **Sunny / Clear**: The ring glows a solid warm **Yellow** `(150, 100, 0)`.
* 🌧️ **Rain / Drizzle**: The ring pulses a gentle **Blue** up and down to mimic raindrops falling.
* ☁️ **Cloudy / Mist**: The ring glows a dim **Gray-White** `(100, 100, 100)`.
* ❄️ **Snow**: The ring animates a spinning **Cyan** pixel representing rotating snowflakes.
* 🌌 **Clear Night**: The ring glows a soft **Purple/Indigo** `(40, 0, 120)`.

---

## 🏃 How to Run the Code

1. Navigate to the Day 10 directory:
   ```bash
   cd ../day10_weather_api
   ```
2. Run the script with `sudo` (required for NeoPixel DMA access), passing your API key and city as environment variables:
   ```bash
   API_KEY="your_api_key_here" CITY="New York" sudo -E ../env/bin/python weather_fetch.py
   ```
   *(The `-E` flag tells `sudo` to preserve your current environment variables so the script can access your `API_KEY` and `CITY` values).*
3. If you don't have an API key yet, run it without any variables, and the script will cycle through each weather simulation mode automatically.
4. Press `Ctrl + C` to stop.
