import { Button } from "../ui/Button"
import { ArrowRight } from "lucide-react"
import { useNavigate } from "../../lib/router"

export function CTASection() {
  const navigate = useNavigate()

  return (
    <section className="border-t border-border bg-secondary/30">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-20 lg:py-28">
        <div className="mx-auto max-w-xl text-center">
          <h2 className="text-2xl font-bold tracking-tight text-foreground sm:text-3xl">
            Ready to see how you really perform?
          </h2>
          <p className="mt-4 text-muted-foreground">
            Take an interview shaped around what you've learned — and get
            structured, actionable feedback.
          </p>
          <div className="mt-8">
            <Button
              size="lg"
              onClick={() => navigate("/interview")}
              className="gap-2"
            >
              Start Interview
              <ArrowRight className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </div>
    </section>
  )
}
