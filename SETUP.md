# Daycare Calendar Scanner — Setup Guide

## Prerequisites

- Python 3.11+
- An Anthropic API key (from console.anthropic.com)
- A Google account with Google Calendar

---

## Step 1: Google Cloud Project Setup

### 1a. Create a new project

1. Go to https://console.cloud.google.com
2. Click the project dropdown at the top → **New Project**
3. Name it `Daycare Calendar` → click **Create**
4. Make sure the new project is selected in the dropdown

### 1b. Enable the Google Calendar API

1. In the left sidebar, go to **APIs & Services → Library**
2. Search for `Google Calendar API`
3. Click it → click **Enable**

### 1c. Configure the OAuth consent screen

1. Go to **APIs & Services → OAuth consent screen**
2. Select **External** → click **Create**
3. Fill in:
   - App name: `Daycare Calendar Scanner`
   - User support email: your email
   - Developer contact email: your email
4. Click **Save and Continue** through the remaining steps (no need to add scopes manually)
5. On the **Test users** page, click **Add Users** and add your own Google email
6. Click **Save and Continue**

### 1d. Create OAuth credentials

1. Go to **APIs & Services → Credentials**
2. Click **Create Credentials → OAuth client ID**
3. Application type: **Desktop app**
4. Name: `Daycare Calendar`
5. Click **Create**
6. Click **Download JSON** on the confirmation dialog
7. Rename the downloaded file to `credentials.json`
8. Move it into the `daycare-calendar/` folder (same folder as `app.py`)

---

## Step 2: Install Dependencies

```bash
cd daycare-calendar
pip install -r requirements.txt
```

---

## Step 3: Set Your Anthropic API Key

```bash
export ANTHROPIC_API_KEY="your-key-here"
```

To make this permanent, add it to your `~/.zshrc` or `~/.bash_profile`.

---

## Step 4: Run the App

```bash
python app.py
```

On first run, a browser window will open asking you to sign in with Google and grant calendar access. After you approve, a `token.json` file is saved — you won't need to log in again.

Then open http://localhost:5000 in your browser.

---

## How It Works

1. **Upload** a photo of the daycare's paper calendar
2. **Claude AI** reads the image and extracts all events, identifying which days require you to send/bring something
3. A dedicated **Daycare** calendar is created in Google Calendar (Flamingo pink)
4. All events are added in **Flamingo colour**
5. Days requiring action get **two notifications**:
   - 2 days before (at midnight)
   - Evening before at 6pm

---

## Timezone

The calendar defaults to `America/Toronto`. To change it, edit line 42 of `google_calendar.py`:

```python
"timeZone": "America/Toronto",  # update to your timezone
```

Common options: `America/Vancouver`, `America/Chicago`, `America/New_York`, `Europe/London`

---

## Troubleshooting

**"credentials.json not found"** — Make sure the file is in the `daycare-calendar/` folder.

**"Access blocked: This app's request is invalid"** — Go back to the OAuth consent screen and confirm your email is added as a test user.

**Events added but no reminders showing** — Check that your Google Calendar notification settings aren't overriding popup notifications.

**Claude can't read the calendar** — Ensure the photo is well-lit and in focus. Lay the calendar flat and shoot from directly above.
