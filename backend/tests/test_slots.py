from datetime import datetime
from zoneinfo import ZoneInfo
from app.services.slot_finder import suggest_slots

def test_returns_multiple_slots():
    tz=ZoneInfo("Asia/Kolkata")
    events=[{"id":"x","start":"2026-12-04T15:00:00+05:30","end":"2026-12-04T16:00:00+05:30"}]
    slots=suggest_slots(datetime(2026,12,4,14,0,tzinfo=tz),60,events,"Asia/Kolkata")
    assert len(slots)>=2
