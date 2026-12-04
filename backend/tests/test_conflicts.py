from datetime import datetime
from zoneinfo import ZoneInfo
from app.services.conflict_engine import overlaps, find_conflicts
tz = ZoneInfo("Asia/Kolkata")

def test_overlap():
    assert overlaps(datetime(2026,12,4,14,0,tzinfo=tz), datetime(2026,12,4,15,0,tzinfo=tz),
                    datetime(2026,12,4,14,30,tzinfo=tz), datetime(2026,12,4,15,30,tzinfo=tz))

def test_back_to_back_is_allowed():
    assert not overlaps(datetime(2026,12,4,14,0,tzinfo=tz), datetime(2026,12,4,15,0,tzinfo=tz),
                        datetime(2026,12,4,15,0,tzinfo=tz), datetime(2026,12,4,16,0,tzinfo=tz))

def test_exclude_current_event():
    events=[{"id":"e1","start":"2026-12-04T14:00:00+05:30","end":"2026-12-04T15:00:00+05:30"}]
    assert not find_conflicts(datetime(2026,12,4,14,0,tzinfo=tz), datetime(2026,12,4,15,0,tzinfo=tz), events, "e1")
