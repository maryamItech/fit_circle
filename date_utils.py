
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo
import re

TZ = ZoneInfo("Asia/Damascus")


def today_damascus() -> date:
    return datetime.now(TZ).date()


WEEKDAYS = {
    "monday": 0, "mon": 0, "الاثنين": 0, "الإثنين": 0,
    "tuesday": 1, "tue": 1, "الثلاثاء": 1,
    "wednesday": 2, "wed": 2, "الأربعاء": 2,
    "thursday": 3, "thu": 3, "الخميس": 3,
    "friday": 4, "fri": 4, "الجمعة": 4,
    "saturday": 5, "sat": 5, "السبت": 5,
    "sunday": 6, "sun": 6, "الأحد": 6, "الاحد": 6,
}


def parse_date_expression(
    expression: str | None,
    today: date | None = None
) -> date | None:

    # إذا لم يكن التاريخ نصاً، نرجع None بدلاً من حدوث خطأ
    if not isinstance(expression, str) or not expression.strip():
        return None

    today = today or today_damascus()
    s = expression.strip().lower()

    # بعد بكرا
    if any(x in s for x in ("بعد بكرا", "بعد غد", "day after tomorrow")):
        return today + timedelta(days=2)

    # بكرا
    if any(x in s for x in ("بكرا", "غدا", "غداً", "tomorrow")):
        return today + timedelta(days=1)

    # اليوم
    if any(x in s for x in ("اليوم", "today")):
        return today

    # YYYY-MM-DD
    m = re.search(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b", s)
    if m:
        try:
            return date(
                int(m.group(1)),
                int(m.group(2)),
                int(m.group(3))
            )
        except ValueError:
            return None

    # DD/MM/YYYY
    m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", s)
    if m:
        try:
            return date(
                int(m.group(3)),
                int(m.group(2)),
                int(m.group(1))
            )
        except ValueError:
            return None

    # أقرب يوم أسبوع
    for name, weekday in sorted(
        WEEKDAYS.items(),
        key=lambda x: -len(x[0])
    ):
        if name in s:
            days_ahead = (weekday - today.weekday()) % 7
            return today + timedelta(days=days_ahead)

    return None


def normalize_time(value: str | None) -> str | None:
    if not value:
        return None

    s = value.strip().lower().replace(".", ":")
    s = s.replace("صباحاً", "صباح").replace("صباحًا", "صباح")
    s = s.replace("مساءً", "مساء").replace("مساءا", "مساء")

    m = re.fullmatch(
        r"(\d{1,2})(?::(\d{2}))?\s*(صباح|مساء|am|pm)?",
        s
    )

    if not m:
        return None

    hour = int(m.group(1))
    minute = int(m.group(2) or 0)
    suffix = m.group(3)

    if minute > 59 or hour > 24 or (hour == 24 and minute != 0):
        return None

    if suffix in ("مساء", "pm") and hour < 12:
        hour += 12
    elif suffix in ("صباح", "am") and hour == 12:
        hour = 0

    if hour > 23:
        return None

    return f"{hour:02d}:{minute:02d}"
