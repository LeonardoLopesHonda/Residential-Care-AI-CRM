import Link from "next/link";

const cards = [
  {
    href: "/intake",
    title: "Resident Intake",
    description: "Multi-agent intake workflow with medical summary, compliance review, and family welcome.",
    icon: "01",
  },
  {
    href: "/incidents",
    title: "Incident Reporting",
    description: "Dynamic incident classification, regulatory routing, validation loop, and human escalation.",
    icon: "02",
  },
  {
    href: "/audit",
    title: "Audit Trail",
    description: "View recent workflow events with structured JSON details.",
    icon: "03",
  },
  {
    href: "/demos",
    title: "Assessment Demos",
    description: "Rate-limit retry, sub-agent failure, and incident loop guard for video walkthrough.",
    icon: "04",
  },
];

const highlights = [
  "Multi-agent intake orchestration",
  "Compliance-aware incident routing",
  "Redacted logging & audit trails",
];

export default function HomePage() {
  return (
    <div className="relative -mx-4 -mt-8 overflow-hidden px-4 pt-8">
      <div
        aria-hidden
        className="pointer-events-none absolute inset-0 -z-10 bg-gradient-to-br from-sky-50 via-white to-teal-50"
      />
      <div
        aria-hidden
        className="pointer-events-none absolute -right-32 -top-24 h-96 w-96 rounded-full bg-brand-200/30 blur-3xl"
      />
      <div
        aria-hidden
        className="pointer-events-none absolute -bottom-32 -left-24 h-80 w-80 rounded-full bg-teal-200/25 blur-3xl"
      />

      <div className="space-y-10 pb-8">
        <section className="relative overflow-hidden rounded-2xl bg-gradient-to-br from-brand-600 via-brand-700 to-teal-800 p-8 text-white shadow-xl shadow-brand-900/10 md:p-10">
          <div
            aria-hidden
            className="absolute -right-16 -top-16 h-48 w-48 rounded-full bg-white/10 blur-2xl"
          />
          <div className="relative max-w-2xl">
            <p className="text-sm font-medium uppercase tracking-wider text-brand-100">
              Care Facility Operations
            </p>
            <h1 className="mt-2 text-3xl font-bold tracking-tight md:text-4xl">
              Residential Care CRM AI Layer
            </h1>
            <p className="mt-4 leading-relaxed text-brand-50/95">
              AI-assisted workflows for resident intake, clinical note summarization, care plan
              compliance review, family communication, incident classification, and regulatory
              notification routing.
            </p>
            <ul className="mt-6 flex flex-wrap gap-2">
              {highlights.map((item) => (
                <li
                  key={item}
                  className="rounded-full border border-white/20 bg-white/10 px-3 py-1 text-xs font-medium backdrop-blur-sm"
                >
                  {item}
                </li>
              ))}
            </ul>
          </div>
        </section>

        <section>
          <div className="mb-5">
            <h2 className="text-lg font-semibold text-slate-800">Workflows</h2>
            <p className="mt-1 text-sm text-slate-500">
              Select a module to run AI-assisted care operations.
            </p>
          </div>

          <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-4">
            {cards.map((card) => (
              <Link
                key={card.href}
                href={card.href}
                className="group rounded-xl border border-slate-200/80 bg-white/80 p-6 shadow-sm backdrop-blur-sm transition hover:border-brand-300 hover:bg-white hover:shadow-md"
              >
                <span className="inline-flex h-8 w-8 items-center justify-center rounded-lg bg-brand-50 text-xs font-semibold text-brand-700">
                  {card.icon}
                </span>
                <h3 className="mt-4 text-lg font-semibold text-slate-800 group-hover:text-brand-700">
                  {card.title}
                </h3>
                <p className="mt-2 text-sm leading-relaxed text-slate-600">{card.description}</p>
                <span className="mt-4 inline-block text-sm font-medium text-brand-600 group-hover:underline">
                  Open workflow →
                </span>
              </Link>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}
