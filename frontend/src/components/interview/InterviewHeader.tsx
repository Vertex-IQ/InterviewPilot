import { Bot, LogOut } from "lucide-react"
import { ThemeToggle } from "../ui/ThemeToggle"
import { Button } from "../ui/Button"

interface InterviewHeaderProps {
  currentQuestionIndex: number
  totalQuestions: number
  onExit: () => void
}

export function InterviewHeader({ currentQuestionIndex, totalQuestions, onExit }: InterviewHeaderProps) {
  // Use a sensible max logic for progress bar
  const progressPercent = Math.min(((currentQuestionIndex) / totalQuestions) * 100, 100)

  return (
    <header className="sticky top-0 z-40 w-full border-b border-border bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="mx-auto flex h-16 max-w-5xl items-center justify-between px-4 sm:px-6">
        
        {/* Left: Brand */}
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary/10">
            <Bot className="h-4.5 w-4.5 text-primary" />
          </div>
          <span className="hidden font-bold tracking-tight text-foreground sm:inline-block">
            InterviewPilot
          </span>
          <span className="ml-2 hidden rounded-full bg-secondary/80 px-2.5 py-0.5 text-[10px] font-medium uppercase tracking-wider text-muted-foreground md:inline-block">
            AI Technical Interview
          </span>
          <span className="ml-2 hidden rounded-sm bg-orange-500/10 border border-orange-500/20 px-1.5 py-0.5 text-[9px] font-bold uppercase tracking-wider text-orange-600 dark:text-orange-400 md:inline-block">
            Demo Mode
          </span>
        </div>

        {/* Right: Progress & Actions */}
        <div className="flex items-center gap-4 sm:gap-6">
          <div className="flex flex-col items-end sm:items-center sm:flex-row sm:gap-4">
            <span className="text-xs font-medium text-muted-foreground">
              Question {Math.min(currentQuestionIndex + 1, totalQuestions)} of {totalQuestions}
            </span>
            <div className="hidden h-1.5 w-24 overflow-hidden rounded-full bg-secondary sm:block">
              <div 
                className="h-full bg-primary transition-all duration-500 ease-out" 
                style={{ width: `${progressPercent}%` }}
              />
            </div>
          </div>
          
          <div className="h-4 w-px bg-border" />
          
          <div className="flex items-center gap-2">
            <ThemeToggle />
            <Button variant="ghost" size="sm" onClick={onExit} className="gap-2 text-muted-foreground hover:text-foreground">
              <LogOut className="h-4 w-4" />
              <span className="hidden sm:inline-block">Exit</span>
            </Button>
          </div>
        </div>
      </div>
    </header>
  )
}
