from fastapi import APIRouter, Depends
from app.models.schemas import ConflictCheck
from app.security.authentication import current_user
from app.services.event_service import check_conflict
router = APIRouter(prefix="/api/conflicts", tags=["conflicts"])

@router.post("/check")
async def check(payload: ConflictCheck, user=Depends(current_user)):
    return await check_conflict(user["email"], payload.start, payload.end, payload.timezone)
