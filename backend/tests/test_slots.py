from datetime import datetime
from zoneinfo import ZoneInfo
from app.services.slot_finder import suggest_slots

def test_returns_multiple_slots():
    tz=ZoneInfo("Asia/Kolkata")
    events=[{"id":"x","start":"2026-12-04T15:00:00+05:30","end":"2026-12-04T16:00:00+05:30"}]
    slots=suggest_slots(datetime(2026,12,4,14,0,tzinfo=tz),60,events,"Asia/Kolkata")
    assert len(slots)>=2

def test_searches_next_day_when_requested_day_is_full():
    tz = ZoneInfo("Asia/Kolkata")

    events = [{
        "id": "busy",
        "start": "2026-12-04T09:00:00+05:30",
        "end": "2026-12-04T18:00:00+05:30",
    }]

    slots = suggest_slots(
        datetime(2026, 12, 4, 9, 0, tzinfo=tz),
        60,
        events,
        "Asia/Kolkata",
        limit=2,
    )

    assert len(slots) == 2
    assert all(slot["start"].startswith("2026-12-05") for slot in slots)


def test_rejects_naive_requested_start():
    import pytest

    with pytest.raises(ValueError):
        suggest_slots(
            datetime(2026, 12, 4, 14, 0),
            60,
            [],
        )
