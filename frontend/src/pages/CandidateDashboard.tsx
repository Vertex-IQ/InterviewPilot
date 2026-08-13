import { useState, useEffect } from "react"
import { useNavigate } from "../lib/router"
import { Card } from "../components/ui/Card"
import { Button } from "../components/ui/Button"
import { Briefcase } from "lucide-react"
import { fetchApi } from "../services/api"

export function CandidateDashboard() {
  const navigate = useNavigate()
  const [applications, setApplications] = useState<any[]>([])
  const [jobs, setJobs] = useState<Record<string, any>>({})
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const loadData = async () => {
      try {
        const [apps, jobsList] = await Promise.all([
          fetchApi<any[]>('/applications'),
          fetchApi<any[]>('/jobs')
        ])
        
        const jobsMap: Record<string, any> = {}
        jobsList.forEach((j: any) => jobsMap[j.id] = j)
        
        setJobs(jobsMap)
        setApplications(apps)
      } catch (err) {
        console.error(err)
      } finally {
        setLoading(false)
      }
    }
    loadData()
  }, [])

  return (
    <div className="mx-auto max-w-5xl px-4 py-12 animate-in fade-in slide-in-from-bottom-4 duration-500">
      <div className="mb-8 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-primary/10 text-primary">
            <Briefcase className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-3xl font-bold tracking-tight">My Applications</h1>
            <p className="text-muted-foreground mt-1">Track the status of your job applications.</p>
          </div>
        </div>
        <Button onClick={() => navigate('/candidate/jobs')}>
          Browse Jobs
        </Button>
      </div>

      <Card className="overflow-hidden border border-border shadow-sm">
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="text-xs uppercase bg-muted/50 text-muted-foreground border-b border-border">
              <tr>
                <th className="px-6 py-4 font-medium">Job Title</th>
                <th className="px-6 py-4 font-medium">Date Applied</th>
                <th className="px-6 py-4 font-medium">Status</th>
                <th className="px-6 py-4 font-medium text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {loading ? (
                <tr>
                  <td colSpan={4} className="px-6 py-8 text-center text-muted-foreground">Loading applications...</td>
                </tr>
              ) : applications.length === 0 ? (
                <tr>
              <td colSpan={4} className="px-6 py-8 text-center text-muted-foreground">You haven't applied to any jobs yet. Browse jobs to find your next opportunity.</td>
                </tr>
              ) : (
                applications.map(app => (
                  <tr key={app.id} className="hover:bg-muted/30 transition-colors">
                    <td className="px-6 py-4 text-foreground font-medium">{jobs[app.job_id]?.title || app.job_id}</td>
                    <td className="px-6 py-4 text-muted-foreground">
                      {new Date(app.created_at || Date.now()).toLocaleDateString()}
                    </td>
                    <td className="px-6 py-4">
                      <span className={`text-xs font-medium px-2.5 py-1 rounded-md border ${
                        app.status === 'SHORTLISTED' ? 'bg-green-50 text-green-700 border-green-200 dark:bg-green-900/20 dark:text-green-400 dark:border-green-900/50' :
                        app.status === 'REJECTED' ? 'bg-red-50 text-red-700 border-red-200 dark:bg-red-900/20 dark:text-red-400 dark:border-red-900/50' :
                        app.status === 'SCREENING' ? 'bg-yellow-50 text-yellow-700 border-yellow-200 dark:bg-yellow-900/20 dark:text-yellow-400 dark:border-yellow-900/50' :
                        'bg-blue-50 text-blue-700 border-blue-200 dark:bg-blue-900/20 dark:text-blue-400 dark:border-blue-900/50'
                      }`}>
                        {app.status}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-right">
                      <Button size="sm" variant="outline" onClick={() => navigate(`/candidate/applications/${app.id}`)}>View Application</Button>
                      {app.status === 'SHORTLISTED' && (
                        <Button 
                          size="sm" 
                          onClick={() => navigate(`/interview?candidateId=${app.id}`)}
                        >
                          Start Interview
                        </Button>
                      )}
                      {app.status !== 'SHORTLISTED' && (
                        <span className="text-xs text-muted-foreground italic">Pending Review</span>
                      )}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  )
}
