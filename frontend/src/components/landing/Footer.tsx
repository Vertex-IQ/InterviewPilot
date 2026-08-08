import { Bot } from "lucide-react"
import { useNavigate } from "../../lib/router"

export function Footer() {
  const navigate = useNavigate()

  const scrollTo = (id: string) => {
    const el = document.getElementById(id)
    if (el) el.scrollIntoView({ behavior: "smooth" })
  }

  return (
    <footer className="border-t border-border bg-card">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-10">
        <div className="flex flex-col items-center gap-6 sm:flex-row sm:justify-between">
          {/* Brand */}
          <div className="flex items-center gap-2">
            <div className="flex h-7 w-7 items-center justify-center rounded-lg bg-primary/10">
              <Bot className="h-3.5 w-3.5 text-primary" />
            </div>
            <span className="text-sm font-semibold text-foreground">InterviewPilot</span>
          </div>

          {/* Links */}
          <nav className="flex items-center gap-6 text-sm text-muted-foreground" aria-label="Footer navigation">
            <button onClick={() => scrollTo("how-it-works")} className="transition-colors hover:text-foreground cursor-pointer">
              How it works
            </button>
            <button onClick={() => scrollTo("capabilities")} className="transition-colors hover:text-foreground cursor-pointer">
              Capabilities
            </button>
            <button onClick={() => navigate("/candidates")} className="transition-colors hover:text-foreground cursor-pointer">
              Start Interview
            </button>
          </nav>
        </div>

        <div className="mt-6 text-center text-xs text-muted-foreground sm:text-left">
          AI-powered technical interviews that adapt to you.
        </div>
      </div>
    </footer>
  )
}
