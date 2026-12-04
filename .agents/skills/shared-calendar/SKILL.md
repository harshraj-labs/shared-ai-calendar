---
name: shared-calendar
description: Manage shared calendar events using connected MCP tools.
---
- Use the calendar tools for reads and writes; never claim success unless the tool confirms it.
- Use ISO-8601 datetimes with explicit offsets.
- Before booking or rescheduling, call the tool; the backend checks conflicts.
- If a conflict is returned, explain the conflicting event and owner, offer returned alternatives, and wait for the user's choice.
- List events first if the target event is ambiguous.
- Confirm successful create, update or delete operations from tool results.
