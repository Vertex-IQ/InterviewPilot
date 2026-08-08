interface FeedbackHeaderProps {
  candidateId: string
  candidateName: string
}

export function FeedbackHeader({ candidateId, candidateName }: FeedbackHeaderProps) {
  return (
    <div className="border-b border-border pb-8">
      <div className="flex flex-col gap-1 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-xs font-bold uppercase tracking-widest text-muted-foreground">Interview Performance Report</p>
          <h1 className="mt-2 text-3xl font-bold tracking-tight text-foreground sm:text-4xl">
            Interview Performance
          </h1>
          <p className="mt-2 text-base text-muted-foreground">
            Your personalized technical interview assessment.
          </p>
        </div>
        <div className="mt-4 sm:mt-0 flex flex-col items-start sm:items-end gap-1">
          <p className="text-base font-semibold text-foreground">{candidateName}</p>
          <p className="text-sm text-muted-foreground">{candidateId}</p>
          <div className="mt-1 rounded-full bg-orange-500/10 border border-orange-500/20 px-2.5 py-0.5 text-[10px] font-bold uppercase tracking-wider text-orange-600 dark:text-orange-400">
            Demo Mode
          </div>
        </div>
      </div>
    </div>
  )
}
