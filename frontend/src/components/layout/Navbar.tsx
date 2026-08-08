import { Bot, Menu, X } from "lucide-react"
import { ThemeToggle } from "../ui/ThemeToggle"
import { Button } from "../ui/Button"
import { useNavigate } from "../../lib/router"
import { useState } from "react"

export function Navbar() {
  const [mobileOpen, setMobileOpen] = useState(false)
  const navigate = useNavigate()

  const scrollTo = (id: string) => {
    setMobileOpen(false)
    const el = document.getElementById(id)
    if (el) el.scrollIntoView({ behavior: "smooth" })
  }

  return (
    <header className="sticky top-0 z-50 w-full border-b border-border bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
        {/* Brand */}
        <button
          onClick={() => navigate("/")}
          className="flex items-center gap-2 font-bold text-lg tracking-tight text-foreground cursor-pointer"
        >
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary/10">
            <Bot className="h-4.5 w-4.5 text-primary" />
          </div>
          <span>InterviewPilot</span>
        </button>

        {/* Desktop nav */}
        <nav className="hidden md:flex items-center gap-8 text-sm font-medium" aria-label="Main navigation">
          <button onClick={() => scrollTo("how-it-works")} className="text-muted-foreground transition-colors hover:text-foreground cursor-pointer">
            How it works
          </button>
          <button onClick={() => scrollTo("capabilities")} className="text-muted-foreground transition-colors hover:text-foreground cursor-pointer">
            Capabilities
          </button>
        </nav>

        {/* Desktop right */}
        <div className="hidden md:flex items-center gap-3">
          <ThemeToggle />
          <Button size="sm" onClick={() => navigate("/candidates")}>
            Start Interview
          </Button>
        </div>

        {/* Mobile toggle */}
        <div className="flex md:hidden items-center gap-2">
          <ThemeToggle />
          <Button
            variant="ghost"
            size="icon"
            onClick={() => setMobileOpen(!mobileOpen)}
            aria-label={mobileOpen ? "Close menu" : "Open menu"}
          >
            {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </Button>
        </div>
      </div>

      {/* Mobile menu */}
      {mobileOpen && (
        <div className="md:hidden border-t border-border bg-background px-4 pb-4 pt-2">
          <nav className="flex flex-col gap-3" aria-label="Mobile navigation">
            <button
              onClick={() => scrollTo("how-it-works")}
              className="text-left text-sm font-medium text-muted-foreground transition-colors hover:text-foreground py-2 cursor-pointer"
            >
              How it works
            </button>
            <button
              onClick={() => scrollTo("capabilities")}
              className="text-left text-sm font-medium text-muted-foreground transition-colors hover:text-foreground py-2 cursor-pointer"
            >
              Capabilities
            </button>
            <Button size="sm" className="w-full mt-1" onClick={() => { setMobileOpen(false); navigate("/candidates") }}>
              Start Interview
            </Button>
          </nav>
        </div>
      )}
    </header>
  )
}
