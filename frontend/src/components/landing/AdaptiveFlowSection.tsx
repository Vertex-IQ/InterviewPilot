import { MessageSquare, CheckCircle, Brain, ArrowDown } from "lucide-react"

const steps = [
  { icon: MessageSquare, label: "Question", desc: "AI asks a technical question" },
  { icon: CheckCircle, label: "Candidate Answer", desc: "You respond in your own words" },
  { icon: Brain, label: "AI Evaluation", desc: "Response is analyzed in real-time" },
  { icon: MessageSquare, label: "Adaptive Follow-up", desc: "Next question adapts to your answer" },
]

export function AdaptiveFlowSection() {
  return (
    <section className="border-t border-border bg-secondary/30">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-20 lg:py-28">
        <div className="mx-auto max-w-2xl text-center">
          <h2 className="text-2xl font-bold tracking-tight text-foreground sm:text-3xl">
            Every question leads to the next
          </h2>
          <p className="mt-3 text-muted-foreground">
            InterviewPilot continuously adapts based on how you respond, creating a
            unique interview path for every candidate.
          </p>
        </div>

        {/* Flow */}
        <div className="mt-14 flex flex-col items-center gap-0">
          {steps.map((step, i) => {
            const Icon = step.icon
            return (
              <div key={step.label} className="flex flex-col items-center">
                {/* Node */}
                <div
                  className="animate-fade-in-up flex w-64 items-center gap-4 rounded-xl border border-border bg-card px-5 py-4 shadow-sm"
                  style={{ animationDelay: `${i * 150}ms` }}
                >
                  <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-primary/10">
                    <Icon className="h-4 w-4 text-primary" />
                  </div>
                  <div>
                    <p className="text-sm font-semibold text-foreground">{step.label}</p>
                    <p className="text-xs text-muted-foreground">{step.desc}</p>
                  </div>
                </div>

                {/* Connector arrow (not after last) */}
                {i < steps.length - 1 && (
                  <div className="flex h-8 items-center justify-center text-muted-foreground/50">
                    <ArrowDown className="h-4 w-4" />
                  </div>
                )}
              </div>
            )
          })}
        </div>
      </div>
    </section>
  )
}
