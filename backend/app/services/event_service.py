import asyncio
from datetime import timedelta
from app.services import calendar_service
from app.services.conflict_engine import find_conflicts
from app.services.slot_finder import suggest_slots
from app.repositories.audit_repository import write_audit
from app.models.documents import audit_document

# Single-process guard only; replace with a distributed lock for multi-instance deployment.
write_lock = asyncio.Lock()

async def get_events(email, start, end):
    return await asyncio.to_thread(calendar_service.list_events, email, start - timedelta(days=1), end + timedelta(days=1))

async def check_conflict(email, start, end, timezone_name="Asia/Kolkata", exclude_id=None):
    events = await get_events(email, start, end)
    conflicts = find_conflicts(start, end, events, exclude_event_id=exclude_id)
    duration = int((end - start).total_seconds() // 60)
    alternatives = suggest_slots(start, duration, events, timezone_name) if conflicts else []
    return {"conflict": bool(conflicts), "conflicts": conflicts, "alternative_slots": alternatives}

async def create_event(email, payload):
    if payload["end"] <= payload["start"]:
        raise ValueError("Event end must be after start")
    async with write_lock:
        result = await check_conflict(email, payload["start"], payload["end"], payload.get("timezone", "Asia/Kolkata"))
        if result["conflict"]: return {"created": False, **result}
        event = await asyncio.to_thread(calendar_service.create_event, email, payload)
        write_audit(audit_document("create", email, event["id"], event))
        return {"created": True, "event": event}

async def update_event(email, event_id, payload):
    async with write_lock:
        from datetime import datetime, timezone
        events = await asyncio.to_thread(calendar_service.list_events, email,
            datetime.now(timezone.utc) - timedelta(days=365), datetime.now(timezone.utc) + timedelta(days=365))
        old = next((x for x in events if x["id"] == event_id), None)
        if not old: raise LookupError("Event not found")
        start = payload.get("start") or datetime.fromisoformat(old["start"].replace("Z", "+00:00"))
        end = payload.get("end") or datetime.fromisoformat(old["end"].replace("Z", "+00:00"))
        if end <= start: raise ValueError("Event end must be after start")
        check = await check_conflict(email, start, end, payload.get("timezone", old.get("timezone", "Asia/Kolkata")), event_id)
        if check["conflict"]: return {"updated": False, **check}
        event = await asyncio.to_thread(calendar_service.update_event, email, event_id, payload)
        write_audit(audit_document("update", email, event_id, payload))
        return {"updated": True, "event": event}

async def delete_event(email, event_id):
    result = await asyncio.to_thread(calendar_service.delete_event, email, event_id)
    write_audit(audit_document("delete", email, event_id))
    return result
