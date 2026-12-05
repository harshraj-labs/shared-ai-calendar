
"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import CalendarView from "@/components/CalendarView";
import EventModal, { type FormValue } from "@/components/EventModal";
import Navbar from "@/components/Navbar";
import { api } from "@/lib/api";
import { localInput, asOffset } from "@/lib/utils";
import type { CalendarEvent } from "@/types/calendar";

type ModalState = {
  event?: CalendarEvent;
  start?: Date;
  end?: Date;
};

const emptyDraft: FormValue = {
  summary: "",
  start: "",
  end: "",
  timezone: "Asia/Kolkata",
  description: "",
};

export default function CalendarPage() {
  const [email, setEmail] = useState("");
  const [events, setEvents] = useState<CalendarEvent[]>([]);
  const [modal, setModal] = useState<ModalState | null>(null);
  const [draft, setDraft] = useState<FormValue>(emptyDraft);
  const [error, setError] = useState<any>(null);
  const [message, setMessage] = useState("");

  const router = useRouter();

  const load = useCallback(async () => {
    const response = await api.events();
    setEvents(response.events);
  }, []);

  useEffect(() => {
    let active = true;

    async function initialize() {
      try {
        const user = await api.me();
        if (!active) return;

        setEmail(user.email);
        await load();
      } catch {
        if (active) router.push("/");
      }
    }

    initialize();

    return () => {
      active = false;
    };
  }, [load, router]);

  useEffect(() => {
    const interval = setInterval(() => {
      load().catch(() => {});
    }, 5000);

    return () => clearInterval(interval);
  }, [load]);

  function openModal(value: ModalState) {
    setError(null);
    setMessage("");
    setModal(value);

    if (value.event) {
      setDraft({
        summary: value.event.summary,
        start: localInput(value.event.start),
        end: localInput(value.event.end),
        timezone: value.event.timezone || "Asia/Kolkata",
        description: value.event.description || "",
      });
    } else if (value.start) {
      setDraft({
        ...emptyDraft,
        start: localInput(value.start.toISOString()),
        end: localInput(
          (value.end ||
            new Date(value.start.getTime() + 60 * 60 * 1000)
          ).toISOString()
        ),
      });
    } else {
      setDraft(emptyDraft);
    }
  }

  function closeModal() {
    setModal(null);
    setError(null);
  }

  async function save(value: FormValue) {
    setError(null);
    setMessage("");

    const payload = {
      summary: value.summary,
      start: asOffset(value.start),
      end: asOffset(value.end),
      timezone: value.timezone,
      description: value.description,
    };

    try {
      if (modal?.event) {
        await api.update(modal.event.id, payload);
      } else {
        await api.create(payload);
      }

      closeModal();
      await load();
      setMessage("Calendar updated.");
    } catch (err: any) {
      try {
        const parsed = JSON.parse(err.message);

        if (parsed.conflict !== undefined) {
          setError(parsed);
          return;
        }
      } catch {
        // Not a JSON conflict response.
      }

      setError({ message: err.message || "Something went wrong." });
    }
  }

  function chooseAlternative(slot: any) {
    // Preserve the title and description. Change only the time.
    setDraft((current) => ({
      ...current,
      start: localInput(slot.start),
      end: localInput(slot.end),
      timezone: slot.timezone || current.timezone,
    }));

    setError(null);
  }

  async function remove() {
    if (!modal?.event) return;
    if (!confirm("Delete this event?")) return;

    try {
      await api.remove(modal.event.id);
      closeModal();
      await load();
      setMessage("Event deleted.");
    } catch (err: any) {
      setError({ message: err.message || "Could not delete event." });
    }
  }

  return (
    <main className="page">
      <Navbar
        email={email}
        onLogout={async () => {
          await api.logout();
          router.push("/");
        }}
      />

      <div className="header">
        <div>
          <h1>Shared calendar</h1>
          <p>External changes refresh automatically. Working Hours: 9AM - 6PM</p>
        </div>

        <div className="row">
          <button className="btn secondary" onClick={() => load()}>
            Refresh
          </button>

          <button
            className="btn"
            onClick={() =>
              openModal({
                start: new Date(),
                end: new Date(Date.now() + 60 * 60 * 1000),
              })
            }
          >
            + New event
          </button>
        </div>
      </div>

      {message && <div className="notice">{message}</div>}

      <CalendarView
        events={events}
        onCreate={(start, end) => openModal({ start, end })}
        onSelect={(event) => openModal({ event })}
      />

      {modal && (
        <>
          <EventModal
            key={modal.event?.id || "new-event"}
            value={draft}
            onChange={setDraft}
            onSubmit={save}
            onCancel={closeModal}
            error={error}
            onSelectAlternative={chooseAlternative}
            isEditing={Boolean(modal.event)}
          />

          {modal.event && (
            <button
              className="btn danger"
              style={{
                position: "fixed",
                bottom: 24,
                right: 24,
                zIndex: 1100,
              }}
              onClick={remove}
            >
              Delete selected event
            </button>
          )}
        </>
      )}
    </main>
  );
}
