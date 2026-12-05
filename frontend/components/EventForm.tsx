
"use client";

import { useState } from "react";
import type { FormEvent } from "react";

export type FormValue = {
  summary: string;
  start: string;
  end: string;
  timezone: string;
  description: string;
};

type EventFormProps = {
  value: FormValue;
  onChange: (value: FormValue) => void;
  onSubmit: (value: FormValue) => Promise<void>;
  onCancel: () => void;
};

export default function EventForm({
  value,
  onChange,
  onSubmit,
  onCancel,
}: EventFormProps) {
  const [busy, setBusy] = useState(false);

  function update(field: keyof FormValue, fieldValue: string) {
    onChange({
      ...value,
      [field]: fieldValue,
    });
  }

  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setBusy(true);

    try {
      await onSubmit(value);
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit}>
      <label className="field">
        Title
        <input
          required
          value={value.summary}
          onChange={(e) => update("summary", e.target.value)}
        />
      </label>

      <label className="field">
        Start
        <input
          required
          type="datetime-local"
          value={value.start}
          onChange={(e) => update("start", e.target.value)}
        />
      </label>

      <label className="field">
        End
        <input
          required
          type="datetime-local"
          value={value.end}
          onChange={(e) => update("end", e.target.value)}
        />
      </label>

      <label className="field">
        Timezone
        <input
          value={value.timezone}
          onChange={(e) => update("timezone", e.target.value)}
        />
      </label>

      <label className="field">
        Description
        <textarea
          value={value.description}
          onChange={(e) => update("description", e.target.value)}
        />
      </label>

      <div className="row">
        <button className="btn" disabled={busy}>
          {busy ? "Saving..." : "Save event"}
        </button>

        <button
          type="button"
          className="btn secondary"
          onClick={onCancel}
          disabled={busy}
        >
          Cancel
        </button>
      </div>
    </form>
  );
}
