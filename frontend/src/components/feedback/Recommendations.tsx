import type { RecommendationItem } from "../../data/mockFeedback"
import { ArrowRight } from "lucide-react"

interface RecommendationsProps {
  recommendations: RecommendationItem[]
}

export function Recommendations({ recommendations }: RecommendationsProps) {
  return (
    <div className="rounded-2xl border border-border bg-card p-6 shadow-sm sm:p-8">
      <h2 className="text-lg font-bold text-foreground">What to Work on Next</h2>
      <p className="mt-1 text-sm text-muted-foreground">Specific, actionable recommendations to accelerate your growth.</p>

      <div className="mt-6 flex flex-col gap-5">
        {recommendations.map((rec) => (
          <div key={rec.priority} className="flex gap-5">
            {/* Priority number */}
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border-2 border-primary/20 bg-primary/5">
              <span className="text-sm font-bold text-primary">{String(rec.priority).padStart(2, "0")}</span>
            </div>

            {/* Content */}
            <div className="flex-1 pt-1">
              <p className="text-base font-bold text-foreground">{rec.topic}</p>
              <p className="mt-1 text-xs text-muted-foreground">{rec.reason}</p>
              <div className="mt-3 flex items-start gap-2 rounded-lg bg-secondary/40 p-3">
                <ArrowRight className="mt-0.5 h-3.5 w-3.5 shrink-0 text-primary" />
                <p className="text-xs leading-relaxed text-foreground/80">{rec.action}</p>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
