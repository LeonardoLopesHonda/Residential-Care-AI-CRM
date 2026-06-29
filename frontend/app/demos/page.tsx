"use client";

import { useState } from "react";
import ResultPanel from "@/components/ResultPanel";
import LoadingState from "@/components/LoadingState";
import ErrorMessage from "@/components/ErrorMessage";
import JsonViewer from "@/components/JsonViewer";
import { api } from "@/lib/api";

const demos = [
  {
    id: "rate-limit",
    title: "Harness Rate-Limit Retry",
    description:
      "Simulates a 429 error on the first LLM call. The harness retries with exponential backoff and succeeds.",
    action: () => api.runRateLimitDemo(),
  },
  {
    id: "intake-failure",
    title: "Intake Sub-Agent Failure",
    description:
      "Runs the intake swarm with a simulated compliance agent failure. Medical and family agents still succeed.",
    action: () => api.runIntakeFailureDemo(),
  },
  {
    id: "loop-guard",
    title: "Incident Loop Guard",
    description:
      "Starts an incident workflow with missing fields and runs validation until max iterations, then escalates.",
    action: () => api.runIncidentLoopGuard(),
  },
];

export default function DemosPage() {
  const [loading, setLoading] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<unknown>(null);
  const [activeDemo, setActiveDemo] = useState<string | null>(null);

  const run = async (demo: (typeof demos)[0]) => {
    setLoading(demo.id);
    setActiveDemo(demo.title);
    setError(null);
    try {
      const data = await demo.action();
      setResult(data);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Request failed");
      setResult(null);
    } finally {
      setLoading(null);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Assessment Demos</h1>
        <p className="mt-1 text-sm text-slate-600">
          Three scenarios for the video walkthrough: harness retry, partial intake failure, and
          incident loop guard with human escalation.
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        {demos.map((demo) => (
          <div key={demo.id} className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
            <h2 className="font-semibold text-slate-800">{demo.title}</h2>
            <p className="mt-2 text-sm text-slate-600">{demo.description}</p>
            <button
              onClick={() => run(demo)}
              disabled={loading !== null}
              className="mt-4 rounded-lg bg-brand-600 px-3 py-2 text-sm font-medium text-white hover:bg-brand-700 disabled:opacity-50"
            >
              Run Demo
            </button>
          </div>
        ))}
      </div>

      {loading && <LoadingState message={`Running ${activeDemo}...`} />}
      {error && <ErrorMessage message={error} />}

      {result && (
        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="text-lg font-semibold text-slate-800">Demo Result: {activeDemo}</h2>
          <p className="mt-1 text-sm text-slate-500">
            Check the backend terminal for redacted structlog output (rate-limit demo).
          </p>
          <div className="mt-4">
            <JsonViewer data={result} />
          </div>
        </section>
      )}
    </div>
  );
}
