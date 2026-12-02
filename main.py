
import re
import unicodedata
from datetime import date, datetime, timedelta

from src.llm_extractor import extract_booking
from src.date_utils import (
    parse_date_expression,
    normalize_time,
    today_damascus,
)
from src.availability import (
    load_availability,
    generate_availability,
    find_matches,
    find_alternatives,
)
from src.response_generator import (
    missing_field,
    followup,
    make_response,
)


# --------------------------------------------------
# Text normalization
# --------------------------------------------------

def clean_text(value) -> str:
    """Normalize Arabic and English text for flexible matching."""

    if value is None:
        return ""

    text = str(value).strip().lower()

    # Remove Arabic diacritics
    text = re.sub(r"[\u064B-\u065F\u0670]", "", text)

    # Normalize Arabic letters
    text = text.replace("أ", "ا")
    text = text.replace("إ", "ا")
    text = text.replace("آ", "ا")
    text = text.replace("ى", "ي")
    text = text.replace("ة", "ه")

    # Normalize whitespace
    text = re.sub(r"\s+", " ", text)

    return text


def normalize_digits(value):
    """Convert Arabic-Indic digits to English digits."""

    if value is None:
        return None

    text = str(value)

    digit_map = str.maketrans(
        "٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹",
        "01234567890123456789"
    )

    return text.translate(digit_map)


# --------------------------------------------------
# Flexible sport normalization
# --------------------------------------------------

def normalize_sport(value):

    if value is None:
        return None

    text = clean_text(value)

    sport_aliases = {
        "football": [
            "football",
            "soccer",
            "كرت قدم",
            "كره قدم",
            "كرة القدم",
            "فوتبول",
            "قدم",
            "ملعب قدم",
        ],

        "padel": [
            "padel",
            "بادل",
            "بادل تنس",
            "تنس بادل",
        ],

        "basketball": [
            "basketball",
            "كرة سلة",
            "كره سله",
            "سلة",
            "باسكت",
        ],

        "tennis": [
            "tennis",
            "تنس",
        ],

        "volleyball": [
            "volleyball",
            "كرة طائرة",
            "كره طائره",
            "طائرة",
        ],
    }

    for canonical, aliases in sport_aliases.items():

        for alias in aliases:

            if clean_text(alias) in text:
                return canonical

    if text in {
        "other",
        "اخرى",
        "رياضه اخرى",
        "رياضة أخرى",
    }:
        return "other"

    # Preserve unknown values rather than inventing a sport
    return str(value).strip()


# --------------------------------------------------
# Flexible area normalization
# --------------------------------------------------

def normalize_area(value):

    if value is None:
        return None

    text = clean_text(value)

    area_aliases = {
        "Mezzeh": [
            "mezzeh",
            "mazzeh",
            "المزه",
            "مزه",
            "المزة",
            "مزة",
        ],

        "Malki": [
            "malki",
            "المالكي",
            "مالكي",
        ],

        "Abu Rummaneh": [
            "abu rummaneh",
            "abu rumaneh",
            "ابو رمانه",
            "ابو رمانة",
            "أبو رمانة",
        ],

        "Kafr Sousa": [
            "kafr sousa",
            "kafrsousa",
            "كفرسوسه",
            "كفر سوسة",
            "كفر سوسه",
        ],

        "Baramkeh": [
            "baramkeh",
            "برامكه",
            "برامكة",
            "البرامكه",
            "البرامكة",
        ],
    }

    for canonical, aliases in area_aliases.items():

        for alias in aliases:

            if clean_text(alias) in text:
                return canonical

    if text in {
        "other",
        "اخرى",
        "منطقه اخرى",
        "منطقة أخرى",
    }:
        return "other"

    return str(value).strip()


# --------------------------------------------------
# Flexible number conversion
# --------------------------------------------------

