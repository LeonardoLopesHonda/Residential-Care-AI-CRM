"use client";

import { useState } from "react";
import IntakeForm from "@/components/IntakeForm";
import ResultPanel from "@/components/ResultPanel";
import LoadingState from "@/components/LoadingState";
import ErrorMessage from "@/components/ErrorMessage";
import { api } from "@/lib/api";
import { IntakeRequest, IntakeResponse } from "@/lib/types";

const defaultIntake: IntakeRequest = {
  resident_id: "R-1001",
  resident_name: "Mary Johnson",
  date_of_birth: "1942-04-12",
  state: "California",
  medical_notes:
    "Resident has hypertension, mild cognitive impairment, and a recent fall history.",
  medications: ["Lisinopril", "Metformin"],
  care_plan:
    "Assist with bathing, medication reminders, fall prevention checks, and weekly family updates.",
  family_contact: {
    name: "Sarah Johnson",
    relationship: "Daughter",
    email: "sarah@example.com",
    phone: "555-123-4567",
  },
};

export default function IntakePage() {
  const [form, setForm] = useState<IntakeRequest>(defaultIntake);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<IntakeResponse | null>(null);

  const run = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await api.runIntake(form);
      setResult(data as IntakeResponse);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Request failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Resident Intake Workflow</h1>
        <p className="mt-1 text-sm text-slate-600">
          Multi-agent swarm: medical history, compliance review, and family communication.
        </p>
      </div>

      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <IntakeForm value={form} onChange={setForm} />
        <div className="mt-6">
          <button
            onClick={run}
            disabled={loading}
            className="rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white hover:bg-brand-700 disabled:opacity-50"
          >
            Run Intake Workflow
          </button>
        </div>
      </section>

      {loading && <LoadingState message="Running intake agent swarm..." />}
      {error && <ErrorMessage message={error} />}

      {result && (
        <ResultPanel title="Intake Results" raw={result}>
          <div className="grid gap-4 md:grid-cols-2">
            <div className="rounded-lg bg-slate-50 p-4">
              <h3 className="font-medium text-slate-800">Medical Summary</h3>
              {result.medical_summary ? (
                <>
                  <p className="mt-2 text-sm text-slate-600">{result.medical_summary.summary}</p>
                  <p className="mt-2 text-xs text-slate-500">
                    Risk flags: {result.medical_summary.risk_flags?.join(", ") || "None"}
                  </p>
                </>
              ) : (
                <p className="mt-2 text-sm text-red-600">Unavailable</p>
              )}
            </div>

            <div className="rounded-lg bg-slate-50 p-4">
              <h3 className="font-medium text-slate-800">Compliance Review</h3>
              {result.compliance_review ? (
                <>
                  <p className="mt-2 text-sm text-slate-600">
                    Status: {result.compliance_review.compliance_status}
                  </p>
                  <p className="mt-1 text-xs text-slate-500">
                    Missing: {result.compliance_review.missing_items?.join(", ") || "None"}
                  </p>
                </>
              ) : (
                <p className="mt-2 text-sm text-red-600">Unavailable (agent failed)</p>
              )}
            </div>

            <div className="rounded-lg bg-slate-50 p-4 md:col-span-2">
              <h3 className="font-medium text-slate-800">Family Welcome Summary</h3>
              {result.family_welcome_summary ? (
                <p className="mt-2 text-sm text-slate-600">
                  {result.family_welcome_summary.welcome_summary}
                </p>
              ) : (
                <p className="mt-2 text-sm text-red-600">Unavailable</p>
              )}
            </div>

            <div className="rounded-lg border border-amber-200 bg-amber-50 p-4 md:col-span-2">
              <h3 className="font-medium text-amber-900">Workflow Status</h3>
              <p className="mt-1 text-sm text-amber-800">Status: {result.status}</p>
              <p className="text-sm text-amber-800">
                Incomplete: {result.incomplete.length ? result.incomplete.join(", ") : "None"}
              </p>
            </div>
          </div>
        </ResultPanel>
      )}
    </div>
  );
}
