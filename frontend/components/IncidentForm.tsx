"use client";

import { IncidentRequest } from "@/lib/types";

interface IncidentFormProps {
  value: IncidentRequest;
  onChange: (value: IncidentRequest) => void;
  missingFields?: string[];
}

function toDatetimeLocal(iso: string): string {
  if (!iso) return "";
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso.slice(0, 16);

  const pad = (n: number) => String(n).padStart(2, "0");
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}T${pad(date.getHours())}:${pad(date.getMinutes())}`;
}

function fromDatetimeLocal(local: string): string {
  if (!local) return "";
  return new Date(local).toISOString();
}

export default function IncidentForm({ value, onChange, missingFields = [] }: IncidentFormProps) {
  const update = (patch: Partial<IncidentRequest>) => onChange({ ...value, ...patch });

  const fieldClass = (key: keyof IncidentRequest) => {
    const base = "w-full rounded-lg border px-3 py-2 text-sm";
    if (missingFields.includes(key)) {
      return `${base} border-amber-400 bg-amber-50`;
    }
    return `${base} border-slate-300`;
  };

  const fields: { key: keyof IncidentRequest; label: string; multiline?: boolean }[] = [
    { key: "incident_id", label: "Incident ID" },
    { key: "resident_id", label: "Resident ID" },
    { key: "reported_by", label: "Reported By" },
    { key: "state", label: "State" },
    { key: "description", label: "Description", multiline: true },
    { key: "witness_statement", label: "Witness Statement", multiline: true },
    { key: "injury_details", label: "Injury Details", multiline: true },
    { key: "action_taken", label: "Action Taken", multiline: true },
  ];

  return (
    <div className="grid gap-4 md:grid-cols-2">
      <label className="block text-sm">
        <span className="mb-1 block font-medium text-slate-700">Incident Date/Time</span>
        <input
          type="datetime-local"
          className={fieldClass("incident_datetime")}
          value={toDatetimeLocal(value.incident_datetime)}
          onChange={(e) => update({ incident_datetime: fromDatetimeLocal(e.target.value) })}
        />
      </label>

      {fields.map(({ key, label, multiline }) => (
        <label key={key} className={`block text-sm ${multiline ? "md:col-span-2" : ""}`}>
          <span className="mb-1 block font-medium text-slate-700">
            {label}
            {missingFields.includes(key) && (
              <span className="ml-2 text-xs font-normal text-amber-700">Required</span>
            )}
          </span>
          {multiline ? (
            <textarea
              className={fieldClass(key)}
              rows={3}
              value={value[key]}
              onChange={(e) => update({ [key]: e.target.value })}
            />
          ) : (
            <input
              className={fieldClass(key)}
              value={value[key]}
              onChange={(e) => update({ [key]: e.target.value })}
            />
          )}
        </label>
      ))}
    </div>
  );
}
