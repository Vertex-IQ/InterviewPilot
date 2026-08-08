interface AnswerContextProps {
  previousAnswer: string
}

export function AnswerContext({ previousAnswer }: AnswerContextProps) {
  if (!previousAnswer) return null

  // Truncate cleanly
  const maxLength = 120
  const truncated = previousAnswer.length > maxLength 
    ? previousAnswer.substring(0, maxLength) + "..."
    : previousAnswer

  return (
    <div className="mb-6 rounded-xl border border-border bg-secondary/30 p-4">
      <p className="text-[10px] font-bold uppercase tracking-widest text-muted-foreground">Based on your answer</p>
      <div className="mt-2 text-sm italic text-foreground/80">
        "{truncated}"
      </div>
    </div>
  )
}
