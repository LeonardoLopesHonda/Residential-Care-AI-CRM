export default function LoadingState({ message = "Processing workflow..." }: { message?: string }) {
  return (
    <div className="flex items-center gap-3 rounded-lg border border-brand-100 bg-brand-50 px-4 py-3 text-brand-700">
      <span className="inline-block h-4 w-4 animate-spin rounded-full border-2 border-brand-600 border-t-transparent" />
      <span className="text-sm font-medium">{message}</span>
    </div>
  );
}
