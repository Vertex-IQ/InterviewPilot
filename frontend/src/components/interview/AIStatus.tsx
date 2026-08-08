import { Bot } from "lucide-react"

export type AIStatusType = "Ready" | "Evaluating response..." | "Preparing next question..." | "Completed" | "Error"

export function AIStatus({ status }: { status: AIStatusType }) {
  return (
    <div className="flex items-center gap-3 rounded-full border border-border bg-card px-3 py-1.5 shadow-sm">
      <div className="flex items-center gap-1.5 border-r border-border pr-3">
        <Bot className="h-3.5 w-3.5 text-primary" />
        <span className="text-xs font-semibold text-foreground">AI Interviewer</span>
      </div>
      <div className="flex items-center gap-2">
        <span className="relative flex h-2 w-2">
          {status === "Evaluating response..." || status === "Preparing next question..." ? (
            <>
              <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-primary opacity-75"></span>
              <span className="relative inline-flex h-2 w-2 rounded-full bg-primary"></span>
            </>
          ) : status === "Completed" ? (
             <span className="relative inline-flex h-2 w-2 rounded-full bg-emerald-500"></span>
          ) : status === "Error" ? (
             <span className="relative inline-flex h-2 w-2 rounded-full bg-destructive"></span>
          ) : (
            <span className="relative inline-flex h-2 w-2 rounded-full bg-primary/50"></span>
          )}
        </span>
        <span className="text-[11px] font-medium text-muted-foreground">{status}</span>
      </div>
    </div>
  )
}
