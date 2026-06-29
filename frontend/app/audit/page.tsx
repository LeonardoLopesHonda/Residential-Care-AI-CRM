"use client";

import { useEffect, useState } from "react";
import AuditTrail from "@/components/AuditTrail";
import LoadingState from "@/components/LoadingState";
import ErrorMessage from "@/components/ErrorMessage";
import { api } from "@/lib/api";
import { AuditListResponse } from "@/lib/types";

export default function AuditPage() {
  const [data, setData] = useState<AuditListResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.getAudit();
      setData(response as AuditListResponse);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load audit trail");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Audit Trail Viewer</h1>
          <p className="mt-1 text-sm text-slate-600">
            Recent workflow audit events stored in-memory on the backend.
          </p>
        </div>
        <button
          onClick={load}
          className="rounded-lg border border-slate-300 px-4 py-2 text-sm hover:bg-slate-50"
        >
          Refresh
        </button>
      </div>

      {loading && <LoadingState message="Loading audit events..." />}
      {error && <ErrorMessage message={error} />}

      {data && (
        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <p className="mb-4 text-sm text-slate-500">{data.total} events</p>
          <AuditTrail events={data.events} />
        </section>
      )}
    </div>
  );
}
