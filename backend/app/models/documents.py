from datetime import datetime, timezone

def audit_document(action, actor_email, event_id, details=None):
    return {"action": action, "actor_email": actor_email, "event_id": event_id,
            "details": details or {}, "created_at": datetime.now(timezone.utc)}
