interface PerformanceSummaryProps {
  summary: string
}

export function PerformanceSummary({ summary }: PerformanceSummaryProps) {
  return (
    <div className="rounded-2xl border border-border bg-card p-6 shadow-sm sm:p-8">
      <h2 className="text-lg font-bold text-foreground">Performance Summary</h2>
      <p className="mt-3 text-sm leading-relaxed text-muted-foreground">{summary}</p>
    </div>
  )
}
