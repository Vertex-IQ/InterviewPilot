import type { InsightItem } from "../../data/mockFeedback"
import { Quote } from "lucide-react"

interface InterviewInsightsProps {
  insights: InsightItem[]
}

export function InterviewInsights({ insights }: InterviewInsightsProps) {
  return (
    <div className="rounded-2xl border border-border bg-card p-6 shadow-sm sm:p-8">
      <h2 className="text-lg font-bold text-foreground">Interview Insights</h2>
      <p className="mt-1 text-sm text-muted-foreground">Observations drawn from the full interview session.</p>

      <div className="mt-6 grid gap-3 sm:grid-cols-2">
        {insights.map((insight, i) => (
          <div key={i} className="flex gap-3 rounded-xl border border-border bg-secondary/20 p-4">
            <Quote className="mt-0.5 h-4 w-4 shrink-0 text-primary/60" />
            <p className="text-sm leading-relaxed text-foreground/80">{insight.text}</p>
          </div>
        ))}
      </div>
    </div>
  )
}