def normalize_number(value):
    """
    Convert common numeric formats into integers.
    Gemini normally returns integers, but this also handles strings.
    """

    if value is None:
        return None

    if isinstance(value, bool):
        return None

    if isinstance(value, int):
        return value

    text = normalize_digits(value)
    text = str(text).strip()

    if text.isdigit():
        return int(text)

    arabic_numbers = {
        "واحد": 1,
        "واحدة": 1,
        "اثنين": 2,
        "اتنين": 2,
        "ثلاثة": 3,
        "تلاتة": 3,
        "اربعة": 4,
        "أربعة": 4,
        "خمسة": 5,
        "ستة": 6,
        "سبعة": 7,
        "ثمانية": 8,
        "تسعة": 9,
        "عشرة": 10,
        "عشره": 10,
        "نصف": 0.5,
        "نص": 0.5,
    }

    text_clean = clean_text(text)

    if text_clean in arabic_numbers:
        return arabic_numbers[text_clean]

    return None


# --------------------------------------------------
# Date parsing
# --------------------------------------------------

def parse_booking_date(date_expression):
    """
    Convert the date expression returned by Gemini
    into a Python date object safely.
    """

    if not isinstance(date_expression, str):
        return None

    date_expression = date_expression.strip()

    if not date_expression:
        return None

    try:
        parsed = parse_date_expression(date_expression)

    except (ValueError, TypeError, AttributeError):
        return None

    if isinstance(parsed, datetime):
        return parsed.date()

    if isinstance(parsed, date):
        return parsed

    if isinstance(parsed, str):

        parsed = parsed.strip()

        if not parsed:
            return None

        try:
            return date.fromisoformat(parsed)

        except ValueError:
            return None

    return None


# --------------------------------------------------
# Booking processing
# --------------------------------------------------

def process_message(message: str) -> dict:

    # 1. Extract booking information using Gemini
    extracted = extract_booking(message)

    language = extracted.get("language") or "ar"

    # Support both new and old date key names
    date_expression = (
        extracted.get("date_expression")
        or extracted.get("date")
    )

    # 2. Normalize extracted values
    booking = {
        "sport": normalize_sport(
            extracted.get("sport")
        ),

        "area": normalize_area(
            extracted.get("area")
        ),

        "date": None,

        "start_time": normalize_time(
            extracted.get("start_time")
        ),

        "duration_minutes": normalize_number(
            extracted.get("duration_minutes")
        ),

        "players": normalize_number(
            extracted.get("players")
        ),

        "language": language,
    }

    # 3. Parse date safely
    requested_date = parse_booking_date(
        date_expression
    )

    if requested_date is not None:
        booking["date"] = requested_date.isoformat()

    # 4. Ask for missing information
    missing = missing_field(booking)

    if missing:

        response = followup(
            missing,
            language
        )

        return {
            "message": message,
            "booking": booking,
            "response": response,
        }

    # 5. Validate date
    today = today_damascus()

    # Make sure today is a date object
    if isinstance(today, datetime):
        today = today.date()

    if not isinstance(today, date):
        today = date.fromisoformat(str(today))

    requested_date = date.fromisoformat(
        booking["date"]
    )

    # Demo availability covers today through the next 6 days
    last_available_date = today + timedelta(days=6)

    if not today <= requested_date <= last_available_date:

        if language == "en":
            response = (
                "Please choose a date within "
                "the next seven days."
            )

        else:
            response = (
                "اختاري تاريخ ضمن الأيام "
                "السبعة القادمة لو سمحتي."
            )

        return {
            "message": message,
            "booking": booking,
            "response": response,
        }

    # 6. Load availability and search
    data = load_availability()

    matches = find_matches(
        booking,
        data
    )

    # If there are no exact matches, search alternatives
    alternatives = []

    if not matches:

        alternatives = find_alternatives(
            booking,
            data
        )

    # 7. Generate the response in customer's language
    response = make_response(
        booking,
        matches,
        alternatives
    )

    return {
        "message": message,
        "booking": booking,
        "response": response,
    }


# --------------------------------------------------
# Console application
# --------------------------------------------------

def main():

    # Generate fictional availability for the demo
    generate_availability()

    print(
        "FitCircle demo assistant. "
        "Type 'exit' to quit."
    )

    while True:

        message = input(
            "\nCustomer: "
        ).strip()

        if message.lower() in {
            "exit",
            "quit",
        }:
            print("Goodbye!")
            break

        if not message:
            continue

        try:

            result = process_message(message)

            print("\nExtracted JSON:")
            print(result["booking"])

            print("\nAssistant:")
            print(result["response"])

        except Exception as exc:

            print("\nError:", exc)


if __name__ == "__main__":
    main()
