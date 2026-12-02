def missing_field(booking: dict) -> str | None:
    required = [
        ("sport", "sport"),
        ("date", "date"),
        ("start_time", "time"),
        ("duration_minutes", "duration"),
        ("players", "players"),
    ]
    for key, label in required:
        if booking.get(key) in (None, ""):
            return label
    return None

def followup(field: str, language: str) -> str:
    if language == "en":
        prompts = {
            "sport": "Which sport would you like to book?",
            "date": "Which day would you like to book?",
            "time": "What start time would you prefer?",
            "duration": "How long would you like to book for?",
            "players": "How many players will join?"
        }
        return prompts[field]
    prompts = {
        "sport": "أي رياضة بدك تحجز؟",
        "date": "أي يوم بدك الحجز؟",
        "time": "أي ساعة بتفضّل؟",
        "duration": "قديش مدة الحجز؟",
        "players": "كم لاعب رح يكونوا؟"
    }
    return prompts[field]

def format_option(item: dict) -> str:
    return f'{item["area"]}، {item["date"]} الساعة {item["start_time"]}'

def make_response(booking: dict, matches: list[dict], alternatives: list[dict]) -> str:
    lang = booking.get("language", "ar")
    if matches:
        item = matches[0]
        if lang == "en":
            return (f"Confirmed (demo): {item['venue_name']} in {item['area']} on "
                    f"{item['date']} at {item['start_time']} for "
                    f"{booking['duration_minutes']} minutes, {booking['players']} players.")
        return (f"تم تأكيد الحجز التجريبي: {item['venue_name']} بمنطقة {item['area']} "
                f"بتاريخ {item['date']} الساعة {item['start_time']} لمدة "
                f"{booking['duration_minutes']} دقيقة، لعدد {booking['players']} لاعبين.")
    if alternatives:
        if lang == "en":
            opts = "; ".join(f"{x['area']} at {x['start_time']}" for x in alternatives)
            return f"No exact match. Closest available options: {opts}."
        opts = "، ".join(f"{x['area']} الساعة {x['start_time']}" for x in alternatives)
        return f"ما لقيت تطابق تام، أقرب الخيارات المتاحة: {opts}."
    if lang == "en":
        return "Sorry, no matching availability or alternatives were found for that request."
    return "للأسف ما لقيت فتحة مناسبة أو بدائل متاحة لهالطلب."
