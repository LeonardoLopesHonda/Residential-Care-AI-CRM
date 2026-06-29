"use client";

export default function JsonViewer({ data }: { data: unknown }) {
  return (
    <pre className="max-h-96 overflow-auto rounded-lg border border-slate-200 bg-slate-900 p-4 text-xs text-green-300">
      {JSON.stringify(data, null, 2)}
    </pre>
  );
}
