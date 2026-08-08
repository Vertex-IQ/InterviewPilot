import { Badge } from "../ui/Badge"
import { AnswerContext } from "./AnswerContext"
import { Sparkles, BookOpen } from "lucide-react"

interface QuestionCardProps {
  day: number
  topic: string
  difficulty: string
  questionIndex: number
  totalQuestions: number
  questionText: string
  isFollowUp?: boolean
  followUpCount?: number
  previousAnswer?: string
}

export function QuestionCard({
  day,
  topic,
  difficulty,
  questionIndex,
  totalQuestions,
  questionText,
  isFollowUp = false,
  followUpCount = 0,
  previousAnswer = ""
}: QuestionCardProps) {
  return (
    <div className="flex flex-col gap-6">
      {isFollowUp && previousAnswer && (
        <AnswerContext previousAnswer={previousAnswer} />
      )}
      
      <div className={`rounded-2xl border bg-card p-6 shadow-sm transition-all sm:p-8 ${isFollowUp ? "border-primary/40 ring-1 ring-primary/10" : "border-border"}`}>
      <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
        
        {/* Metadata */}
        <div className="flex flex-col items-start gap-2">
          {isFollowUp ? (
            <Badge variant="outline" className="border-primary/30 bg-primary/5 text-primary text-[10px] tracking-widest uppercase gap-1.5 py-1">
              <Sparkles className="h-3 w-3" />
              Adaptive Follow-up {followUpCount > 0 ? `${followUpCount} of 2` : ""}
            </Badge>
          ) : (
            <Badge variant="outline" className="border-border text-muted-foreground text-[10px] tracking-widest uppercase gap-1.5 py-1">
              <BookOpen className="h-3 w-3" />
              Curriculum Question
            </Badge>
          )}
          
          <div className="mt-2 flex flex-col gap-1">
            <span className="text-xs font-bold uppercase tracking-wider text-muted-foreground">Day {day}</span>
            <h2 className="text-sm font-semibold text-foreground">{topic}</h2>
          </div>
        </div>

        {/* Right tags */}
        <div className="flex items-center gap-2 self-start">
          <Badge variant="secondary" className="uppercase text-[10px]">{difficulty}</Badge>
          {!isFollowUp && (
            <Badge variant="outline" className="bg-transparent border-transparent text-muted-foreground text-[10px]">
              {questionIndex + 1} of {totalQuestions}
            </Badge>
          )}
        </div>
      </div>

      {/* Main Question Text */}
      <div className="mt-8">
        <p className="text-xl font-medium leading-relaxed text-foreground sm:text-2xl sm:leading-normal">
          "{questionText}"
        </p>
      </div>
    </div>
    </div>
  )
}
