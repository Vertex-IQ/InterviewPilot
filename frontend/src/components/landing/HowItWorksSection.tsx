const steps = [
  {
    number: "01",
    title: "Build Your Interview",
    description: "Candidate progress and curriculum are analyzed to create a personalized interview plan covering relevant topics.",
  },
  {
    number: "02",
    title: "Interview",
    description: "The AI asks technical questions drawn from your learning journey and adapts based on your responses in real-time.",
  },
  {
    number: "03",
    title: "Go Deeper",
    description: "Weak areas trigger targeted follow-up questions, while confirmed strengths are acknowledged and moved past.",
  },
  {
    number: "04",
    title: "Get Feedback",
    description: "Receive a structured report with specific strengths, areas for improvement, and actionable recommendations.",
  },
]

export function HowItWorksSection() {
  return (
    <section id="how-it-works" className="border-t border-border bg-secondary/30 scroll-mt-20">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-20 lg:py-28">
        <div className="mx-auto max-w-2xl text-center">
          <h2 className="text-2xl font-bold tracking-tight text-foreground sm:text-3xl">
            How it works
          </h2>
          <p className="mt-3 text-muted-foreground">
            From curriculum to personalized feedback in four clear steps.
          </p>
        </div>

        <div className="mt-14 grid gap-8 sm:grid-cols-2 lg:grid-cols-4">
          {steps.map((s, i) => (
            <div
              key={s.number}
              className="animate-fade-in-up relative"
              style={{ animationDelay: `${i * 150}ms` }}
            >
              <span className="text-5xl font-extrabold text-primary/10">{s.number}</span>
              <h3 className="mt-2 text-base font-semibold text-foreground">{s.title}</h3>
              <p className="mt-2 text-sm leading-relaxed text-muted-foreground">{s.description}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
