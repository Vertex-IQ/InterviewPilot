import type { CurriculumPerformanceItem } from "../../data/mockFeedback"

interface CurriculumPerformanceProps {
  items: CurriculumPerformanceItem[]
}

const labelConfig: Record<string, { color: string; barColor: string; symbol: string }> = {
  Strong:       { color: "text-emerald-600 dark:text-emerald-400",  barColor: "bg-emerald-500",  symbol: "✓" },
  Moderate:     { color: "text-amber-600 dark:text-amber-400",      barColor: "bg-amber-500",    symbol: "~" },
  "Needs Review": { color: "text-red-600 dark:text-red-400",        barColor: "bg-red-500",      symbol: "!" },
}

export function CurriculumPerformance({ items }: CurriculumPerformanceProps) {
  return (
    <div className="rounded-2xl border border-border bg-card p-6 shadow-sm sm:p-8">
      <h2 className="text-lg font-bold text-foreground">Curriculum Performance</h2>
      <p className="mt-1 text-sm text-muted-foreground">Your performance across each interviewed curriculum area.</p>

      <div className="mt-6 flex flex-col gap-5">
        {items.map((item) => {
          const config = labelConfig[item.label]
          return (
            <div key={item.day}>
              <div className="flex flex-wrap items-baseline justify-between gap-2">
                <div className="flex items-baseline gap-2">
                  <span className="text-xs font-bold uppercase tracking-wider text-muted-foreground">Day {item.day}</span>
                  <span className="text-sm font-medium text-foreground">{item.topic}</span>
                </div>
                <div className={`flex items-center gap-1.5 text-xs font-bold ${config.color}`}>
                  <span aria-hidden="true">{config.symbol}</span>
                  <span>{item.label}</span>
                  <span className="ml-2 text-muted-foreground font-medium">{item.score}%</span>
                </div>
              </div>
              <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-secondary">
                <div
                  className={`h-full rounded-full transition-all duration-700 ease-out ${config.barColor}`}
                  style={{ width: `${item.score}%` }}
                  role="progressbar"
                  aria-valuenow={item.score}
                  aria-valuemin={0}
                  aria-valuemax={100}
                  aria-label={`${item.topic}: ${item.score}% — ${item.label}`}
                />
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
