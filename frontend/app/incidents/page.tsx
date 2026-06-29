"use client";

import { useState } from "react";
import IncidentForm from "@/components/IncidentForm";
import ResultPanel from "@/components/ResultPanel";
import LoadingState from "@/components/LoadingState";
import ErrorMessage from "@/components/ErrorMessage";
import { api } from "@/lib/api";
import { IncidentRequest, IncidentResponse } from "@/lib/types";

const defaultIncident: IncidentRequest = {
  incident_id: "INC-1001",
  resident_id: "R-1001",
  reported_by: "staff-22",
  incident_datetime: "2026-06-24T10:30:00Z",
  description: "Resident slipped while walking to the dining room. No major injury observed.",
  witness_statement: "",
  injury_details: "No visible injury.",
  action_taken: "Resident was assisted back to chair and monitored.",
  state: "California",
};

export default function IncidentsPage() {
  const [form, setForm] = useState<IncidentRequest>(defaultIncident);
  const [workflowId, setWorkflowId] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<IncidentResponse | null>(null);

  const run = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = workflowId && result?.can_retry
        ? await api.continueIncidentWorkflow(workflowId, form)
        : await api.startIncidentWorkflow(form);
      setResult(data as IncidentResponse);
      setWorkflowId(data.workflow_id);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Request failed");
    } finally {
      setLoading(false);
    }
  };

  const reset = () => {
    setWorkflowId(null);
    setResult(null);
    setError(null);
    setForm(defaultIncident);
  };

  const buttonLabel = !workflowId
    ? "Start Incident Report"
    : result?.can_retry
      ? `Re-validate (attempt ${(result.iterations ?? 0) + 1})`
      : "Start Incident Report";

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Incident Reporting Workflow</h1>
        <p className="mt-1 text-sm text-slate-600">
          Submit an incident report, then re-validate after filling missing fields. Each attempt is
          persisted in SQLite until complete or escalated.
        </p>
      </div>

      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        {workflowId && (
          <p className="mb-4 text-sm text-slate-500">
            Workflow ID: <span className="font-mono text-slate-700">{workflowId}</span>
          </p>
        )}
        <IncidentForm
          value={form}
          onChange={setForm}
          missingFields={result?.missing_fields ?? []}
        />
        <div className="mt-6 flex flex-wrap gap-3">
          <button
            onClick={run}
            disabled={loading || (Boolean(workflowId) && result != null && !result.can_retry)}
            className="rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white hover:bg-brand-700 disabled:opacity-50"
          >
            {buttonLabel}
          </button>
          {workflowId && (
            <button
              onClick={reset}
              disabled={loading}
              className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-50"
            >
              New Report
            </button>
          )}
        </div>
      </section>

      {loading && <LoadingState message="Running incident workflow..." />}
      {error && <ErrorMessage message={error} />}

      {result && (
        <ResultPanel title="Incident Results" raw={result}>
          <div className="grid gap-4 md:grid-cols-2">
            <div className="rounded-lg bg-slate-50 p-4">
              <h3 className="font-medium">Classification</h3>
              {result.classification ? (
                <p className="mt-2 text-sm text-slate-600">
                  {result.classification.incident_type} (confidence:{" "}
                  {result.classification.confidence})
                </p>
              ) : (
                <p className="mt-2 text-sm text-slate-500">N/A</p>
              )}
            </div>

            <div className="rounded-lg bg-slate-50 p-4">
              <h3 className="font-medium">Regulatory Route</h3>
              <p className="mt-2 text-sm text-slate-600">{result.route || "N/A"}</p>
            </div>

            <div className="rounded-lg bg-slate-50 p-4">
              <h3 className="font-medium">Validation Status</h3>
              <p className="mt-2 text-sm text-slate-600">Status: {result.status}</p>
              <p className="text-sm text-slate-600">Iterations: {result.iterations}</p>
            </div>

            <div className="rounded-lg bg-slate-50 p-4">
              <h3 className="font-medium">Human Escalation</h3>
              <p className="mt-2 text-sm text-slate-600">
                {result.status === "human_review_required" ? "Required" : "Not required"}
              </p>
              <p className="text-sm text-slate-600">
                Missing: {result.missing_fields?.join(", ") || "None"}
              </p>
              {result.status === "in_progress" && result.missing_fields.length > 0 && (
                <p className="mt-2 text-sm text-amber-700">
                  Fill the highlighted fields and click Re-validate.
                </p>
              )}
            </div>

            <div className="rounded-lg bg-slate-50 p-4 md:col-span-2">
              <h3 className="font-medium">Audit Trail</h3>
              <ul className="mt-2 space-y-1 text-sm text-slate-600">
                {result.audit_trail.map((step, i) => (
                  <li key={i}>
                    [{step.step}] {step.status}
                    {step.iteration ? ` (iteration ${step.iteration})` : ""}
                    {step.missing_fields?.length
                      ? ` — missing: ${step.missing_fields.join(", ")}`
                      : ""}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </ResultPanel>
      )}
    </div>
  );
}
