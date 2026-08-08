import { Button } from "../ui/Button"
import { ArrowRight } from "lucide-react"

interface AnswerInputProps {
  value: string
  onChange: (val: string) => void
  onSubmit: () => void
  disabled?: boolean
  maxLength?: number
}

export function AnswerInput({ value, onChange, onSubmit, disabled = false, maxLength = 2000 }: AnswerInputProps) {
  const charsCount = value.length
  
  return (
    <div className="mt-6 flex flex-col gap-4">
      <div className="relative">
        <textarea
          value={value}
          onChange={(e) => onChange(e.target.value)}
          disabled={disabled}
          placeholder="Explain your reasoning clearly..."
          className="min-h-[200px] w-full resize-y rounded-xl border border-border bg-card p-5 text-base text-foreground placeholder:text-muted-foreground focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary disabled:cursor-not-allowed disabled:opacity-60"
          aria-label="Your technical answer"
        />
      </div>

      <div className="flex flex-col-reverse items-center justify-between gap-4 sm:flex-row">
        <div className="text-xs text-muted-foreground">
          {charsCount} / {maxLength} characters
        </div>
        
        <Button 
          size="lg" 
          onClick={onSubmit}
          disabled={disabled || charsCount === 0 || charsCount > maxLength}
          className="w-full sm:w-auto gap-2"
        >
          Submit Answer
          <ArrowRight className="h-4 w-4" />
        </Button>
      </div>
    </div>
  )
}
