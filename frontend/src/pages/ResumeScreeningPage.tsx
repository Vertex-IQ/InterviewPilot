import { useState, useEffect } from "react"
import { useNavigate } from "../lib/router"
import { Card } from "../components/ui/Card"
import { Button } from "../components/ui/Button"
import { FileText, CheckCircle2, XCircle, AlertCircle, PlayCircle } from "lucide-react"
import { fetchApi } from "../services/api"

export function ResumeScreeningPage({ applicationId }: { applicationId: string }) {
  const navigate = useNavigate()
  const [app, setApp] = useState<any>(null)
  const [job, setJob] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [screening, setScreening] = useState(false)
  const [actionLoading, setActionLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchData()
  }, [applicationId])

  const fetchData = async () => {
    try {
      const appData = await fetchApi<any>(`/api/applications/${applicationId}`)
      setApp(appData)

      setJob(await fetchApi<any>(`/api/jobs/${appData.job_id}`))
    } catch (err: any) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleScreen = async () => {
    setScreening(true)
    setError(null)
    try {
      await fetchApi(`/api/applications/${applicationId}/screen`, { method: "POST" })
      await fetchData()
    } catch (err: any) {
      setError(err.message)
    } finally {
      setScreening(false)
    }
  }

  const handleStatusUpdate = async (status: "shortlist" | "reject") => {
    setActionLoading(true)
    setError(null)
    try {
      await fetchApi(`/api/applications/${applicationId}/${status}`, { method: "POST" })
      await fetchData()
    } catch (err: any) {
      setError(err.message)
    } finally {
      setActionLoading(false)
    }
  }

  if (loading) {
    return <div className="p-12 text-center text-muted-foreground">Loading application data...</div>
  }

  if (!app) {
    return <div className="p-12 text-center text-destructive">Application not found</div>
  }

  const prof = app.candidate_profile
  const sr = app.screening_result

  return (
    <div className="mx-auto max-w-5xl px-4 py-12 animate-in fade-in slide-in-from-bottom-4 duration-500">
      <div className="mb-8 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-primary/10 text-primary">
            <FileText className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-3xl font-bold tracking-tight">Resume Screening</h1>
            <p className="text-muted-foreground mt-1">
              Candidate: <span className="text-foreground font-medium">{prof?.name || 'Unknown'}</span> | 
              Applied For: <span className="text-foreground font-medium">{job?.title || app.job_id}</span>
            </p>
          </div>
        </div>
        <Button variant="outline" onClick={() => navigate("/applications")}>Back to Dashboard</Button>
      </div>

      {error && <div className="mb-6 p-4 text-sm text-destructive-foreground bg-destructive/10 rounded-md border border-destructive/20">{error}</div>}

      {!sr ? (
        <Card className="p-12 text-center flex flex-col items-center justify-center shadow-md">
          <div className="h-16 w-16 bg-muted rounded-full flex items-center justify-center mb-4">
            <AlertCircle className="h-8 w-8 text-muted-foreground" />
          </div>
          <h2 className="text-xl font-bold mb-2">Not Screened Yet</h2>
          <p className="text-muted-foreground mb-6 max-w-md">
            This candidate's resume has been parsed but not yet screened against the job requirements.
          </p>
          <Button onClick={handleScreen} disabled={screening} className="w-48">
            {screening ? "Analyzing Candidate..." : "Run AI Screening"}
          </Button>
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {/* Main Info Column */}
          <div className="md:col-span-2 space-y-6">
            <Card className="p-6 shadow-md">
              <h2 className="text-lg font-bold mb-4">Skills Match</h2>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <h3 className="text-sm font-medium text-green-600 dark:text-green-400 mb-3 flex items-center gap-2">
                    <CheckCircle2 className="h-4 w-4" /> Matched Skills
                  </h3>
                  <ul className="space-y-2">
                    {sr.skills_matched?.map((skill: string, i: number) => (
                      <li key={i} className="text-sm flex items-start gap-2">
                        <span className="text-green-500 mt-0.5">✓</span>
                        <span className="text-foreground">{skill}</span>
                      </li>
                    ))}
                    {!sr.skills_matched?.length && <li className="text-sm text-muted-foreground italic">None found</li>}
                  </ul>
                </div>
                <div>
                  <h3 className="text-sm font-medium text-red-600 dark:text-red-400 mb-3 flex items-center gap-2">
                    <XCircle className="h-4 w-4" /> Missing / Concerns
                  </h3>
                  <ul className="space-y-2">
                    {sr.skills_missing?.map((skill: string, i: number) => (
                      <li key={i} className="text-sm flex items-start gap-2">
                        <span className="text-red-500 mt-0.5">✗</span>
                        <span className="text-foreground">{skill}</span>
                      </li>
                    ))}
                    {!sr.skills_missing?.length && <li className="text-sm text-muted-foreground italic">None identified</li>}
                  </ul>
                </div>
              </div>
            </Card>

            <Card className="p-6 shadow-md">
              <h2 className="text-lg font-bold mb-4">Experience & Education</h2>
              <div className="space-y-4 text-sm">
                <div>
                  <span className="font-semibold text-foreground block mb-1">Experience Match:</span>
                  <span className="text-muted-foreground">{sr.experience_match}</span>
                </div>
                <div>
                  <span className="font-semibold text-foreground block mb-1">Education Match:</span>
                  <span className="text-muted-foreground">{sr.education_match}</span>
                </div>
              </div>
            </Card>

            <Card className="p-6 shadow-md">
              <h2 className="text-lg font-bold mb-4">AI Analysis</h2>
              <div className="space-y-4">
                <div>
                  <h3 className="text-sm font-semibold mb-2">Strengths</h3>
                  <ul className="list-disc pl-5 text-sm text-muted-foreground space-y-1">
                    {sr.strengths?.map((s: string, i: number) => <li key={i}>{s}</li>)}
                  </ul>
                </div>
                <div>
                  <h3 className="text-sm font-semibold mb-2">Concerns</h3>
                  <ul className="list-disc pl-5 text-sm text-muted-foreground space-y-1">
                    {sr.concerns?.map((c: string, i: number) => <li key={i}>{c}</li>)}
                    {!sr.concerns?.length && <li>None</li>}
                  </ul>
                </div>
              </div>
            </Card>
          </div>

          {/* Action Column */}
          <div className="space-y-6">
            <Card className="p-6 text-center border-primary/20 bg-primary/5 shadow-md">
              <div className="text-sm font-medium text-muted-foreground mb-2">Match Score</div>
              <div className={`text-6xl font-black ${
                sr.match_score >= 80 ? 'text-green-600 dark:text-green-500' :
                sr.match_score >= 60 ? 'text-yellow-600 dark:text-yellow-500' :
                'text-red-600 dark:text-red-500'
              }`}>
                {sr.match_score}%
              </div>
              <div className="mt-4 text-sm font-medium">
                Recommendation: <span className="uppercase font-bold">{sr.recommendation}</span>
              </div>
            </Card>

            <Card className="p-6 shadow-md">
              <h2 className="text-sm font-bold mb-4 uppercase tracking-wider text-muted-foreground">Decision</h2>
              <div className="space-y-3">
                <Button 
                  className="w-full bg-green-600 hover:bg-green-700 text-white" 
                  onClick={() => handleStatusUpdate("shortlist")}
                  disabled={actionLoading || app.status === 'SHORTLISTED'}
                >
                  {app.status === 'SHORTLISTED' ? "✓ Shortlisted" : "Shortlist"}
                </Button>
                <Button 
                  className="w-full" 
                  variant="destructive"
                  onClick={() => handleStatusUpdate("reject")}
                  disabled={actionLoading || app.status === 'REJECTED'}
                >
                  {app.status === 'REJECTED' ? "✓ Rejected" : "Reject"}
                </Button>
              </div>
            </Card>

            {app.status === 'SHORTLISTED' && (
              <Card className="p-6 border-green-200 dark:border-green-900/50 bg-green-50/50 dark:bg-green-900/10 shadow-md">
                <h2 className="text-sm font-bold mb-4 uppercase tracking-wider text-green-800 dark:text-green-400">Next Steps</h2>
                <Button 
                  className="w-full flex items-center justify-center gap-2 bg-primary text-primary-foreground hover:bg-primary/90" 
                  onClick={() => window.location.href = `/interview?candidateId=${app.id}`}
                >
                  <PlayCircle className="h-4 w-4" /> Start Interview
                </Button>
              </Card>
            )}
            
            {app.status === 'REJECTED' && (
              <Card className="p-6 border-red-200 dark:border-red-900/50 bg-red-50/50 dark:bg-red-900/10 shadow-md">
                <div className="text-sm text-red-800 dark:text-red-400 flex items-center gap-2 justify-center font-medium">
                  <XCircle className="h-4 w-4" /> Candidate Rejected
                </div>
              </Card>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
