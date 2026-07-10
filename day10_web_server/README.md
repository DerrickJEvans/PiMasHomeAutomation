# Day 10: Hosting a Local Dashboard (Flask Web Server)

Today, we will turn our Raspberry Pi Zero into a web server! We will write a Python program using the Flask framework to host a website on our home network, allowing us to read sensor data and control the LED and Buzzer from a smartphone or computer.

---

## 🔌 Required Components
1. **Day 8/9 Setup**
2. **Raspberry Pi connected to local network (WiFi)**

---

## 💻 Software Explanation

### What is a Web Server?
A web server is a software service that listens for requests coming from a network (like the internet or your home WiFi) and responds by sending back files—usually HTML, CSS, and images.

### Flask Web Framework
[Flask](https://flask.palletsprojects.com/) is a lightweight web framework for Python. It allows us to bind URL paths (e.g. `http://pimas.local/`) to Python functions using **routes**. 

When a user visits a route:
1. The Pi executes the Python function associated with that URL.
2. The function interacts with the hardware (e.g., toggles a pin).
3. The function returns a rendered **HTML Template** containing the updated web layout.

---

## 🛠️ Folder Structure
Flask expects templates to be stored in a folder called `templates` relative to your script.

```
day10_web_server/
├── server.py             # Main Flask server
└── templates/
    └── index.html        # HTML layout file
```

---

## 🏃 How to Run the Code

1. Navigate to the Day 10 directory:
   ```bash
   cd ../day10_web_server
   ```
2. Run the server:
   ```bash
   python server.py
   ```
3. Look at the terminal output. It will say:
   `* Running on http://192.168.X.X:5000/` (your Pi's local IP address).
4. On your smartphone or computer connected to the **same WiFi**, open a browser and go to that address (e.g. `http://192.168.1.50:5000` or `http://pimas.local:5000`).
5. You will see a beautiful dashboard! Click the buttons on your phone to toggle the physical LED and hear the buzzer chime.
6. Press `Ctrl + C` in the Pi terminal to shut down the server.
