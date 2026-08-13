import { useState, useEffect, useRef } from "react"
import { useNavigate } from "../lib/router"
import { Button } from "../components/ui/Button"
import { AlertCircle } from "lucide-react"

import { InterviewHeader } from "../components/interview/InterviewHeader"
import { QuestionCard } from "../components/interview/QuestionCard"
import { AnswerInput } from "../components/interview/AnswerInput"
import { EvaluationState } from "../components/interview/EvaluationState"
import { ExitInterviewDialog } from "../components/interview/ExitInterviewDialog"
import { InterviewCompletion } from "../components/interview/InterviewCompletion"
import { InterviewHistory } from "../components/interview/InterviewHistory"
import { AIStatus } from "../components/interview/AIStatus"
import type { AIStatusType } from "../components/interview/AIStatus"

import { mockInterviewEvaluator } from "../utils/mockInterviewEvaluator"
import { env } from "../config/env"
import { interviewService } from "../services/interviewService"
import { ApiError } from "../services/api"

type InterviewPhase = 
  | "loading"
  | "question"
  | "submitting"
  | "evaluating"
  | "transitioning"
  | "completed"
  | "error"

const mockPlan = [
  { day: 12, topic: "Prompt Engineering Fundamentals", diff: "HARD", q: "Explain how prompt engineering can improve the reliability and consistency of an LLM-based application." },
  { day: 28, topic: "Docker & Kubernetes Deployment", diff: "MEDIUM", q: "What are the core differences between deploying a single container versus orchestrating a cluster in Kubernetes?" },
  { day: 10, topic: "The Retrieval & Matching Engine", diff: "HARD", q: "How would you improve retrieval quality in a RAG pipeline when dealing with domain-specific jargon?" },
  { day: 22, topic: "Multi-Agent Orchestration", diff: "HARD", q: "Describe a scenario where a multi-agent system is clearly superior to a single monolithic LLM." },
  { day: 23, topic: "Model Context Protocol", diff: "MEDIUM", q: "Why is context protocol abstraction important when integrating multiple foundation models?" },
  { day: 7, topic: "Embeddings Explained", diff: "EASY", q: "Explain what an embedding is in simple terms to a non-technical stakeholder." },
  { day: 8, topic: "Vector Databases Overview", diff: "MEDIUM", q: "When would you choose a dedicated vector database over adding a vector extension to PostgreSQL?" },
  { day: 16, topic: "Chatbot Backend & API Integration", diff: "HARD", q: "How do you handle rate limiting and token streaming efficiently in a production chatbot backend?" },
]

