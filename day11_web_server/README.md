# Day 11: Hosting a Local Dashboard (Flask Server & RGB Color Picker)

Today, we turn our companion into an interactive web-controlled lamp! We will host a website on our home network, design a web dashboard using HTML and CSS, and add an **RGB Color Picker** so you can change the colors of your NeoPixel Ring in real-time from a smartphone browser.

---

## 🔌 Required Components
1. **Day 10 Setup**
2. **Raspberry Pi connected to local network (WiFi)**

---

## 💻 Software Explanation

### The Hexadecimal Colorspace
In web development, colors are defined using **hexadecimal strings** (e.g., `#FF5733`).
* Hex uses base-16 digits: `0, 1, 2, 3, 4, 5, 6, 7, 8, 9, A, B, C, D, E, F`.
* The string is broken into three 2-digit channels representing Red, Green, and Blue:
  * `#FF0000` = Full Red (`FF` in base-16 is 255 in decimal)
  * `#00FF00` = Full Green
  * `#0000FF` = Full Blue

### Asynchronous Fetch Requests
Instead of reloading the entire web page every time you slide a color slider (which is slow and clunky), we use JavaScript **`fetch()`** requests. 

When you choose a color in the browser color picker:
1. The browser triggers an `onchange` JavaScript event.
2. JavaScript strips the `#` and sends a background web request to the Pi Zero:
   `GET /set_color?hex=FF5733`
3. The Flask route receives the request, parses the hex values into RGB integers, and immediately updates the WS2812B NeoPixel Ring without refreshing the page!

---

## 🛠️ Folder Structure
```
day11_web_server/
├── server.py             # Main Flask server
└── templates/
    └── index.html        # HTML layout with Color Picker
```

---

## 🏃 How to Run the Code

1. Navigate to the Day 11 directory:
   ```bash
   cd ../day11_web_server
   ```
2. Run the server with `sudo` (required for NeoPixel DMA access):
   ```bash
   sudo ../env/bin/python server.py
   ```
3. Open a browser on your smartphone or computer connected to the same WiFi and navigate to:
   `http://192.168.X.X:5000` or `http://pimas.local:5000`
4. Use the HTML color picker input on the dashboard. Drag your cursor across the color wheel, and watch the physical NeoPixel Ring instantly reflect your choice!
5. Press `Ctrl + C` to shut down the server.
