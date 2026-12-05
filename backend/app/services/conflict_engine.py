
from datetime import datetime

def overlaps(start_a, end_a, start_b, end_b):
    values = (start_a, end_a, start_b, end_b)

    if any(v.tzinfo is None or v.utcoffset() is None for v in values):
        raise ValueError("All datetimes must be timezone-aware")

    if start_a >= end_a or start_b >= end_b:
        raise ValueError("Event start must be before event end")

    return start_a < end_b and start_b < end_a

def find_conflicts(start, end, events, exclude_event_id=None):
    conflicts = []

    for event in events:
        if event.get("id") == exclude_event_id:
            continue

        event_start = datetime.fromisoformat(
            event["start"].replace("Z", "+00:00")
        )
        event_end = datetime.fromisoformat(
            event["end"].replace("Z", "+00:00")
        )

        if overlaps(start, end, event_start, event_end):
            conflicts.append(event)

    return conflicts