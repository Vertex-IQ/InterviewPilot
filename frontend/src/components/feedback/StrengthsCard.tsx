import type { StrengthItem } from "../../data/mockFeedback"
import { Brain, Sparkles, MessageSquare, CheckCircle2, Star, Zap } from "lucide-react"

const iconMap: Record<string, React.FC<{ className?: string }>> = {
  brain: Brain,
  sparkles: Sparkles,
  "message-square": MessageSquare,
  "check-circle": CheckCircle2,
  star: Star,
  zap: Zap,
}

interface StrengthsCardProps {
  strengths: StrengthItem[]
}

export function StrengthsCard({ strengths }: StrengthsCardProps) {
  return (
    <div className="rounded-2xl border border-border bg-card p-6 shadow-sm sm:p-8">
      <h2 className="text-lg font-bold text-foreground">Your Strengths</h2>
      <p className="mt-1 text-sm text-muted-foreground">Areas where you demonstrated clear technical proficiency.</p>

      <div className="mt-6 grid gap-4 sm:grid-cols-2">
        {strengths.map((s, i) => {
          const Icon = iconMap[s.icon] ?? Star
          return (
            <div
              key={i}
              className="flex gap-4 rounded-xl border border-border bg-secondary/20 p-4 transition-colors hover:bg-secondary/40"
            >
              <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-primary/10">
                <Icon className="h-4 w-4 text-primary" />
              </div>
              <div>
                <p className="text-sm font-semibold text-foreground">{s.title}</p>
                <p className="mt-1 text-xs leading-relaxed text-muted-foreground">{s.description}</p>
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
