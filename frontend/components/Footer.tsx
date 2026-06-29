import Link from "next/link";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";

export default function Footer() {
  const year = new Date().getFullYear();

  return (
    <footer className="mt-auto border-t border-slate-200 bg-white">
      <div className="mx-auto max-w-6xl px-4 py-8">
        <div className="flex flex-col gap-6 sm:flex-row sm:items-start sm:justify-between">
          <div className="max-w-sm">
            <p className="font-semibold text-slate-800">Residential Care CRM AI</p>
            <p className="mt-2 text-sm leading-relaxed text-slate-500">
              AI workflow layer for resident intake, incident reporting, and compliance-sensitive
              care operations.
            </p>
          </div>

          <div className="flex gap-12 text-sm">
            <div>
              <p className="font-medium text-slate-700">Workflows</p>
              <ul className="mt-2 space-y-1.5">
                <li>
                  <Link href="/intake" className="text-slate-500 hover:text-brand-600">
                    Resident Intake
                  </Link>
                </li>
                <li>
                  <Link href="/incidents" className="text-slate-500 hover:text-brand-600">
                    Incident Reporting
                  </Link>
                </li>
                <li>
                  <Link href="/audit" className="text-slate-500 hover:text-brand-600">
                    Audit Trail
                  </Link>
                </li>
                <li>
                  <Link href="/demos" className="text-slate-500 hover:text-brand-600">
                    Assessment Demos
                  </Link>
                </li>
              </ul>
            </div>
            <div>
              <p className="font-medium text-slate-700">Resources</p>
              <ul className="mt-2 space-y-1.5">
                <li>
                  <a
                    href={`${API_BASE}/docs`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-slate-500 hover:text-brand-600"
                  >
                    API Docs
                  </a>
                </li>
                <li>
                  <a
                    href={`${API_BASE}/health`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-slate-500 hover:text-brand-600"
                  >
                    System Health
                  </a>
                </li>
              </ul>
            </div>
          </div>
        </div>

        <div className="mt-8 flex flex-col gap-2 border-t border-slate-100 pt-6 text-xs text-slate-400 sm:flex-row sm:items-center sm:justify-between">
          <p>&copy; {year} Residential Care CRM AI Layer.</p>
          <p>PHI-safe logging · Human escalation · Audit trails enabled</p>
        </div>
      </div>
    </footer>
  );
}
