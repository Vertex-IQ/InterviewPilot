import { useState } from "react"
import { ArrowLeft } from "lucide-react"
import { useNavigate } from "../lib/router"
import { candidates } from "../lib/data"
import { Button } from "../components/ui/Button"
import { CandidateList } from "../components/candidates/CandidateList"
import { CandidateOverview } from "../components/candidates/CandidateOverview"
import { InterviewPlanPreview } from "../components/candidates/InterviewPlanPreview"

export function CandidatesPage() {
  const navigate = useNavigate()
  const [selectedId, setSelectedId] = useState<string | null>(null)

  const selectedCandidate = candidates.find(c => c.member.id === selectedId)

  return (
    <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
      {/* Breadcrumb / Header */}
      <div className="mb-8">
        <button
          onClick={() => navigate("/")}
          className="flex items-center text-sm font-medium text-muted-foreground transition-colors hover:text-foreground cursor-pointer"
        >
          <ArrowLeft className="mr-2 h-4 w-4" />
          Home
        </button>
        <h1 className="mt-4 text-3xl font-bold tracking-tight text-foreground">
          Choose Your Candidate
        </h1>
        <p className="mt-2 text-lg text-muted-foreground">
          Select a candidate to generate a personalized technical interview.
        </p>
      </div>

      <div className="grid gap-8 lg:grid-cols-12 lg:gap-12 mt-12">
        {/* Left: List */}
        <div className="lg:col-span-4 xl:col-span-5">
          <CandidateList 
            candidates={candidates} 
            selectedId={selectedId}
            onSelect={setSelectedId} 
          />
        </div>

        {/* Right: Overview & Plan */}
        <div className="lg:col-span-8 xl:col-span-7">
          {selectedCandidate ? (
            <div className="animate-fade-in-up">
              <CandidateOverview candidate={selectedCandidate} />
              <InterviewPlanPreview candidate={selectedCandidate} />
            </div>
          ) : (
            <div className="flex h-[400px] flex-col items-center justify-center rounded-xl border border-dashed border-border bg-card/50 text-center">
              <p className="text-lg font-medium text-foreground">No Candidate Selected</p>
              <p className="mt-2 text-sm text-muted-foreground max-w-sm">
                Select a candidate from the list to view their learning journey and generate their adaptive interview plan.
              </p>
              
              <div className="mt-8">
                <Button disabled size="lg" className="gap-2">
                  Begin Interview
                  <ArrowLeft className="h-4 w-4 rotate-180" />
                </Button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
