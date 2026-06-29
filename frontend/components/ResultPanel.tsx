import JsonViewer from "./JsonViewer";

interface ResultPanelProps {
  title: string;
  children?: React.ReactNode;
  raw?: unknown;
}

export default function ResultPanel({ title, children, raw }: ResultPanelProps) {
  return (
    <section className="space-y-4 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
      <h2 className="text-lg font-semibold text-slate-800">{title}</h2>
      {children}
      {raw !== undefined && (
        <div>
          <h3 className="mb-2 text-sm font-medium text-slate-600">Raw JSON Response</h3>
          <JsonViewer data={raw} />
        </div>
      )}
    </section>
  );
}
