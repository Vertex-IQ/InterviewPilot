import type { Candidate } from "../../lib/data"
import { CheckCircle2, CircleDashed } from "lucide-react"
import { Badge } from "../ui/Badge"

interface CandidateCardProps {
  candidate: Candidate
  selected: boolean
  onClick: () => void
}

export function CandidateCard({ candidate, selected, onClick }: CandidateCardProps) {
  const { member, signals } = candidate
  
  return (
    <div 
      onClick={onClick}
      className={`relative cursor-pointer rounded-xl border p-5 transition-all
        ${selected 
          ? "border-primary bg-primary/5 shadow-sm" 
          : "border-border bg-card hover:border-primary/50 hover:shadow-sm"
        }`}
    >
      {selected && (
        <div className="absolute right-4 top-4">
          <Badge variant="default" className="bg-primary/20 text-primary hover:bg-primary/20">Selected</Badge>
        </div>
      )}
      
      <div className="flex flex-col gap-1">
        <h3 className="text-base font-semibold text-foreground">{member.name}</h3>
        <p className="text-sm font-medium text-muted-foreground">{member.id}</p>
      </div>

      <div className="mt-3">
        <p className="text-sm text-foreground">{member.jobRole}</p>
      </div>

      <div className="mt-5 space-y-2">
        <div className="flex items-center justify-between text-sm">
          <span className="text-muted-foreground flex items-center gap-2">
            <CheckCircle2 className="h-4 w-4 text-primary/70" />
            Missions completed
          </span>
          <span className="font-medium text-foreground">{signals.missionsCompleted}</span>
        </div>
        <div className="flex items-center justify-between text-sm">
          <span className="text-muted-foreground flex items-center gap-2">
            <CircleDashed className="h-4 w-4 text-primary/70" />
            Learning signals
          </span>
          <span className="font-medium text-foreground">{signals.commitDays} days</span>
        </div>
      </div>
    </div>
  )
}
