# Day 11: Real-time Notifications (Telegram/Discord Webhooks)

Today we make our home companion a true security hub by configuring it to send a push notification to our phone (via Discord or Telegram) when the motion sensor is triggered. We will also learn how to protect secret API keys using environment variables.

---

## 🔌 Required Components
1. **Day 6 Setup** (PIR sensor on GPIO 5)
2. **Internet Connection** (WiFi)
3. **A free Discord account** (or Telegram)

---

## 🛠️ Discord Webhook Setup Guide

We will use a Discord Webhook, which allows our Pi Zero to post messages instantly to a Discord text channel.

1. **Create a Server**: Open Discord and click the "+" icon on the left to create your own free personal server.
2. **Channel Settings**: Next to a text channel (e.g., `#general`), click the Gear icon (Edit Channel).
3. **Integrations**: Select **Integrations** on the left menu, then click **Webhooks**.
4. **Create Webhook**: Click **Create Webhook** or **New Webhook**. Name your bot (e.g., "PiMas Security") and choose the channel.
5. **Copy Webhook URL**: Click **Copy Webhook URL**. It will look something like this:
   `https://discord.com/api/webhooks/123456789/ABCDEFG...`
   * **IMPORTANT**: Keep this URL secret! Anyone who has it can send messages to your server.

---

## 💻 Software Explanation

### What is a Webhook?
A Webhook is a simple way for an application to send real-time information to another app. It is a user-defined HTTP POST request. Instead of pulling data from an API constantly, the Pi Zero pushes a message payload instantly when an event occurs (e.g., motion detected).

### Cooldown Logic
If you wave your hand in front of the PIR sensor, it will trigger multiple times a second. If our code sent a notification for every trigger, it would spam your Discord server, hitting API rate limits. 

We write a **cooldown algorithm** in Python:
* Record the timestamp (`time.time()`) when a message is sent.
* If motion is detected again, check if at least 30 seconds have passed since the last notification.
* If yes, send the message and update the timestamp. If no, ignore the notification request.

---

## 🏃 How to Run the Code

1. Navigate to the Day 11 directory:
   ```bash
   cd ../day11_notifications
   ```
2. Run the script, passing the copied webhook URL as an environment variable:
   ```bash
   DISCORD_WEBHOOK_URL="your_webhook_url_here" python notification_bot.py
   ```
3. Wave your hand in front of the motion sensor. 
4. Check your Discord client on your phone or PC. You will see an instant alert from your Pi Zero!
5. Press `Ctrl + C` to stop.
