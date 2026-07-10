# Day 9: Fetching the Cloud (Internet Weather API)

Today we connect our Smart Home Companion to the internet! We will query an open-source weather database (OpenWeatherMap) using HTTP requests, parse the incoming JSON payload, and compare the current outdoor city weather directly with our indoor room climate values.

---

## 🔌 Required Components
1. **Day 8 Setup**
2. **Built-in WiFi connection** (Raspberry Pi Zero W / 2 W)

---

## 🛠️ Setup Instructions

To query the weather, you need a free API key from OpenWeatherMap:

1. Sign up for a free account at [OpenWeatherMap](https://openweathermap.org/).
2. Once registered, generate a free API Key (under "API keys" tab). 
   * *Note: It can sometimes take up to an hour for a new API key to activate.*
3. Note your key and your city name.

---

## 💻 Software Explanation

### The REST API and JSON
A REST API (Representational State Transfer) is a structured way for web services to exchange data. The Pi sends a standard web address request (HTTP GET) to the weather server:
`https://api.openweathermap.org/data/2.5/weather?q=London&appid=YOUR_API_KEY&units=metric`

The server processes the request and returns a string formatted in **JSON** (JavaScript Object Notation), which maps perfectly to a Python **dictionary**:
```json
{
  "weather": [{"main": "Clouds", "description": "scattered clouds"}],
  "main": {"temp": 12.5, "humidity": 82}
}
```

### Python Requests Library
We use Python's `requests` library to handle the network connection. We wrap the query inside error catching (`requests.exceptions.RequestException`) so that if the WiFi cuts out temporarily, the program doesn't crash.

---

## 🏃 How to Run the Code

1. Navigate to the Day 9 directory:
   ```bash
   cd ../day09_weather_api
   ```
2. Run the script, providing your API key and city as environment variables (so you never hardcode private keys into your code!):
   ```bash
   API_KEY="your_api_key_here" CITY="New York" python weather_fetch.py
   ```
3. The display will update. It will render "Inside:" with your local sensor data and "Outside:" with the internet weather data side-by-side.
4. If you don't have an API key yet, run the script without any parameters, and it will run in **Demo Mode**, using safe dummy weather data.
5. Press `Ctrl + C` to stop.
