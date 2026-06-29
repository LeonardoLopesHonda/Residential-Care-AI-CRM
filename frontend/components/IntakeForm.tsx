"use client";

import { IntakeRequest } from "@/lib/types";

interface IntakeFormProps {
  value: IntakeRequest;
  onChange: (value: IntakeRequest) => void;
}

export default function IntakeForm({ value, onChange }: IntakeFormProps) {
  const update = (patch: Partial<IntakeRequest>) => onChange({ ...value, ...patch });
  const updateFamily = (patch: Partial<IntakeRequest["family_contact"]>) =>
    onChange({ ...value, family_contact: { ...value.family_contact, ...patch } });

  return (
    <div className="grid gap-4 md:grid-cols-2">
      {[
        ["resident_id", "Resident ID"],
        ["resident_name", "Resident Name"],
        ["state", "State"],
      ].map(([key, label]) => (
        <label key={key} className="block text-sm">
          <span className="mb-1 block font-medium text-slate-700">{label}</span>
          <input
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            value={value[key as keyof IntakeRequest] as string}
            onChange={(e) => update({ [key]: e.target.value } as Partial<IntakeRequest>)}
          />
        </label>
      ))}

      <label className="block text-sm">
        <span className="mb-1 block font-medium text-slate-700">Date of Birth</span>
        <input
          type="date"
          className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          value={value.date_of_birth}
          onChange={(e) => update({ date_of_birth: e.target.value })}
        />
      </label>

      <label className="block text-sm md:col-span-2">
        <span className="mb-1 block font-medium text-slate-700">Medical Notes</span>
        <textarea
          className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          rows={3}
          value={value.medical_notes}
          onChange={(e) => update({ medical_notes: e.target.value })}
        />
      </label>

      <label className="block text-sm md:col-span-2">
        <span className="mb-1 block font-medium text-slate-700">Medications (comma-separated)</span>
        <input
          className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          value={value.medications.join(", ")}
          onChange={(e) =>
            update({ medications: e.target.value.split(",").map((m) => m.trim()).filter(Boolean) })
          }
        />
      </label>

      <label className="block text-sm md:col-span-2">
        <span className="mb-1 block font-medium text-slate-700">Care Plan</span>
        <textarea
          className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          rows={2}
          value={value.care_plan}
          onChange={(e) => update({ care_plan: e.target.value })}
        />
      </label>

      {[
        ["name", "Family Contact Name"],
        ["email", "Family Contact Email"],
        ["phone", "Family Contact Phone"],
      ].map(([key, label]) => (
        <label key={key} className="block text-sm">
          <span className="mb-1 block font-medium text-slate-700">{label}</span>
          <input
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            value={value.family_contact[key as keyof IntakeRequest["family_contact"]]}
            onChange={(e) => updateFamily({ [key]: e.target.value })}
          />
        </label>
      ))}
    </div>
  );
}
