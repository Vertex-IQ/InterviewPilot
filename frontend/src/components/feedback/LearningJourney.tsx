import { CheckCircle2, Circle, AlertCircle } from "lucide-react"

interface LearningJourneyProps {
  summary: string
  completedAreas: string[]
  reviewAreas: string[]
}

export function LearningJourney({ summary, completedAreas, reviewAreas }: LearningJourneyProps) {
  return (
    <div className="rounded-2xl border border-border bg-card p-6 shadow-sm sm:p-8">
      <h2 className="text-lg font-bold text-foreground">Your Learning Journey</h2>
      <p className="mt-2 text-sm leading-relaxed text-muted-foreground">{summary}</p>

      <div className="mt-6 grid gap-6 sm:grid-cols-2">
        <div>
          <p className="mb-3 flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-muted-foreground">
            <CheckCircle2 className="h-3.5 w-3.5 text-emerald-500" />
            Completed & Interviewed
          </p>
          <ul className="space-y-2">
            {completedAreas.map((area) => (
              <li key={area} className="flex items-start gap-2 text-sm text-foreground/80">
                <Circle className="mt-1 h-3 w-3 shrink-0 fill-emerald-500 text-emerald-500" />
                {area}
              </li>
            ))}
          </ul>
        </div>

        <div>
          <p className="mb-3 flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-muted-foreground">
            <AlertCircle className="h-3.5 w-3.5 text-amber-500" />
            Requires Review
          </p>
          <ul className="space-y-2">
            {reviewAreas.map((area) => (
              <li key={area} className="flex items-start gap-2 text-sm text-foreground/80">
                <Circle className="mt-1 h-3 w-3 shrink-0 fill-amber-500 text-amber-500" />
                {area}
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  )
}
