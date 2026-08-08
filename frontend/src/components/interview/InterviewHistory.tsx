import { CheckCircle2, Circle, ChevronRight, ChevronDown } from "lucide-react"
import { useState } from "react"

interface InterviewHistoryProps {
  completedTopics: string[]
  currentTopic: string
  upcomingTopics: string[]
}

export function InterviewHistory({ completedTopics, currentTopic, upcomingTopics }: InterviewHistoryProps) {
  const [isOpen, setIsOpen] = useState(false)

  return (
    <div className="rounded-xl border border-border bg-card">
      <button 
        onClick={() => setIsOpen(!isOpen)}
        className="flex w-full cursor-pointer items-center justify-between p-4 focus:outline-none focus:ring-2 focus:ring-primary/20 rounded-xl"
      >
        <span className="text-sm font-semibold text-foreground">Interview Progress</span>
        {isOpen ? <ChevronDown className="h-4 w-4 text-muted-foreground" /> : <ChevronRight className="h-4 w-4 text-muted-foreground" />}
      </button>

      {isOpen && (
        <div className="border-t border-border p-4">
          <ul className="space-y-3">
            {completedTopics.map((topic, i) => (
              <li key={`completed-${i}`} className="flex items-start gap-2.5">
                <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-primary" />
                <span className="text-sm text-foreground/70">{topic}</span>
              </li>
            ))}
            
            <li className="flex items-start gap-2.5">
              <span className="relative flex h-4 w-4 shrink-0 items-center justify-center mt-0.5">
                 <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-primary/20"></span>
                 <span className="relative inline-flex h-2 w-2 rounded-full bg-primary"></span>
              </span>
              <span className="text-sm font-medium text-foreground">{currentTopic}</span>
            </li>

            {upcomingTopics.map((topic, i) => (
              <li key={`upcoming-${i}`} className="flex items-start gap-2.5">
                <Circle className="mt-0.5 h-4 w-4 shrink-0 text-muted-foreground/30" />
                <span className="text-sm text-muted-foreground/60">{topic}</span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}
