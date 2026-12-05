
"use client";

import EventForm, { type FormValue } from "./EventForm";
import ConflictAlert from "./ConflictAlert";

export type { FormValue } from "./EventForm";

type EventModalProps = {
  value: FormValue;
  onChange: (value: FormValue) => void;
  onSubmit: (value: FormValue) => Promise<void>;
  onCancel: () => void;
  error?: any;
  onSelectAlternative: (slot: any) => void;
  isEditing: boolean;
};

export default function EventModal({
  value,
  onChange,
  onSubmit,
  onCancel,
  error,
  onSelectAlternative,
  isEditing,
}: EventModalProps) {
  return (
    <div
      style={{
        position: "fixed",
        inset: 0,
        background: "#10182888",
        display: "grid",
        placeItems: "center",
        padding: 20,
        zIndex: 1000,
      }}
    >
      <div
        className="panel"
        style={{
          width: "min(520px, 100%)",
          maxHeight: "90vh",
          overflowY: "auto",
        }}
      >
        <h2>{isEditing ? "Edit event" : "Create event"}</h2>

        {error?.conflict !== undefined && (
          <ConflictAlert
            detail={error}
            onSelect={onSelectAlternative}
          />
        )}

        {error?.message && (
          <div className="error" role="alert">
            {error.message}
          </div>
        )}

        <EventForm
          value={value}
          onChange={onChange}
          onSubmit={onSubmit}
          onCancel={onCancel}
        />
      </div>
    </div>
  );
}
