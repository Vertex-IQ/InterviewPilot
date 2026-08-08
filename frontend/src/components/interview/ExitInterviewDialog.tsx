import { Button } from "../ui/Button"

interface ExitInterviewDialogProps {
  isOpen: boolean
  onClose: () => void
  onConfirm: () => void
}

export function ExitInterviewDialog({ isOpen, onClose, onConfirm }: ExitInterviewDialogProps) {
  if (!isOpen) return null

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-background/80 backdrop-blur-sm">
      <div className="animate-in fade-in zoom-in-95 w-full max-w-md rounded-xl border border-border bg-card p-6 shadow-lg sm:p-8">
        <h2 className="text-xl font-bold text-foreground">Leave this interview?</h2>
        <p className="mt-3 text-sm text-muted-foreground leading-relaxed">
          Your current progress may be lost. Are you sure you want to exit?
        </p>
        
        <div className="mt-8 flex flex-col gap-3 sm:flex-row sm:justify-end">
          <Button variant="outline" onClick={onClose}>
            Continue Interview
          </Button>
          <Button variant="default" className="bg-destructive text-destructive-foreground hover:bg-destructive/90" onClick={onConfirm}>
            Exit Interview
          </Button>
        </div>
      </div>
    </div>
  )
}
