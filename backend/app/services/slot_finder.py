
from datetime import datetime, timedelta, time
from zoneinfo import ZoneInfo

from app.services.conflict_engine import overlaps


def suggest_slots(
    requested_start,
    duration_minutes,
    events,
    timezone_name="Asia/Kolkata",
    working_start=9,
    working_end=18,
    limit=5,
    max_days=5,
):
    if requested_start.tzinfo is None or requested_start.utcoffset() is None:
        raise ValueError("requested_start must be timezone-aware")

    if duration_minutes <= 0:
        raise ValueError("duration_minutes must be positive")

    if limit <= 0 or max_days <= 0:
        raise ValueError("limit and max_days must be positive")

    if not (0 <= working_start < working_end <= 24):
        raise ValueError("Invalid working hours")

    tz = ZoneInfo(timezone_name)
    local_start = requested_start.astimezone(tz)
    duration = timedelta(minutes=duration_minutes)

    busy = []
    for event in events:
        start = datetime.fromisoformat(
            event["start"].replace("Z", "+00:00")
        ).astimezone(tz)

        end = datetime.fromisoformat(
            event["end"].replace("Z", "+00:00")
        ).astimezone(tz)

        busy.append((start, end))

    found = []

    for day_offset in range(max_days):
        current_date = local_start.date() + timedelta(days=day_offset)

        day_start = datetime.combine(
            current_date, time(working_start), tzinfo=tz
        )
        day_end = datetime.combine(
            current_date, time(working_end), tzinfo=tz
        )

        cursor = day_start

        # On the requested day, don't suggest slots before requested_start.
        if day_offset == 0 and local_start > cursor:
            cursor = local_start

            # Round up to the next 30-minute boundary.
            minutes = cursor.hour * 60 + cursor.minute
            rounded_minutes = ((minutes + 29) // 30) * 30

            cursor = datetime.combine(
                current_date, time(0), tzinfo=tz
            ) + timedelta(minutes=rounded_minutes)

        while cursor + duration <= day_end:
            end = cursor + duration

            has_conflict = any(
                overlaps(cursor, end, busy_start, busy_end)
                for busy_start, busy_end in busy
            )

            if not has_conflict:
                found.append({
                    "start": cursor.isoformat(),
                    "end": end.isoformat(),
                    "timezone": timezone_name,
                })

                if len(found) >= limit:
                    return found

            cursor += timedelta(minutes=30)

    return found
