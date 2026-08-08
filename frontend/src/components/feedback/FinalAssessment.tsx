import type { AssessmentDimension } from "../../data/mockFeedback"

interface FinalAssessmentProps {
  summary: string
  dimensions: AssessmentDimension[]
}

export function FinalAssessment({ summary, dimensions }: FinalAssessmentProps) {
  return (
    <div className="rounded-2xl border border-primary/20 bg-primary/5 p-6 shadow-sm sm:p-8">
      <h2 className="text-lg font-bold text-foreground">Overall Assessment</h2>
      <p className="mt-2 text-sm italic text-foreground/70">"{summary}"</p>

      <div className="mt-6 grid gap-4 sm:grid-cols-2">
        {dimensions.map((dim) => (
          <div key={dim.label}>
            <div className="flex items-baseline justify-between">
              <span className="text-sm font-medium text-foreground">{dim.label}</span>
              <span className="text-sm font-bold text-primary">{dim.score}%</span>
            </div>
            <div className="mt-1.5 h-2 w-full overflow-hidden rounded-full bg-background/60">
              <div
                className="h-full rounded-full bg-primary transition-all duration-700 ease-out"
                style={{ width: `${dim.score}%` }}
                role="progressbar"
                aria-valuenow={dim.score}
                aria-valuemin={0}
                aria-valuemax={100}
                aria-label={`${dim.label}: ${dim.score}%`}
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
