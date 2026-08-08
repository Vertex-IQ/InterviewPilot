import { Button } from "../components/ui/Button"
import { ArrowLeft } from "lucide-react"
import { useNavigate } from "../lib/router"

export function InterviewPage() {
  const navigate = useNavigate()

  return (
    <div className="mx-auto max-w-2xl px-4 py-20 text-center">
      <h1 className="text-3xl font-bold tracking-tight text-foreground">
        Interview Session
      </h1>
      <p className="mt-3 text-muted-foreground">
        The interview experience is coming soon. This page will host the full
        adaptive technical interview powered by InterviewPilot's AI engine.
      </p>
      <div className="mt-8">
        <Button variant="outline" onClick={() => navigate("/")} className="gap-2">
          <ArrowLeft className="h-4 w-4" />
          Back to Home
        </Button>
      </div>
    </div>
  )
}
