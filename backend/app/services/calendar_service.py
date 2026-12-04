from datetime import datetime
from googleapiclient.discovery import build
from app.config import settings
from app.services.oauth_service import get_user_credentials

def _service(email):
    return build("calendar", "v3", credentials=get_user_credentials(email), cache_discovery=False)

def _iso(dt):
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError("Datetime must be timezone-aware")
    return dt.isoformat()

def list_events(email, time_min, time_max):
    result = _service(email).events().list(
        calendarId=settings.google_calendar_id, timeMin=_iso(time_min), timeMax=_iso(time_max),
        singleEvents=True, orderBy="startTime", maxResults=2500
    ).execute()
    output = []
    for item in result.get("items", []):
        start, end = item.get("start", {}).get("dateTime"), item.get("end", {}).get("dateTime")
        if not start or not end:
            continue
        private = item.get("extendedProperties", {}).get("private", {})
        output.append({
            "id": item["id"], "summary": item.get("summary", "(untitled)"),
            "description": item.get("description", ""), "start": start, "end": end,
            "timezone": item.get("start", {}).get("timeZone", "UTC"),
            "creator_email": private.get("creator_email") or item.get("creator", {}).get("email", "Unknown"),
            "html_link": item.get("htmlLink"), "status": item.get("status")
        })
    return output

def create_event(email, payload):
    body = {
        "summary": payload["summary"], "description": payload.get("description", ""),
        "start": {"dateTime": _iso(payload["start"]), "timeZone": payload.get("timezone", "Asia/Kolkata")},
        "end": {"dateTime": _iso(payload["end"]), "timeZone": payload.get("timezone", "Asia/Kolkata")},
        "extendedProperties": {"private": {"creator_email": email}}
    }
    item = _service(email).events().insert(calendarId=settings.google_calendar_id, body=body).execute()
    return {"id": item["id"], "summary": item.get("summary"), "start": item["start"].get("dateTime"),
            "end": item["end"].get("dateTime"), "creator_email": email, "html_link": item.get("htmlLink")}

def update_event(email, event_id, payload):
    service = _service(email)
    old = service.events().get(calendarId=settings.google_calendar_id, eventId=event_id).execute()
    private = old.get("extendedProperties", {}).get("private", {})
    private.setdefault("creator_email", old.get("creator", {}).get("email", email))
    body = {"extendedProperties": {"private": private}}
    if payload.get("summary") is not None: body["summary"] = payload["summary"]
    if payload.get("description") is not None: body["description"] = payload["description"]
    if payload.get("start") is not None:
        body["start"] = {"dateTime": _iso(payload["start"]), "timeZone": payload.get("timezone") or "Asia/Kolkata"}
    if payload.get("end") is not None:
        body["end"] = {"dateTime": _iso(payload["end"]), "timeZone": payload.get("timezone") or "Asia/Kolkata"}
    item = service.events().patch(calendarId=settings.google_calendar_id, eventId=event_id, body=body).execute()
    return {"id": item["id"], "summary": item.get("summary"), "start": item.get("start", {}).get("dateTime"),
            "end": item.get("end", {}).get("dateTime"), "creator_email": private.get("creator_email")}

def delete_event(email, event_id):
    _service(email).events().delete(calendarId=settings.google_calendar_id, eventId=event_id).execute()
    return {"deleted": True, "id": event_id}
