import os
from datetime import datetime
from flask import Flask, render_template, request, jsonify
from calendar_parser import parse_calendar_image
from google_calendar import get_calendar_service, get_or_create_daycare_calendar, add_events_to_calendar

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024  # 20MB max upload

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp", "heic", "heif", "pdf"}


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def index():
    current_year = datetime.now().year
    return render_template("index.html", current_year=current_year)


@app.route("/process", methods=["POST"])
def process():
    if "calendar_image" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    file = request.files["calendar_image"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type. Please upload a PNG, JPG, GIF, or WebP image."}), 400

    year = request.form.get("year", str(datetime.now().year))
    try:
        year = int(year)
    except ValueError:
        return jsonify({"error": "Invalid year"}), 400

    image_bytes = file.read()

    # Step 1: Parse calendar with Claude
    try:
        parsed = parse_calendar_image(image_bytes, year)
    except Exception as e:
        return jsonify({"error": f"Failed to parse calendar: {str(e)}"}), 500

    if not parsed or not parsed.events:
        return jsonify({"error": "No events found in the calendar image. Please ensure the image is clear and try again."}), 400

    # Step 2: Add to Google Calendar
    try:
        service = get_calendar_service()
        calendar_id = get_or_create_daycare_calendar(service)
        results = add_events_to_calendar(service, calendar_id, parsed)
    except Exception as e:
        return jsonify({"error": f"Failed to add events to Google Calendar: {str(e)}"}), 500

    successful = [r for r in results if r.get("success")]
    failed = [r for r in results if not r.get("success")]
    action_required = [r for r in successful if r.get("action_required")]

    return jsonify({
        "month": parsed.month,
        "year": parsed.year,
        "total_events": len(results),
        "successful": len(successful),
        "failed": len(failed),
        "action_required_count": len(action_required),
        "events": results,
    })


if __name__ == "__main__":
    if not os.path.exists("credentials.json"):
        print("ERROR: credentials.json not found.")
        print("Please follow the setup instructions in SETUP.md")
        exit(1)

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("ERROR: ANTHROPIC_API_KEY environment variable not set.")
        exit(1)

    app.run(debug=True, port=8080)
