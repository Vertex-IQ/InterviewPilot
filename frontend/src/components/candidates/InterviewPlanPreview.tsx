import type { Candidate } from "../../lib/data"
import { ArrowRight, BookOpen, Layers } from "lucide-react"
import { Button } from "../ui/Button"
import { useNavigate } from "../../lib/router"

interface InterviewPlanPreviewProps {
  candidate: Candidate
}

export function InterviewPlanPreview({ candidate }: InterviewPlanPreviewProps) {
  const navigate = useNavigate()
  
  // A naive simulation of selecting ~8 topics from what they have passed
  const passedMissions = candidate.missions.filter(m => m.passed)
  const planMissions = passedMissions.slice(0, 8)

  return (
    <div className="mt-8">
      <h3 className="text-lg font-bold text-foreground">Your Interview Plan</h3>
      <p className="mt-1 text-sm text-muted-foreground">
        InterviewPilot will use the candidate's learning journey to create an adaptive technical interview.
      </p>

      <div className="mt-6 grid gap-3 sm:grid-cols-2">
        {planMissions.map((mission) => {
          // Add a pseudo-difficulty logic based on attempts or just random for visual simulation
          const diff = (mission.attempts || 1) > 2 ? "Hard" : "Medium"
          
          return (
            <div key={mission.day} className="flex flex-col justify-between rounded-lg border border-border bg-card p-4 transition-colors hover:border-primary/50">
              <div>
                <p className="text-xs font-semibold uppercase text-primary/70">Day {mission.day}</p>
                <p className="mt-1 text-sm font-medium text-foreground line-clamp-2">{mission.title}</p>
              </div>
              <div className="mt-3">
                <span className="inline-flex items-center rounded-full bg-secondary px-2 py-0.5 text-[10px] font-medium text-muted-foreground">
                  {diff}
                </span>
              </div>
            </div>
          )
        })}
      </div>

      <div className="mt-8 flex flex-col gap-6 sm:flex-row sm:items-center sm:justify-between rounded-xl border border-border bg-card p-6">
        <div className="flex flex-wrap gap-8">
          <div>
            <p className="flex items-center gap-1.5 text-xs text-muted-foreground">
              <Layers className="h-3.5 w-3.5" />
              Questions
            </p>
            <p className="mt-1 text-base font-semibold text-foreground">{planMissions.length}</p>
          </div>
          <div>
            <p className="flex items-center gap-1.5 text-xs text-muted-foreground">
              <BookOpen className="h-3.5 w-3.5" />
              Curriculum areas
            </p>
            <p className="mt-1 text-base font-semibold text-foreground">{planMissions.length}</p>
          </div>
          <div>
            <p className="flex items-center gap-1.5 text-xs text-muted-foreground">
              Interview type
            </p>
            <p className="mt-1 text-base font-semibold text-foreground">Adaptive Technical</p>
          </div>
        </div>

        <Button 
          size="lg" 
          className="w-full sm:w-auto gap-2"
          onClick={() => navigate(`/interview?candidateId=${candidate.member.id}`)}
        >
          Begin Interview
          <ArrowRight className="h-4 w-4" />
        </Button>
      </div>
    </div>
  )
}
