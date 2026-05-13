# Daycare Calendar Scanner

A web app that reads a photo or PDF of your child's daycare monthly calendar and automatically adds all events to a dedicated Google Calendar — in Flamingo pink, with smart reminders for days you need to send something in.

## Features

- 📸 Upload a photo or PDF of the paper calendar
- 🤖 AI (Claude) reads and extracts all events
- 📅 Creates a dedicated **Daycare** Google Calendar
- 🌸 All events added in **Flamingo** colour
- 🔔 Action-required days (bring snack, pajama day, show & tell, etc.) get **3 automatic reminders**:
  - 9pm, two days before
  - 6pm, the evening before
  - 7:30am, the morning of

## Setup

### Requirements

- Python 3.9+
- An [Anthropic API key](https://console.anthropic.com)
- A Google account with Google Calendar

### 1. Clone the repo

```bash
git clone https://github.com/archiword/Daycare-Calendar-App.git
cd Daycare-Calendar-App
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set your Anthropic API key

```bash
export ANTHROPIC_API_KEY="your-key-here"
```

### 4. Set up Google Calendar access

Follow the step-by-step instructions in [SETUP.md](SETUP.md) to create a Google Cloud project, enable the Calendar API, and download your `credentials.json` file.

### 5. Run the app

```bash
python app.py
```

Then open **http://127.0.0.1:8080** in your browser.

On first run a browser window will open asking you to sign in with Google — after that you're good to go.

## Monthly Usage

Each month when you get the new daycare calendar:

1. `cd` into the project folder and run `python app.py`
2. Open **http://127.0.0.1:8080**
3. Upload a photo or PDF of the calendar
4. Done — events appear in Google Calendar within seconds

## Tech Stack

- [Flask](https://flask.palletsprojects.com/) — web server
- [Anthropic Claude](https://www.anthropic.com/) — AI vision to read the calendar
- [Google Calendar API](https://developers.google.com/calendar) — create events and reminders
