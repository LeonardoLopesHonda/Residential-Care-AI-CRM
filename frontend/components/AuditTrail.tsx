"use client";

import { AuditEvent } from "@/lib/types";
import JsonViewer from "./JsonViewer";

export default function AuditTrail({ events }: { events: AuditEvent[] }) {
  if (!events.length) {
    return <p className="text-sm text-slate-500">No audit events recorded yet.</p>;
  }

  return (
    <div className="space-y-3">
      {events.map((event) => (
        <div key={event.id} className="rounded-lg border border-slate-200 p-4">
          <div className="mb-2 flex flex-wrap items-center gap-2">
            <span className="rounded-full bg-brand-100 px-2 py-0.5 text-xs font-medium text-brand-700">
              {event.workflow_type}
            </span>
            <span className="rounded-full bg-slate-100 px-2 py-0.5 text-xs text-slate-600">
              {event.status}
            </span>
            <span className="text-xs text-slate-500">{event.timestamp}</span>
          </div>
          <p className="text-sm font-medium text-slate-800">{event.step}</p>
          <p className="text-xs text-slate-500">Workflow: {event.workflow_id}</p>
          <details className="mt-2">
            <summary className="cursor-pointer text-xs text-brand-600">View details</summary>
            <div className="mt-2">
              <JsonViewer data={event.details} />
            </div>
          </details>
        </div>
      ))}
    </div>
  );
}
