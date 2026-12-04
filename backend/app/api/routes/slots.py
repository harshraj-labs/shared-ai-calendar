from datetime import timedelta
from fastapi import APIRouter, Depends, Query
from app.security.authentication import current_user
from app.services.event_service import get_events
from app.services.slot_finder import suggest_slots
router = APIRouter(prefix="/api/slots", tags=["slots"])

@router.get("/suggest")
async def suggest(start, duration_minutes: int = Query(60, ge=15, le=480),
                  timezone_name: str = Query("Asia/Kolkata", alias="timezone"), user=Depends(current_user)):
    from datetime import datetime
    start_dt = datetime.fromisoformat(start)
    events = await get_events(user["email"], start_dt, start_dt + timedelta(days=1))
    return {"alternative_slots": suggest_slots(start_dt, duration_minutes, events, timezone_name)}
