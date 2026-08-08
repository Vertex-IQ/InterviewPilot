import { useEffect, useState } from "react"
import { useNavigate } from "../lib/router"
import { Button } from "../components/ui/Button"
import { ArrowLeft, Play, Download } from "lucide-react"

import { FeedbackHeader } from "../components/feedback/FeedbackHeader"
import { OverallScore } from "../components/feedback/OverallScore"
import { PerformanceSummary } from "../components/feedback/PerformanceSummary"
import { StrengthsCard } from "../components/feedback/StrengthsCard"
import { ImprovementCard } from "../components/feedback/ImprovementCard"
import { CurriculumPerformance } from "../components/feedback/CurriculumPerformance"
import { InterviewInsights } from "../components/feedback/InterviewInsights"
import { Recommendations } from "../components/feedback/Recommendations"
import { InterviewStats } from "../components/feedback/InterviewStats"
import { FinalAssessment } from "../components/feedback/FinalAssessment"
import { LearningJourney } from "../components/feedback/LearningJourney"

import { mockFeedback } from "../data/mockFeedback"
import { candidates } from "../lib/data"

export function FeedbackPage() {
  const navigate = useNavigate()
  const [candidateId, setCandidateId] = useState<string | null>(null)
  const [realFeedback, setRealFeedback] = useState<any>(null)

  useEffect(() => {
    const params = new URLSearchParams(window.location.search)
    const cid = params.get("candidateId") ?? mockFeedback.candidateId
    setCandidateId(cid)
    
    // Check if we have real feedback from the interview session
    const stored = sessionStorage.getItem("interview_feedback")
    if (stored) {
      try {
        setRealFeedback(JSON.parse(stored))
      } catch (e) {
        console.error("Failed to parse real feedback", e)
      }
    }
  }, [])

  // Resolve candidate name from data, fallback gracefully
  const candidateRecord = candidates.find(c => c.member.id === (candidateId ?? mockFeedback.candidateId))
  const candidateName = candidateRecord?.member.name ?? "Candidate"
  const resolvedId = candidateId ?? mockFeedback.candidateId

  // Use a safe fallback: for any candidate ID, show same mock feedback
  // If real feedback is provided, adapt it as best we can (though backend schema is simpler)
  const fb = realFeedback ? {
    ...mockFeedback,
    summary: realFeedback.summary || mockFeedback.summary,
    strengths: realFeedback.strengths ? realFeedback.strengths.map((s: string) => ({ icon: "check", title: "Strength", description: s })) : mockFeedback.strengths,
    improvements: realFeedback.gaps ? realFeedback.gaps.map((g: string) => ({ title: "Area for Improvement", description: g, priority: "Medium" })) : mockFeedback.improvements,
    recommendations: realFeedback.next ? realFeedback.next.map((n: string, i: number) => ({ priority: i + 1, topic: "Next Step", reason: "", action: n })) : mockFeedback.recommendations
  } : mockFeedback

  return (
    <div className="min-h-screen bg-background relative">
      {/* MOCK MODE INDICATOR */}
      {(!realFeedback) && (
        <div className="absolute top-2 left-1/2 -translate-x-1/2 rounded-full bg-secondary px-3 py-1 text-[10px] font-semibold text-secondary-foreground uppercase tracking-wider opacity-60 pointer-events-none z-50">
          Preview Mode (Mock Feedback)
        </div>
      )}
      <div className="mx-auto max-w-4xl px-4 py-10 sm:px-6 lg:px-8 sm:py-14">
        
        {/* Back navigation */}
        <button
          onClick={() => navigate("/")}
          className="mb-8 flex items-center gap-2 text-sm font-medium text-muted-foreground transition-colors hover:text-foreground cursor-pointer"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Home
        </button>

        {/* Header */}
        <FeedbackHeader candidateId={resolvedId} candidateName={candidateName} />

        {/* Section stack */}
        <div className="mt-8 flex flex-col gap-6">

          {/* 1. Overall score */}
          <OverallScore
            score={fb.overallScore}
            label={fb.overallLabel}
            summary={fb.summary}
          />

          {/* 2. Performance summary */}
          <PerformanceSummary summary={fb.summary} />

          {/* 3+4. Strengths & Improvements side by side on wide screens */}
          <div className="grid gap-6 lg:grid-cols-2">
            <StrengthsCard strengths={fb.strengths} />
            <ImprovementCard improvements={fb.improvements} />
          </div>

          {/* 5. Curriculum performance */}
          <CurriculumPerformance items={fb.curriculumPerformance} />

          {/* 6. Insights */}
          <InterviewInsights insights={fb.insights} />

          {/* 7. Recommendations */}
          <Recommendations recommendations={fb.recommendations} />

          {/* 8. Learning journey */}
          <LearningJourney
            summary={fb.learningJourneySummary}
            completedAreas={fb.completedAreas}
            reviewAreas={fb.reviewAreas}
          />

          {/* 9. Statistics */}
          <InterviewStats stats={fb.statistics} />

          {/* 10. Final assessment */}
          <FinalAssessment
            summary="Strong foundation with room to deepen production-level system design reasoning."
            dimensions={fb.assessment}
          />

          {/* 11. Action buttons */}
          <div className="flex flex-col gap-3 rounded-2xl border border-border bg-card p-6 sm:flex-row sm:items-center sm:justify-between sm:p-8">
            <div>
              <p className="text-base font-bold text-foreground">Ready to improve further?</p>
              <p className="mt-1 text-sm text-muted-foreground">Start a new interview to track your progress.</p>
            </div>
            <div className="flex flex-col gap-3 sm:flex-row">
              <Button variant="outline" onClick={() => navigate("/")} className="gap-2">
                <ArrowLeft className="h-4 w-4" />
                Back to Home
              </Button>
              <Button
                variant="outline"
                disabled
                className="gap-2 opacity-50 cursor-not-allowed"
                title="PDF export coming soon"
              >
                <Download className="h-4 w-4" />
                Export Report
              </Button>
              <Button onClick={() => navigate("/candidates")} className="gap-2">
                <Play className="h-4 w-4" />
                Start Another Interview
              </Button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
