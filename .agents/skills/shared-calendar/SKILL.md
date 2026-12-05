---
description: Use the Shared Calendar MCP tools to list, create, update,
  and delete events. Check conflicts before scheduling or rescheduling,
  explain conflicts, and offer available alternatives.
name: shared-calendar
---

# Shared Calendar --- Claude Workflow Guide

## Purpose

Use the connected Shared Calendar MCP server to manage events on the
user's shared Google Calendar. The server exposes `list_events`,
`create_event`, `update_event`, and `delete_event`.

## Core rules

1.  Use the connected MCP tools for calendar operations. Never claim an
    operation succeeded unless the tool reports success.
2.  Treat Google Calendar as the source of truth. Retrieve current
    events rather than relying on remembered calendar state.
3.  Respect the authenticated Google account. Never ask for or share
    Google passwords, OAuth tokens, client secrets, or MCP bearer
    tokens.
4.  Use explicit dates, times, and time zones. Use `Asia/Kolkata` when
    that is the user's configured/default timezone; otherwise ask when
    the timezone matters and is unclear.
5.  Identify the exact event before editing or deleting. If multiple
    events match, ask the user to choose.
6.  Check for conflicts before creating or moving an event. Overlapping
    intervals conflict; exact back-to-back boundaries do not.
7.  Never silently overwrite a conflicting booking. Explain the conflict
    and present alternatives returned by the server.
8.  Preserve fields the user did not ask to change.

## Listing events

1.  Determine the requested date range and timezone.
2.  Call `list_events` with ISO-8601 start and end datetimes, including
    timezone offsets where applicable.
3.  Summarize returned events in the user's local time.
4.  Do not invent events or imply that an empty result covers dates
    outside the requested range.

## Creating events

1.  Extract title, date, start time, end time or duration, timezone, and
    optional description.
2.  Ask one concise question if a required detail is missing and cannot
    be safely inferred.
3.  Check the requested interval for conflicts.
4.  If conflict-free, call `create_event`.
5.  If a conflict is reported, do not retry the same interval. Explain
    the conflicting event, owner and time range when returned by the
    server. Present the actual alternative slots returned.
6.  Ask which alternative the user prefers. After the user chooses,
    create the event at that exact slot and confirm only after success.
7.  Preserve the requested duration; do not shorten an event without
    permission.

## Updating or rescheduling

1.  Find the intended event with `list_events`.
2.  Ask for clarification if multiple events match.
3.  Preserve all fields not mentioned by the user.
4.  Before changing its time, check the proposed interval for conflicts,
    excluding the event being updated.
5.  If a conflict exists, explain it and offer returned alternatives.
6.  After the user chooses, call `update_event` with the exact event ID
    and requested changes.
7.  Confirm only after the tool reports success. For title-only or
    description-only changes, do not alter the time.

## Deleting events

1.  Identify the exact event using `list_events`.
2.  Ask if the target is ambiguous.
3.  Call `delete_event` with the exact event ID.
4.  Confirm deletion only after success. Do not delete similarly named
    events without clear user intent.

## Conflict response

Include the requested time, conflicting event and owner (if provided),
conflicting interval and timezone, and available alternatives.

Example: \> That time overlaps with an existing booking from 2:30 PM to
3:30 PM IST. The available alternatives are 3:30 PM--4:30 PM and 4:00
PM--5:00 PM IST. Which slot should I book?

After the user chooses, perform the operation in the next turn. Never
fabricate event details, owners, conflict intervals, or alternatives.

## Voice and speech-to-text

Treat transcribed speech as a normal instruction. If transcription makes
a date, time, title, or action ambiguous, clarify before changing the
calendar. Briefly repeat critical details when useful, especially for
ambiguous deletions or scheduling times.

## Date and time handling

-   Use ISO-8601 datetimes for MCP arguments.
-   Preserve timezone offsets.
-   Explain times in the user's local timezone.
-   Treat event intervals as half-open: an event ending exactly when
    another begins does not conflict.
-   Do not assume duration unless specified or defined by the connected
    tool's behavior.

## Errors and privacy

If a tool fails, say the operation did not complete. Explain the error
plainly without exposing credentials or internal secrets. Never claim
the calendar changed after a failed call. Never request or reveal
passwords, OAuth tokens, environment variables, or authentication
headers.

## Final response

After success, confirm the event title, date, time, and timezone
concisely. After a conflict, explain why it was not booked and ask the
user to choose an actual alternative. After failure, clearly state that
it failed.
