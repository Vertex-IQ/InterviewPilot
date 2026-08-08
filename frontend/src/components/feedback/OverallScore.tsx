interface OverallScoreProps {
  score: number
  label: string
  summary: string
}

export function OverallScore({ score, label, summary }: OverallScoreProps) {
  const radius = 52
  const circumference = 2 * Math.PI * radius
  const offset = circumference - (score / 100) * circumference

  return (
    <div className="rounded-2xl border border-border bg-card p-6 shadow-sm sm:p-8">
      <h2 className="text-xs font-bold uppercase tracking-widest text-muted-foreground">Overall Performance</h2>
      
      <div className="mt-6 flex flex-col items-center gap-6 sm:flex-row sm:items-start sm:gap-10">
        {/* Circular score */}
        <div className="relative flex shrink-0 items-center justify-center">
          <svg className="h-36 w-36 -rotate-90" viewBox="0 0 128 128" aria-hidden="true">
            <circle cx="64" cy="64" r={radius} fill="none" strokeWidth="10" className="stroke-secondary" />
            <circle
              cx="64" cy="64" r={radius}
              fill="none"
              strokeWidth="10"
              strokeLinecap="round"
              className="stroke-primary transition-all duration-1000 ease-out"
              strokeDasharray={circumference}
              strokeDashoffset={offset}
            />
          </svg>
          <div className="absolute flex flex-col items-center">
            <span className="text-4xl font-bold text-foreground">{score}</span>
            <span className="text-xs text-muted-foreground">/ 100</span>
          </div>
        </div>

        {/* Right text */}
        <div className="flex-1 text-center sm:text-left">
          <p className="text-2xl font-bold text-foreground">{label}</p>
          <p className="mt-3 text-sm leading-relaxed text-muted-foreground">{summary}</p>
          
          <div className="mt-4 inline-flex items-center gap-1.5 rounded-full border border-border bg-secondary/50 px-3 py-1 text-[11px] text-muted-foreground">
            <span className="h-1.5 w-1.5 rounded-full bg-orange-400"></span>
            Mock score — not from live backend
          </div>
        </div>
      </div>
    </div>
  )
}
