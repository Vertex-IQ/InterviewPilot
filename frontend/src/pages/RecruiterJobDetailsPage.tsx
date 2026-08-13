import { useEffect, useState } from "react"
import { Briefcase } from "lucide-react"
import { Button } from "../components/ui/Button"
import { Card } from "../components/ui/Card"
import { fetchApi } from "../services/api"
import { useNavigate } from "../lib/router"

type Job = { id: string; title: string; description: string; required_skills: string; preferred_skills: string; min_experience: string; education: string; job_type?: string; location?: string; status: string; created_at: string }
type Application = { job_id: string; status: string }
export function RecruiterJobDetailsPage({ jobId }: { jobId: string }) {
  const navigate = useNavigate(); const [job, setJob] = useState<Job | null>(null); const [applications, setApplications] = useState<Application[]>([]); const [error, setError] = useState(false)
  useEffect(() => { Promise.all([fetchApi<Job>(`/api/jobs/${jobId}`), fetchApi<Application[]>("/api/applications")]).then(([jobData, apps]) => { setJob(jobData); setApplications(apps.filter(app => app.job_id === jobId)) }).catch(() => setError(true)) }, [jobId])
  if (error) return <div className="p-12 text-center text-destructive">Unable to load this job.</div>
  if (!job) return <div className="p-12 text-center text-muted-foreground">Loading job...</div>
  const fields = [["Required Skills", job.required_skills], ["Preferred Skills", job.preferred_skills || "None"], ["Minimum Experience", job.min_experience], ["Education", job.education], ["Job Type", job.job_type || "Not specified"], ["Location", job.location || "Not specified"], ["Status", job.status], ["Created Date", new Date(job.created_at).toLocaleDateString()], ["Applications", String(applications.length)], ["Shortlisted", String(applications.filter(app => app.status === "SHORTLISTED").length)], ["Interviews", String(applications.filter(app => app.status.startsWith("INTERVIEW_")).length)]]
  return <div className="mx-auto max-w-4xl px-4 py-12"><div className="mb-8 flex items-center justify-between"><div className="flex items-center gap-3"><div className="flex h-12 w-12 items-center justify-center rounded-xl bg-primary/10 text-primary"><Briefcase className="h-6 w-6" /></div><div><h1 className="text-3xl font-bold">{job.title}</h1><p className="text-muted-foreground">Job details</p></div></div><Button variant="outline" onClick={() => navigate("/recruiter/jobs")}>Back to My Jobs</Button></div><Card className="space-y-6 p-6"><div><h2 className="mb-2 text-lg font-semibold">Description</h2><p className="whitespace-pre-wrap text-muted-foreground">{job.description}</p></div><div className="grid gap-5 sm:grid-cols-2">{fields.map(([name, value]) => <div key={name}><p className="text-xs font-medium uppercase text-muted-foreground">{name}</p><p className="mt-1 text-sm">{value}</p></div>)}</div><div className="flex gap-3"><Button onClick={() => navigate(`/recruiter/jobs/${job.id}/edit`)}>Edit Job</Button><Button variant="outline" onClick={() => navigate(`/recruiter/applications?job=${job.id}`)}>View Applications</Button></div></Card></div>
}
