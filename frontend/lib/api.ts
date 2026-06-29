export const API_BASE = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options?.headers,
    },
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `Request failed: ${res.status}`);
  }
  return res.json();
}

export const api = {
  health: () => request<{ status: string }>("/health"),
  runIntake: (body: unknown) =>
    request("/api/intake/run", { method: "POST", body: JSON.stringify(body) }),
  startIncidentWorkflow: (body: unknown) =>
    request("/api/incidents/workflows", { method: "POST", body: JSON.stringify(body) }),
  continueIncidentWorkflow: (workflowId: string, body: unknown) =>
    request(`/api/incidents/workflows/${workflowId}`, {
      method: "PATCH",
      body: JSON.stringify(body),
    }),
  getIncidentWorkflow: (workflowId: string) =>
    request(`/api/incidents/workflows/${workflowId}`),
  runRateLimitDemo: () => request("/api/demos/rate-limit", { method: "POST" }),
  runIntakeFailureDemo: () =>
    request("/api/demos/intake-subagent-failure", { method: "POST" }),
  runIncidentLoopGuard: () =>
    request("/api/demos/incident-loop-guard", { method: "POST" }),
  getAudit: () => request("/api/audit"),
};
