
import os
import json
import re

from dotenv import load_dotenv
from google import genai
from google.genai import types


# Load API key and model from .env
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

if not API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY is missing. Add it to the .env file."
    )

client = genai.Client(api_key=API_KEY)


SYSTEM_PROMPT = """
You are a booking information extractor for FitCircle,
a sports field booking assistant in Damascus, Syria.

Extract booking details from one customer message.
The message may be Syrian Arabic, English, or mixed.

Return ONLY one valid JSON object.
Do not explain. Do not include markdown or reasoning.
Use null for information that is missing or unclear.

The JSON must contain exactly these keys:

{
  "sport": null,
  "area": null,
  "date_expression": null,
  "start_time": null,
  "duration_minutes": null,
  "players": null,
  "language": "ar"
}

Rules:

1. sport:
Use one of:
"football", "padel", "basketball", "tennis",
"volleyball", "other", or null.

2. area:
Use one of:
"Mezzeh", "Malki", "Abu Rummaneh",
"Kafr Sousa", "Baramkeh", "other", or null.

3. date_expression:
Preserve the date phrase from the customer's message.
Examples:
"بكرا" -> "بكرا"
"tomorrow" -> "tomorrow"
"next Friday" -> "next Friday"
Do NOT calculate the actual date.
Use null if no date was mentioned.

4. start_time:
Return a 24-hour time string in HH:MM format only
when the time is clear.
Examples:
"17:00", "19:30", "08:00".
If AM/PM is ambiguous, return null.
Do not invent a time.

5. duration_minutes:
Return an integer number of minutes.
Examples:
"ساعة" -> 60
"ساعة ونص" -> 90
"ساعتين" -> 120
Use null if missing.

6. players:
Return the number of players as an integer.
Use null if missing.

7. language:
Use "ar" for Arabic,
"en" for English,
"mixed" for mixed Arabic and English.

Do not calculate availability.
Do not confirm a booking.
Do not invent missing information.
"""


EXPECTED_KEYS = [
    "sport",
    "area",
    "date_expression",
    "start_time",
    "duration_minutes",
    "players",
    "language",
]


def extract_booking(message: str) -> dict:
    """
    Extract booking information from a customer message.
    Returns a dictionary with the exact keys expected by src.main.
    """

    if not isinstance(message, str) or not message.strip():
        raise ValueError("Customer message cannot be empty.")

    response = client.models.generate_content(
        model=MODEL,
        contents=message,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            response_mime_type="application/json",
            temperature=0,
            max_output_tokens=500,
        ),
    )

    raw = response.text

    if not raw:
        raise ValueError(
            f"Gemini returned an empty response. Model: {MODEL}"
        )

    # Remove markdown code fences if the model ever returns them.
    raw = raw.strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Gemini returned invalid JSON: {raw}"
        ) from error

    if not isinstance(data, dict):
        raise ValueError("Gemini response must be a JSON object.")

    # Support the old key name if a response uses "date".
    if "date_expression" not in data and "date" in data:
        data["date_expression"] = data["date"]

    # Keep only the keys expected by the rest of the project.
    booking = {
        key: data.get(key)
        for key in EXPECTED_KEYS
    }

    # Validate basic types.
    if booking["duration_minutes"] is not None:
        try:
            booking["duration_minutes"] = int(
                booking["duration_minutes"]
            )
        except (ValueError, TypeError):
            booking["duration_minutes"] = None

    if booking["players"] is not None:
        try:
            booking["players"] = int(booking["players"])
        except (ValueError, TypeError):
            booking["players"] = None

    # Make sure language always has a value.
    if booking["language"] not in ["ar", "en", "mixed"]:
        if re.search(r"[\u0600-\u06FF]", message):
            booking["language"] = "ar"
        else:
            booking["language"] = "en"

    return booking
