from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from app.models.schemas import EventCreate, EventUpdate
from app.security.authentication import current_user
from app.services.event_service import get_events, create_event, update_event, delete_event

router = APIRouter(prefix="/api/events", tags=["events"])

@router.get("")
async def list_events(time_min: datetime = Query(default=None), time_max: datetime = Query(default=None), user=Depends(current_user)):
    start = time_min or datetime.now(timezone.utc) - timedelta(days=1)
    end = time_max or datetime.now(timezone.utc) + timedelta(days=30)
    return {"events": await get_events(user["email"], start, end)}

@router.post("")
async def add_event(payload: EventCreate, user=Depends(current_user)):
    try:
        result = await create_event(user["email"], payload.model_dump())
        if not result["created"]: raise HTTPException(409, detail=result)
        return result
    except PermissionError as exc: raise HTTPException(403, str(exc))
    except ValueError as exc: raise HTTPException(422, str(exc))

@router.patch("/{event_id}")
async def edit_event(event_id: str, payload: EventUpdate, user=Depends(current_user)):
    try:
        result = await update_event(user["email"], event_id, payload.model_dump(exclude_unset=True))
        if not result["updated"]: raise HTTPException(409, detail=result)
        return result
    except LookupError as exc: raise HTTPException(404, str(exc))
    except ValueError as exc: raise HTTPException(422, str(exc))

@router.delete("/{event_id}")
async def remove_event(event_id: str, user=Depends(current_user)):
    return await delete_event(user["email"], event_id)
