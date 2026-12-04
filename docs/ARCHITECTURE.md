# Architecture
Google Calendar is the event source of truth. MongoDB stores encrypted OAuth credentials and audit logs. Browser calls use Google OAuth session cookies; MCP calls use per-user bearer tokens mapped server-side to Google account emails. Both interfaces call the same service layer.
Conflict intervals are half-open `[start,end)`, so back-to-back events are allowed. All datetimes must be timezone-aware.
The asyncio lock protects one process only. Multi-instance production requires distributed locking/reservations. Calendar check-then-insert is not atomic against external writers.