export function InterviewPage() {
  const navigate = useNavigate()
  
  // Candidate ID is used implicitly via closure or we can keep it as a ref if needed. 
  // Wait, I am using `cid` directly in startInterview closure. So I don't need to store it in state if it's unused.
  const [, setCandidateId] = useState<string | null>(null)
  const sessionIdRef = useRef<string>("")
  const hasStartedRef = useRef(false)
  const [phase, setPhase] = useState<InterviewPhase>("loading")
  const [errorMessage, setErrorMessage] = useState<string | null>(null)
  
  const [plannedIndex, setPlannedIndex] = useState(0)
  const [isFollowUp, setIsFollowUp] = useState(false)
  const [followUpCount, setFollowUpCount] = useState(0)
  
  const [currentQuestionText, setCurrentQuestionText] = useState(mockPlan[0].q)
  const [answer, setAnswer] = useState("")
  const [previousAnswer, setPreviousAnswer] = useState("")
  
  const [completedTopics, setCompletedTopics] = useState<string[]>([])
  
  const [showExitDialog, setShowExitDialog] = useState(false)

  // Initialization
  useEffect(() => {
    if (hasStartedRef.current) return
    
    const params = new URLSearchParams(window.location.search)
    const cid = params.get("candidateId")
    if (!cid) {
      setErrorMessage("No valid candidate ID was provided.")
      setPhase("error")
      return
    }
    
    hasStartedRef.current = true
    sessionIdRef.current = crypto.randomUUID()
    setCandidateId(cid)
    
    if (env.USE_MOCK_DATA) {
      const t = setTimeout(() => {
        setPhase("question")
      }, 800)
      return () => clearTimeout(t)
    } else {
      // Real API start
      const startInterview = async () => {
        try {
          const res = await interviewService.startInterview(sessionIdRef.current, cid)
          setCurrentQuestionText(res.reply)
          setPhase("question")
        } catch (error: any) {
          if (error instanceof ApiError) {
            setErrorMessage(error.message)
          } else {
            setErrorMessage("Unable to start the interview. Please try again.")
          }
          setPhase("error")
        }
      }
      startInterview()
    }
  }, [])

  const handleSubmit = async () => {
    setPhase("submitting")
    
    if (env.USE_MOCK_DATA) {
      setTimeout(() => {
        setPhase("evaluating")
        
        setTimeout(() => {
          const evalResult = mockInterviewEvaluator(plannedIndex, followUpCount)
          
          setPreviousAnswer(answer)
          setAnswer("")

          if (evalResult.needs_follow_up) {
            setIsFollowUp(true)
            setFollowUpCount(prev => prev + 1)
            setCurrentQuestionText(evalResult.next_question_text || "")
            setPhase("question")
          } else {
            setPhase("transitioning")
            
            setTimeout(() => {
              setIsFollowUp(false)
              setFollowUpCount(0)
              setPreviousAnswer("")
              
              setCompletedTopics(prev => [...prev, mockPlan[plannedIndex].topic])
              
              if (plannedIndex + 1 >= mockPlan.length) {
                setPhase("completed")
              } else {
                setPlannedIndex(prev => prev + 1)
                setCurrentQuestionText(mockPlan[plannedIndex + 1].q)
                setPhase("question")
              }
            }, 1500)
          }
        }, 2000)
      }, 300)
    } else {
      // Real API continue
      setPhase("evaluating")
      try {
        const res = await interviewService.submitAnswer(sessionIdRef.current, answer)
        setPreviousAnswer(answer)
        setAnswer("")
        
        if (res.done) {
          setPhase("completed")
          if (res.feedback) {
            sessionStorage.setItem("interview_feedback", JSON.stringify(res.feedback))
          }
        } else {
          // We assume it's just the next question as backend schema doesn't differentiate follow-up
          setPhase("transitioning")
          setTimeout(() => {
            setIsFollowUp(false)
            setFollowUpCount(0)
            setPreviousAnswer("")
            
            // Advance the sidebar logic safely
            setCompletedTopics(prev => [...prev, mockPlan[Math.min(plannedIndex, mockPlan.length - 1)].topic])
            setPlannedIndex(prev => Math.min(prev + 1, mockPlan.length - 1))
            
            setCurrentQuestionText(res.reply)
            setPhase("question")
          }, 800)
        }
      } catch (error: any) {
        if (error instanceof ApiError) {
          setErrorMessage(error.message)
        } else {
          setErrorMessage("We couldn't connect to the InterviewPilot server.")
        }
        setPhase("error")
      }
    }
  }

  if (phase === "error") {
    return (
      <div className="flex min-h-screen flex-col items-center justify-center p-4">
        <div className="rounded-2xl border border-destructive/20 bg-destructive/5 p-8 text-center max-w-md">
          <AlertCircle className="mx-auto h-8 w-8 text-destructive" />
          <h2 className="mt-4 text-xl font-bold text-foreground">Something went wrong</h2>
          <p className="mt-2 text-sm text-muted-foreground">
            {errorMessage || "Your interview could not continue."}
          </p>
          <div className="mt-6 flex gap-3 justify-center">
            <Button variant="outline" onClick={() => navigate("/candidates")}>Exit Interview</Button>
            <Button onClick={() => window.location.reload()}>Try Again</Button>
          </div>
        </div>
      </div>
    )
  }

  if (phase === "completed") {
    return (
      <div className="min-h-screen bg-background">
        <InterviewHeader 
          currentQuestionIndex={mockPlan.length} 
          totalQuestions={mockPlan.length} 
          onExit={() => navigate("/candidates")} 
        />
        <InterviewCompletion />
      </div>
    )
  }

  const currentPlan = mockPlan[Math.min(plannedIndex, mockPlan.length - 1)]
  const upcomingTopics = mockPlan.slice(plannedIndex + 1).map(p => p.topic)

  let aiStatus: AIStatusType = "Ready"
  if (phase === "evaluating") aiStatus = "Evaluating response..."
  if (phase === "transitioning") aiStatus = "Preparing next question..."
  if (phase === "loading") aiStatus = "Evaluating response..."

  return (
    <div className="min-h-screen bg-background flex flex-col relative">
      {/* MOCK MODE INDICATOR */}
      {env.USE_MOCK_DATA && (
        <div className="absolute top-2 left-1/2 -translate-x-1/2 rounded-full bg-secondary px-3 py-1 text-[10px] font-semibold text-secondary-foreground uppercase tracking-wider opacity-60 pointer-events-none z-50">
          Preview Mode
        </div>
      )}

      <InterviewHeader 
        currentQuestionIndex={plannedIndex} 
        totalQuestions={mockPlan.length} 
        onExit={() => setShowExitDialog(true)} 
      />

      <main className="flex-1 overflow-y-auto px-4 py-8 sm:py-12">
        <div className="mx-auto max-w-6xl grid gap-8 lg:grid-cols-12">
          
          {/* Main workspace */}
          <div className="lg:col-span-8 xl:col-span-9 flex flex-col gap-6">
            <div className="flex items-center justify-between">
               <AIStatus status={aiStatus} />
            </div>

            {phase === "transitioning" ? (
              <div className="flex min-h-[300px] animate-fade-in flex-col items-center justify-center text-center">
                <div className="h-6 w-6 animate-spin rounded-full border-2 border-primary border-t-transparent" />
                <p className="mt-4 text-sm font-medium text-muted-foreground">Moving to the next topic...</p>
              </div>
            ) : (
              <>
                {(phase === "question" || phase === "submitting" || phase === "loading") && (
                  <div className="animate-fade-in-up">
                    {isFollowUp && (
                      <div className="mb-6 rounded-lg bg-secondary/60 px-4 py-3 text-sm text-foreground">
                        <span className="font-semibold text-primary">Let's go deeper.</span>{" "}
                        Your answer touched on an important concept. Let's explore it further.
                      </div>
                    )}
                    <QuestionCard 
                      day={currentPlan.day}
                      topic={currentPlan.topic}
                      difficulty={currentPlan.diff}
                      questionIndex={plannedIndex}
                      totalQuestions={mockPlan.length}
                      questionText={currentQuestionText}
                      isFollowUp={isFollowUp}
                      followUpCount={followUpCount}
                      previousAnswer={previousAnswer}
                    />
                  </div>
                )}

                {phase === "evaluating" ? (
                  <EvaluationState />
                ) : (
                  <div className={`transition-opacity duration-300 ${(phase === "loading" || phase === "submitting") ? "opacity-50 pointer-events-none" : "opacity-100"}`}>
                    <AnswerInput 
                      value={answer}
                      onChange={setAnswer}
                      onSubmit={handleSubmit}
                      disabled={phase !== "question"}
                    />
                  </div>
                )}
              </>
            )}
          </div>

          {/* Sidebar */}
          <div className="lg:col-span-4 xl:col-span-3">
             <div className="sticky top-24">
                <InterviewHistory 
                  completedTopics={completedTopics}
                  currentTopic={currentPlan.topic}
                  upcomingTopics={upcomingTopics}
                />
             </div>
          </div>
        </div>
      </main>

      <ExitInterviewDialog 
        isOpen={showExitDialog}
        onClose={() => setShowExitDialog(false)}
        onConfirm={() => navigate("/candidates")}
      />
    </div>
  )
}
