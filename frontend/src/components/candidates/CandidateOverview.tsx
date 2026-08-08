import type { Candidate } from "../../lib/data"

interface CandidateOverviewProps {
  candidate: Candidate
}

export function CandidateOverview({ candidate }: CandidateOverviewProps) {
  const { member, missions, signals } = candidate

  const totalAttempts = missions.reduce((acc, m) => acc + (m.attempts || 0), 0)
  const skippedCount = missions.filter(m => m.skipped).length

  return (
    <div className="rounded-xl border border-border bg-card p-6 shadow-sm">
      <div className="flex items-center justify-between border-b border-border pb-4">
        <div>
          <h2 className="text-xl font-bold text-foreground">{member.name}</h2>
          <p className="text-sm text-muted-foreground">{member.id} • {member.jobRole}</p>
        </div>
        <div className="text-right">
          <p className="text-sm font-medium text-foreground">{member.yearsExperience} yrs exp</p>
          <p className="text-xs text-muted-foreground">{member.education}</p>
        </div>
      </div>

      <div className="mt-6 grid grid-cols-2 gap-4 sm:grid-cols-4">
        <div className="rounded-lg bg-secondary/50 p-4 text-center">
          <p className="text-xs text-muted-foreground uppercase tracking-wider">Completed</p>
          <p className="mt-1 text-2xl font-semibold text-foreground">{signals.missionsCompleted}</p>
        </div>
        <div className="rounded-lg bg-secondary/50 p-4 text-center">
          <p className="text-xs text-muted-foreground uppercase tracking-wider">First Try</p>
          <p className="mt-1 text-2xl font-semibold text-foreground">{signals.missionsFirstTry}</p>
        </div>
        <div className="rounded-lg bg-secondary/50 p-4 text-center">
          <p className="text-xs text-muted-foreground uppercase tracking-wider">Attempts</p>
          <p className="mt-1 text-2xl font-semibold text-foreground">{totalAttempts}</p>
        </div>
        <div className="rounded-lg bg-secondary/50 p-4 text-center">
          <p className="text-xs text-muted-foreground uppercase tracking-wider">Skipped</p>
          <p className="mt-1 text-2xl font-semibold text-foreground">{skippedCount}</p>
        </div>
      </div>
    </div>
  )
}
