import type { ImprovementItem } from "../../data/mockFeedback"
import { AlertTriangle, ArrowUp } from "lucide-react"

interface ImprovementCardProps {
  improvements: ImprovementItem[]
}

const priorityStyles: Record<string, string> = {
  High:   "bg-red-500/10 text-red-600 dark:text-red-400 border-red-500/20",
  Medium: "bg-amber-500/10 text-amber-600 dark:text-amber-400 border-amber-500/20",
  Low:    "bg-secondary text-muted-foreground border-border",
}

export function ImprovementCard({ improvements }: ImprovementCardProps) {
  return (
    <div className="rounded-2xl border border-border bg-card p-6 shadow-sm sm:p-8">
      <h2 className="text-lg font-bold text-foreground">Areas for Improvement</h2>
      <p className="mt-1 text-sm text-muted-foreground">Targeted areas to strengthen your technical depth.</p>

      <div className="mt-6 flex flex-col gap-4">
        {improvements.map((item, i) => (
          <div
            key={i}
            className="flex gap-4 rounded-xl border border-border bg-secondary/10 p-4"
          >
            <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-secondary">
              <AlertTriangle className="h-4 w-4 text-muted-foreground" />
            </div>
            <div className="flex-1">
              <div className="flex flex-wrap items-center gap-2">
                <p className="text-sm font-semibold text-foreground">{item.title}</p>
                <span className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider ${priorityStyles[item.priority]}`}>
                  <ArrowUp className="h-2.5 w-2.5" />
                  {item.priority}
                </span>
              </div>
              <p className="mt-1.5 text-xs leading-relaxed text-muted-foreground">{item.description}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
