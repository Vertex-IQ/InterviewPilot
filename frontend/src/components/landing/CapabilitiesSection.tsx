import {
  BookOpen,
  RotateCw,
  GitBranch,
  Database,
  ListChecks,
  FileText,
} from "lucide-react"

const capabilities = [
  {
    icon: BookOpen,
    title: "Curriculum-aware question generation",
    description: "Questions are derived from the candidate's actual syllabus and completed topics.",
  },
  {
    icon: RotateCw,
    title: "Multi-turn conversation",
    description: "The AI maintains context across the entire conversation for coherent, progressive questioning.",
  },
  {
    icon: GitBranch,
    title: "Adaptive follow-up questions",
    description: "Shallow answers trigger deeper probing; strong answers allow the interview to advance.",
  },
  {
    icon: Database,
    title: "Candidate context",
    description: "Key insights — strengths, gaps, and patterns — are captured and leveraged during the interview.",
  },
  {
    icon: ListChecks,
    title: "Technical answer evaluation",
    description: "Each answer is scored on correctness, depth, clarity, and practical application.",
  },
  {
    icon: FileText,
    title: "Structured interview feedback",
    description: "Post-interview reports include specific recommendations grounded in actual performance.",
  },
]

export function CapabilitiesSection() {
  return (
    <section id="capabilities" className="border-t border-border scroll-mt-20">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-20 lg:py-28">
        <div className="mx-auto max-w-2xl text-center">
          <h2 className="text-2xl font-bold tracking-tight text-foreground sm:text-3xl">
            Built for real technical interviews.
          </h2>
          <p className="mt-3 text-muted-foreground">
            Built on a modular pipeline — every interview is unique, context-aware, and technically rigorous.
          </p>
        </div>

        <div className="mt-14 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {capabilities.map((c, i) => {
            const Icon = c.icon
            return (
              <div
                key={c.title}
                className="animate-fade-in-up flex gap-4 rounded-xl border border-border bg-card p-5 transition-shadow hover:shadow-md"
                style={{ animationDelay: `${i * 100}ms` }}
              >
                <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-primary/10">
                  <Icon className="h-4 w-4 text-primary" />
                </div>
                <div>
                  <h3 className="text-sm font-semibold text-foreground">{c.title}</h3>
                  <p className="mt-1.5 text-sm leading-relaxed text-muted-foreground">{c.description}</p>
                </div>
              </div>
            )
          })}
        </div>
      </div>
    </section>
  )
}
