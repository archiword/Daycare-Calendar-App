import os
import calendar
from datetime import date
from typing import Optional
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

SCOPES = ["https://www.googleapis.com/auth/calendar"]
CREDENTIALS_FILE = "credentials.json"
TOKEN_FILE = "token.json"

# Flamingo color for events (Google Calendar colorId 4)
FLAMINGO_COLOR_ID = "4"

# Flamingo hex for the calendar itself
FLAMINGO_BG = "#E67C73"
FLAMINGO_FG = "#000000"

# Reminders for action-required events (minutes before 9:00 AM on event day)
# Google Calendar all-day events count minutes back from 9:00 AM on the event day
REMINDER_2_DAYS_9PM = 2160   # 36 hours before 9am = 9pm two days before
REMINDER_DAY_BEFORE_6PM = 900  # 15 hours before 9am = 6pm the evening before
REMINDER_DAY_OF_730AM = 90   # 90 minutes before 9am = 7:30am on event day


def get_calendar_service():
    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, "w") as token:
            token.write(creds.to_json())

    return build("calendar", "v3", credentials=creds)


def get_or_create_daycare_calendar(service) -> str:
    """Return the calendarId for the 'Daycare' calendar, creating it if needed."""
    calendars = service.calendarList().list().execute()
    for cal in calendars.get("items", []):
        if cal.get("summary") == "Daycare":
            return cal["id"]

    new_cal = service.calendars().insert(body={
        "summary": "Daycare",
        "description": "Events from your daughter's daycare",
        "timeZone": "America/Toronto",  # update to your timezone if needed
    }).execute()

    # Set Flamingo color on the calendar in the user's list
    service.calendarList().patch(
        calendarId=new_cal["id"],
        body={
            "backgroundColor": FLAMINGO_BG,
            "foregroundColor": FLAMINGO_FG,
        },
        colorRgbFormat=True,
    ).execute()

    return new_cal["id"]


def _make_event_body(title: str, event_date: date, action_required: bool,
                     action_description: Optional[str]) -> dict:
    date_str = event_date.isoformat()
    body = {
        "summary": title,
        "start": {"date": date_str},
        "end": {"date": date_str},
        "colorId": FLAMINGO_COLOR_ID,
        "reminders": {"useDefault": False, "overrides": []},
    }

    if action_required:
        if action_description:
            body["description"] = f"Action required: {action_description}"
        body["reminders"]["overrides"] = [
            {"method": "popup", "minutes": REMINDER_2_DAYS_9PM},
            {"method": "popup", "minutes": REMINDER_DAY_BEFORE_6PM},
            {"method": "popup", "minutes": REMINDER_DAY_OF_730AM},
        ]

    return body


def add_events_to_calendar(service, calendar_id: str, parsed_calendar) -> list[dict]:
    """Add all parsed events to Google Calendar. Returns list of results."""
    results = []
    month_num = _month_name_to_number(parsed_calendar.month)

    for event in parsed_calendar.events:
        try:
            event_date = date(parsed_calendar.year, month_num, event.day)
        except ValueError:
            results.append({
                "day": event.day,
                "title": event.title,
                "success": False,
                "error": f"Invalid date: {event.day}/{month_num}/{parsed_calendar.year}",
            })
            continue

        body = _make_event_body(
            title=event.title,
            event_date=event_date,
            action_required=event.action_required,
            action_description=event.action_description,
        )

        try:
            created = service.events().insert(
                calendarId=calendar_id,
                body=body,
            ).execute()
            results.append({
                "day": event.day,
                "title": event.title,
                "action_required": event.action_required,
                "action_description": event.action_description,
                "success": True,
                "event_id": created["id"],
            })
        except HttpError as e:
            results.append({
                "day": event.day,
                "title": event.title,
                "success": False,
                "error": str(e),
            })

    return results


def _month_name_to_number(month_name: str) -> int:
    months = {m.lower(): i for i, m in enumerate(calendar.month_name) if m}
    abbrevs = {m.lower(): i for i, m in enumerate(calendar.month_abbr) if m}
    name = month_name.strip().lower()
    return months.get(name) or abbrevs.get(name[:3]) or int(name)
