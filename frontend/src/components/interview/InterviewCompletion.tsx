import { CheckCircle, Home, FileText } from "lucide-react"
import { Button } from "../ui/Button"
import { useNavigate } from "../../lib/router"

export function InterviewCompletion() {
  const navigate = useNavigate()

  const candidateId = new URLSearchParams(window.location.search).get("candidateId") ?? ""
  const feedbackUrl = candidateId ? `/feedback?candidateId=${candidateId}` : "/feedback"

  return (
    <div className="mx-auto flex max-w-lg flex-col items-center justify-center py-20 text-center animate-fade-in-up">
      <div className="flex h-16 w-16 items-center justify-center rounded-full bg-primary/10">
        <CheckCircle className="h-8 w-8 text-primary" />
      </div>
      
      <h1 className="mt-6 text-3xl font-bold tracking-tight text-foreground">
        Interview Complete
      </h1>
      
      <p className="mt-4 text-lg text-muted-foreground leading-relaxed">
        Your interview has been completed. Your performance report is ready.
      </p>

      <div className="mt-10 flex flex-col gap-4 w-full sm:w-auto">
        <Button size="lg" className="gap-2 w-full" onClick={() => navigate(feedbackUrl)}>
          <FileText className="h-4 w-4" />
          View Feedback
        </Button>
        <Button variant="outline" size="lg" className="gap-2 w-full" onClick={() => navigate("/")}>
          <Home className="h-4 w-4 text-muted-foreground" />
          Return Home
        </Button>
      </div>
    </div>
  )
}
