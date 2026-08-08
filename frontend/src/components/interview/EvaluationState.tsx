import { Loader2 } from "lucide-react"

export function EvaluationState() {
  return (
    <div className="mt-6 flex min-h-[250px] animate-fade-in flex-col items-center justify-center rounded-xl border border-dashed border-border bg-card/50 p-8 text-center shadow-inner">
      <Loader2 className="h-8 w-8 animate-spin text-primary/70" />
      <h3 className="mt-4 text-lg font-medium text-foreground">Evaluating your response</h3>
      
      <div className="mt-4 flex items-center justify-center gap-1.5">
        <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-primary/50" style={{ animationDelay: "0ms" }} />
        <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-primary/50" style={{ animationDelay: "150ms" }} />
        <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-primary/50" style={{ animationDelay: "300ms" }} />
      </div>
      
      <p className="mt-5 text-sm text-muted-foreground">
        Assessing technical understanding and deciding what to explore next.
      </p>
    </div>
  )
}
