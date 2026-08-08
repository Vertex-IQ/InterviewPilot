import type { InterviewStatistics } from "../../data/mockFeedback"
import { MessageCircle, Zap, BookOpen, CheckCircle2 } from "lucide-react"

interface InterviewStatsProps {
  stats: InterviewStatistics
}

type StatItem = {
  key: keyof InterviewStatistics
  label: string
  icon: React.FC<{ className?: string }>
  suffix?: string
}

const statItems: StatItem[] = [
  { key: "questionsAsked",    label: "Questions Asked",     icon: MessageCircle },
  { key: "adaptiveFollowUps", label: "Adaptive Follow-ups", icon: Zap          },
  { key: "curriculumAreas",   label: "Curriculum Areas",    icon: BookOpen     },
  { key: "completion",        label: "Completion",           icon: CheckCircle2, suffix: "%" },
]

export function InterviewStats({ stats }: InterviewStatsProps) {
  return (
    <div className="rounded-2xl border border-border bg-card p-6 shadow-sm sm:p-8">
      <h2 className="text-lg font-bold text-foreground">Interview Statistics</h2>

      <div className="mt-6 grid grid-cols-2 gap-4 sm:grid-cols-4">
        {statItems.map(({ key, label, icon: Icon, suffix }) => (
          <div key={key} className="flex flex-col items-center rounded-xl border border-border bg-secondary/30 p-4 text-center">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary/10">
              <Icon className="h-4 w-4 text-primary" />
            </div>
            <p className="mt-2 text-2xl font-bold text-foreground">
              {stats[key as keyof InterviewStatistics]}{suffix ?? ""}
            </p>
            <p className="mt-1 text-xs text-muted-foreground">{label}</p>
          </div>
        ))}
      </div>
    </div>
  )
}
