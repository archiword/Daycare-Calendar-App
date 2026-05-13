import base64
import anthropic
from pydantic import BaseModel
from typing import Optional


class CalendarEvent(BaseModel):
    day: int
    title: str
    action_required: bool
    action_description: Optional[str] = None


class ParsedCalendar(BaseModel):
    month: str
    year: int
    events: list[CalendarEvent]


SYSTEM_PROMPT = """You are an expert at reading paper calendars and extracting structured event data.

When given an image of a monthly calendar, extract ALL events and activities shown.

For each event, determine if it requires a parent/guardian to SEND or BRING something to daycare.
Examples of action-required events:
- "Show and Tell - bring a toy"
- "Pajama Day - wear pajamas"
- "Bake sale - bring cookies"
- "Field trip - bring lunch/permission slip"
- "Crazy hair day - style your hair"
- "Bring a book"
- "Snack day - send in snack for class"

Do NOT mark as action-required:
- Regular scheduled activities (circle time, outdoor play, music class)
- Staff meetings or administrative notes
- Holidays where daycare is closed

Return a JSON object with exactly this structure:
{
  "month": "month name",
  "year": the year as integer,
  "events": [
    {
      "day": day number as integer,
      "title": "short descriptive event name",
      "action_required": true or false,
      "action_description": "what to bring/do, or null if not required"
    }
  ]
}

Only include days that have actual events. Be thorough - check every cell of the calendar."""


def parse_calendar_image(image_bytes: bytes, year: int) -> ParsedCalendar:
    client = anthropic.Anthropic()

    data_b64 = base64.standard_b64encode(image_bytes).decode("utf-8")
    is_pdf = image_bytes[:4] == b'%PDF'

    if is_pdf:
        content_block = {
            "type": "document",
            "source": {
                "type": "base64",
                "media_type": "application/pdf",
                "data": data_b64,
            },
        }
    else:
        # Detect image type from magic bytes
        if image_bytes[:4] == b'\x89PNG':
            media_type = "image/png"
        elif image_bytes[:2] == b'\xff\xd8':
            media_type = "image/jpeg"
        elif image_bytes[:4] == b'GIF8':
            media_type = "image/gif"
        elif image_bytes[:4] == b'RIFF':
            media_type = "image/webp"
        else:
            media_type = "image/jpeg"  # fallback

        content_block = {
            "type": "image",
            "source": {
                "type": "base64",
                "media_type": media_type,
                "data": data_b64,
            },
        }

    response = client.messages.parse(
        model="claude-opus-4-7",
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": [
                    content_block,
                    {
                        "type": "text",
                        "text": f"Please extract all events from this daycare calendar. The year is {year}.",
                    },
                ],
            }
        ],
        output_format=ParsedCalendar,
    )

    return response.parsed_output
