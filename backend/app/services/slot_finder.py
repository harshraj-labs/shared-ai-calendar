from datetime import datetime, timedelta, time
from zoneinfo import ZoneInfo
from app.services.conflict_engine import overlaps

def suggest_slots(requested_start, duration_minutes, events, timezone_name="Asia/Kolkata",
                  working_start=9, working_end=18, limit=5):
    if duration_minutes <= 0:
        raise ValueError("duration_minutes must be positive")
    tz = ZoneInfo(timezone_name)
    local_start = requested_start.astimezone(tz)
    cursor = datetime.combine(local_start.date(), time(working_start), tzinfo=tz)
    day_end = datetime.combine(local_start.date(), time(working_end), tzinfo=tz)
    if cursor < local_start:
        mins = int((local_start - cursor).total_seconds() // 60)
        cursor += timedelta(minutes=((mins + 29) // 30) * 30)
    duration = timedelta(minutes=duration_minutes)
    busy = []
    for event in events:
        s = datetime.fromisoformat(event["start"].replace("Z", "+00:00")).astimezone(tz)
        e = datetime.fromisoformat(event["end"].replace("Z", "+00:00")).astimezone(tz)
        busy.append((s, e))
    found = []
    while cursor + duration <= day_end:
        end = cursor + duration
        if all(not overlaps(cursor, end, s, e) for s, e in busy):
            found.append({"start": cursor.isoformat(), "end": end.isoformat(), "timezone": timezone_name})
            if len(found) >= limit: break
        cursor += timedelta(minutes=30)
    return found
