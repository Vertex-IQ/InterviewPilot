import { useEffect, useState } from "react"
import { useNavigate } from "../lib/router"
import { Card } from "../components/ui/Card"
import { Button } from "../components/ui/Button"
import { Input } from "../components/ui/Input"
import { Briefcase } from "lucide-react"
import { fetchApi } from "../services/api"

export function JobCreationPage({ jobId }: { jobId?: string }) {
  const navigate = useNavigate()
  const [formData, setFormData] = useState({
    title: "",
    description: "",
    required_skills: "",
    preferred_skills: "",
    min_experience: "",
    education: "",
    job_type: "",
    location: ""
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const isEditing = Boolean(jobId)

  useEffect(() => {
    if (!jobId) return
    fetchApi<typeof formData>(`/api/jobs/${jobId}`).then(job => setFormData({
      title: job.title, description: job.description, required_skills: job.required_skills,
      preferred_skills: job.preferred_skills, min_experience: job.min_experience, education: job.education, job_type: job.job_type || "", location: job.location || ""
    })).catch(() => setError("Unable to load this job."))
  }, [jobId])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    
    try {
      const job = await fetchApi<{ id: string }>('/api/jobs' + (jobId ? `/${jobId}` : ''), {
        method: isEditing ? "PUT" : "POST",
        body: JSON.stringify(formData)
      })
      alert(isEditing ? "Job updated successfully." : "Job created successfully.")
      navigate(`/recruiter/jobs${isEditing ? `/${job.id}` : ''}`)
    } catch (err: any) {
      setError(err.message || "An error occurred")
    } finally {
      setLoading(false)
    }
  }

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    setFormData(prev => ({ ...prev, [e.target.name]: e.target.value }))
  }

  return (
    <div className="mx-auto max-w-2xl px-4 py-12 animate-in fade-in slide-in-from-bottom-4 duration-500">
      <div className="mb-8 flex items-center gap-3">
        <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-primary/10 text-primary">
          <Briefcase className="h-6 w-6" />
        </div>
        <div>
            <h1 className="text-3xl font-bold tracking-tight">{isEditing ? "Edit Job Opening" : "Create Job Opening"}</h1>
            <p className="text-muted-foreground mt-1">Define requirements for AI candidate screening.</p>
        </div>
      </div>

      <Card className="p-6 shadow-md">
        <form onSubmit={handleSubmit} className="space-y-4">
          {error && <div className="p-3 text-sm text-destructive-foreground bg-destructive/10 rounded-md border border-destructive/20">{error}</div>}
          
          <div>
            <label className="text-sm font-medium mb-1 block">Job Title</label>
            <Input name="title" value={formData.title} onChange={handleChange} required placeholder="Senior Data Engineer" />
          </div>
          
          <div>
            <label className="text-sm font-medium mb-1 block">Job Description</label>
            <textarea 
              name="description" 
              value={formData.description} 
              onChange={handleChange} 
              required 
              rows={5}
              className="flex w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
              placeholder="Describe the role and responsibilities..."
            />
          </div>

          <div>
            <label className="text-sm font-medium mb-1 block">Required Skills <span className="text-muted-foreground font-normal">(Comma separated)</span></label>
            <Input name="required_skills" value={formData.required_skills} onChange={handleChange} required placeholder="Python, SQL, AWS" />
          </div>
          
          <div>
            <label className="text-sm font-medium mb-1 block">Preferred Skills <span className="text-muted-foreground font-normal">(Comma separated)</span></label>
            <Input name="preferred_skills" value={formData.preferred_skills} onChange={handleChange} placeholder="Docker, Kubernetes" />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="text-sm font-medium mb-1 block">Minimum Experience</label>
              <Input name="min_experience" value={formData.min_experience} onChange={handleChange} required placeholder="5 years" />
            </div>
            <div>
              <label className="text-sm font-medium mb-1 block">Education</label>
              <Input name="education" value={formData.education} onChange={handleChange} required placeholder="BS in Computer Science" />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div><label className="text-sm font-medium mb-1 block">Job Type</label><Input name="job_type" value={formData.job_type} onChange={handleChange} placeholder="Full-time" /></div>
            <div><label className="text-sm font-medium mb-1 block">Location</label><Input name="location" value={formData.location} onChange={handleChange} placeholder="Remote or city" /></div>
          </div>

          <Button type="submit" className="w-full mt-6" disabled={loading}>
            {loading ? "Saving..." : isEditing ? "Save Changes" : "Create Job"}
          </Button>
        </form>
      </Card>
    </div>
  )
}
