import json
from datetime import datetime, timedelta
from pathlib import Path
from src.date_utils import today_damascus

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "availability.json"

AREAS = ["Mezzeh", "Malki", "Abu Rummaneh", "Kafr Sousa", "Baramkeh"]
SPORTS = {
    "V001": ["padel"],
    "V002": ["football"],
    "V003": ["basketball"],
    "V004": ["padel", "football"],
    "V005": ["football", "basketball"]
}
TIMES = ["16:00", "17:00", "18:00", "19:00", "20:00"]

def generate_availability(path: Path = DATA_PATH) -> dict:
    """Generate fictional available slots for today and the next 6 days."""
    today = today_damascus()
    venues = []
    for i, area in enumerate(AREAS, start=1):
        venue_id = f"V{i:03d}"
        sports = SPORTS[venue_id]
        slots = []
        for day_offset in range(7):
            day = today + timedelta(days=day_offset)
            for sport in sports:
                for time in TIMES:
                    # Fictional fixed slots; every venue has slots in the next 7 days.
                    capacity = 4 if sport == "padel" else 10
                    hour = int(time[:2])
                    # Some slots are deliberately unavailable to test alternatives.
                    is_available = (day_offset + hour + i) % 4 != 0
                    slots.append({
                        "date": day.isoformat(),
                        "start_time": time,
                        "duration_minutes": 60,
                        "max_players": capacity,
                        "sport": sport,
                        "available": is_available
                    })
        venues.append({
            "venue_id": venue_id,
            "name": f"FitCircle Venue {i}",
            "area": area,
            "sports": sports,
            "slots": slots
        })
    data = {"venues": venues, "note": "Fictional demo availability; not real bookings."}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return data

def load_availability(path: Path = DATA_PATH) -> dict:
    if not path.exists():
        return generate_availability(path)
    return json.loads(path.read_text(encoding="utf-8"))

def find_matches(booking: dict, data: dict | None = None) -> list[dict]:
    data = data or load_availability()
    results = []
    for venue in data["venues"]:
        if booking["area"] and venue["area"] != booking["area"]:
            continue
        if booking["sport"] not in venue["sports"]:
            continue
        for slot in venue["slots"]:
            if not slot["available"]:
                continue
            if slot["sport"] != booking["sport"]:
                continue
            if slot["date"] != booking["date"]:
                continue
            if slot["start_time"] != booking["start_time"]:
                continue
            if slot["duration_minutes"] < booking["duration_minutes"]:
                continue
            if booking["players"] > slot["max_players"]:
                continue
            results.append({**slot, "venue_name": venue["name"], "area": venue["area"],
                            "venue_id": venue["venue_id"]})
    return results

def find_alternatives(booking: dict, data: dict | None = None, limit: int = 3) -> list[dict]:
    data = data or load_availability()
    candidates = []
    requested_minutes = int(booking["start_time"][:2]) * 60 + int(booking["start_time"][3:])
    for venue in data["venues"]:
        if booking["sport"] not in venue["sports"]:
            continue
        for slot in venue["slots"]:
            if not slot["available"] or slot["sport"] != booking["sport"]:
                continue
            if slot["date"] != booking["date"]:
                continue
            if slot["duration_minutes"] < booking["duration_minutes"]:
                continue
            if booking["players"] > slot["max_players"]:
                continue
            slot_minutes = int(slot["start_time"][:2]) * 60 + int(slot["start_time"][3:])
            area_penalty = 0 if venue["area"] == booking["area"] else 100
            score = abs(slot_minutes - requested_minutes) + area_penalty
            candidates.append((score, {**slot, "venue_name": venue["name"],
                                      "area": venue["area"], "venue_id": venue["venue_id"]}))
    candidates.sort(key=lambda x: x[0])
    # unique venue/time entries
    result, seen = [], set()
    for _, item in candidates:
        key = (item["venue_id"], item["start_time"])
        if key not in seen:
            seen.add(key)
            result.append(item)
        if len(result) == limit:
            break
    return result
