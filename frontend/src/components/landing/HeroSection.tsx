import { Badge } from "../ui/Badge"
import { Button } from "../ui/Button"
import { ArrowRight, ChevronDown } from "lucide-react"
import { useNavigate } from "../../lib/router"

export function HeroSection() {
  const navigate = useNavigate()

  return (
    <section className="relative overflow-hidden">
      {/* Subtle gradient background */}
      <div className="pointer-events-none absolute inset-0 bg-gradient-to-b from-primary/[0.03] to-transparent" />

      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 pt-20 pb-24 lg:pt-28 lg:pb-32">
        <div className="grid gap-12 lg:grid-cols-2 lg:gap-16 items-center">
          {/* Left — Copy */}
          <div className="max-w-xl">
            <Badge
              variant="outline"
              className="animate-fade-in mb-6 text-[11px] uppercase tracking-widest text-primary border-primary/30 px-3 py-1"
            >
              AI Technical Interview Agent
            </Badge>

            <h1 className="animate-fade-in-up text-4xl font-bold tracking-tight text-foreground sm:text-5xl lg:text-[3.5rem] lg:leading-[1.1]">
              Your learning journey.{" "}
              <br className="hidden sm:block" />
              Your interview.{" "}
              <br className="hidden sm:block" />
              <span className="text-primary">Adapted by AI.</span>
            </h1>

            <p className="animate-fade-in-up animation-delay-200 mt-6 text-lg leading-relaxed text-muted-foreground">
              InterviewPilot conducts personalized technical interviews using
              your curriculum progress, candidate context, and previous answers
              to ask increasingly relevant questions.
            </p>

            <div className="animate-fade-in-up animation-delay-400 mt-8 flex flex-wrap gap-3">
              <Button
                size="lg"
                onClick={() => navigate("/candidates")}
                className="gap-2"
              >
                Start Interview
                <ArrowRight className="h-4 w-4" />
              </Button>
              <Button
                variant="outline"
                size="lg"
                onClick={() => {
                  const el = document.getElementById("how-it-works")
                  if (el) el.scrollIntoView({ behavior: "smooth" })
                }}
                className="gap-2"
              >
                How it works
                <ChevronDown className="h-4 w-4" />
              </Button>
            </div>
          </div>

          {/* Right — Product preview */}
          <div className="animate-slide-in-right animation-delay-300 relative mx-auto w-full max-w-md lg:max-w-none">
            <PreviewCard />
          </div>
        </div>
      </div>
    </section>
  )
}

/* ─── Static Interview Preview Card ─── */
function PreviewCard() {
  return (
    <div className="animate-float rounded-2xl border border-border bg-card p-1 shadow-xl shadow-primary/5">
      <div className="rounded-xl bg-card px-6 py-5">
        {/* Header */}
        <div className="flex items-center justify-between">
          <span className="text-[11px] font-semibold uppercase tracking-widest text-primary">
            AI Interviewer
          </span>
          <span className="rounded-full bg-primary/10 px-2.5 py-0.5 text-[11px] font-medium text-primary">
            Live
          </span>
        </div>

        {/* Progress */}
        <div className="mt-5">
          <div className="flex items-baseline justify-between text-xs text-muted-foreground">
            <span>Question</span>
            <span className="tabular-nums font-medium text-foreground">03 / 08</span>
          </div>
          <div className="mt-1.5 h-1 w-full rounded-full bg-secondary">
            <div className="h-1 rounded-full bg-primary transition-all" style={{ width: "37.5%" }} />
          </div>
        </div>

        {/* Question */}
        <p className="mt-5 text-[15px] font-medium leading-snug text-foreground">
          How would you improve retrieval quality in a RAG pipeline when dealing
          with domain-specific jargon?
        </p>

        {/* Meta */}
        <div className="mt-5 grid grid-cols-2 gap-3">
          <div className="rounded-lg bg-secondary/60 px-3 py-2">
            <span className="text-[10px] uppercase tracking-wider text-muted-foreground">Topic</span>
            <p className="mt-0.5 text-xs font-medium text-foreground">Retrieval &amp; Matching</p>
          </div>
          <div className="rounded-lg bg-secondary/60 px-3 py-2">
            <span className="text-[10px] uppercase tracking-wider text-muted-foreground">Difficulty</span>
            <p className="mt-0.5 text-xs font-medium text-foreground">Hard</p>
          </div>
        </div>

        {/* Typing indicator */}
        <div className="mt-5 flex items-center gap-1.5 text-xs text-muted-foreground">
          <span className="inline-flex gap-0.5">
            <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-primary/50" style={{ animationDelay: "0ms" }} />
            <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-primary/50" style={{ animationDelay: "150ms" }} />
            <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-primary/50" style={{ animationDelay: "300ms" }} />
          </span>
          <span>Waiting for your response…</span>
        </div>
      </div>
    </div>
  )
}
