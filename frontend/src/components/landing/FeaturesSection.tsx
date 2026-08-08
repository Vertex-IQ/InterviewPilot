import { Shuffle, BookOpen, Database, ClipboardCheck } from "lucide-react"

const features = [
  {
    icon: Shuffle,
    title: "Adaptive Interviews",
    description: "Questions change based on how the candidate responds, probing deeper into weak areas and confirming strengths.",
  },
  {
    icon: BookOpen,
    title: "Curriculum-Aware",
    description: "Questions are grounded in the candidate's actual learning journey — no irrelevant topics, no wasted time.",
  },
  {
    icon: Database,
    title: "Contextual Memory",
    description: "Meaningful candidate insights are remembered across the interview for richer, more relevant questioning.",
  },
  {
    icon: ClipboardCheck,
    title: "Actionable Feedback",
    description: "Candidates receive specific strengths, weaknesses, and targeted recommendations to improve.",
  },
]

export function FeaturesSection() {
  return (
    <section className="border-t border-border">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-20 lg:py-28">
        <div className="mx-auto max-w-2xl text-center">
          <h2 className="text-2xl font-bold tracking-tight text-foreground sm:text-3xl">
            Why InterviewPilot
          </h2>
          <p className="mt-3 text-muted-foreground">
            A smarter interview experience that meets candidates where they are.
          </p>
        </div>

        <div className="mt-14 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {features.map((f, i) => {
            const Icon = f.icon
            return (
              <div
                key={f.title}
                className="animate-fade-in-up group rounded-xl border border-border bg-card p-6 transition-shadow hover:shadow-md"
                style={{ animationDelay: `${i * 120}ms` }}
              >
                <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10 transition-colors group-hover:bg-primary/20">
                  <Icon className="h-5 w-5 text-primary" />
                </div>
                <h3 className="mt-4 text-sm font-semibold text-foreground">{f.title}</h3>
                <p className="mt-2 text-sm leading-relaxed text-muted-foreground">{f.description}</p>
              </div>
            )
          })}
        </div>
      </div>
    </section>
  )
}
