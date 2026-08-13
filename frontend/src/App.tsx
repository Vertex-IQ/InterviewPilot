import { Layout } from "./components/layout/Layout"
import { LandingPage } from "./pages/LandingPage"
import { InterviewPage } from "./pages/InterviewPage"
import { CandidatesPage } from "./pages/CandidatesPage"
import { FeedbackPage } from "./pages/FeedbackPage"
import { JobCreationPage } from "./pages/JobCreationPage"
import { CandidateApplicationPage } from "./pages/CandidateApplicationPage"
import { ApplicationsDashboard } from "./pages/ApplicationsDashboard"
import { ResumeScreeningPage } from "./pages/ResumeScreeningPage"
import { LoginPage } from "./pages/LoginPage"
import { RegisterPage } from "./pages/RegisterPage"
import { CandidateDashboard } from "./pages/CandidateDashboard"
import { RecruiterJobsPage } from "./pages/RecruiterJobsPage"
import { RecruiterJobDetailsPage } from "./pages/RecruiterJobDetailsPage"
import { RecruiterApplicationsPage } from "./pages/RecruiterApplicationsPage"
import { RecruiterApplicationDetailsPage } from "./pages/RecruiterApplicationDetailsPage"
import { CandidateJobsPage } from "./pages/CandidateJobsPage"
import { CandidateJobDetailsPage } from "./pages/CandidateJobDetailsPage"
import { CandidateApplicationDetailsPage } from "./pages/CandidateApplicationDetailsPage"
import { ProtectedRoute } from "./components/auth/ProtectedRoute"
import { usePath } from "./lib/router"

function App() {
  const path = usePath()

  const renderPage = () => {
    // Public routes
    if (path === "/") return <LandingPage />
    if (path === "/login") return <LoginPage />
    if (path === "/register") return <RegisterPage />
    
    // Legacy / demo pages (should probably be restricted or removed later, but keeping for now as per instructions)
    if (path === "/candidates") return <CandidatesPage />
    if (path === "/interview") return <InterviewPage />
    if (path === "/feedback") return <FeedbackPage />
    
    // Recruiter Only Routes
    if (path === "/jobs/new" || path === "/recruiter/jobs/new") return <ProtectedRoute allowedRoles={['RECRUITER']}><JobCreationPage /></ProtectedRoute>
    if (path === "/recruiter/home" || path === "/recruiter/dashboard" || path === "/applications") return <ProtectedRoute allowedRoles={['RECRUITER']}><ApplicationsDashboard /></ProtectedRoute>
    if (path === "/recruiter/jobs") return <ProtectedRoute allowedRoles={['RECRUITER']}><RecruiterJobsPage /></ProtectedRoute>
    if (path === "/recruiter/applications") return <ProtectedRoute allowedRoles={['RECRUITER']}><RecruiterApplicationsPage /></ProtectedRoute>
    if (path.startsWith("/recruiter/applications/") && path.endsWith("/screening")) return <ProtectedRoute allowedRoles={['RECRUITER']}><ResumeScreeningPage applicationId={path.split("/")[3]} /></ProtectedRoute>
    if (path.startsWith("/recruiter/applications/")) return <ProtectedRoute allowedRoles={['RECRUITER']}><RecruiterApplicationDetailsPage applicationId={path.split("/")[3]} /></ProtectedRoute>
    if (path.startsWith("/recruiter/jobs/") && path.endsWith("/edit")) {
      const jobId = path.split("/")[3]
      return <ProtectedRoute allowedRoles={['RECRUITER']}><JobCreationPage jobId={jobId} /></ProtectedRoute>
    }
    if (path.startsWith("/recruiter/jobs/")) {
      const jobId = path.split("/")[3]
      return <ProtectedRoute allowedRoles={['RECRUITER']}><RecruiterJobDetailsPage jobId={jobId} /></ProtectedRoute>
    }
    
    if (path.startsWith("/applications/") && path.endsWith("/screening")) {
      const appId = path.split("/")[2]
      return <ProtectedRoute allowedRoles={['RECRUITER']}><ResumeScreeningPage applicationId={appId} /></ProtectedRoute>
    }

    // Candidate Only Routes
    if (path === "/apply") return <ProtectedRoute allowedRoles={['CANDIDATE']}><CandidateApplicationPage /></ProtectedRoute>
    if (path === "/candidate/jobs") return <ProtectedRoute allowedRoles={['CANDIDATE']}><CandidateJobsPage /></ProtectedRoute>
    if (path.startsWith("/candidate/jobs/") && path.endsWith("/apply")) return <ProtectedRoute allowedRoles={['CANDIDATE']}><CandidateApplicationPage jobId={path.split("/")[3]} /></ProtectedRoute>
    if (path.startsWith("/candidate/jobs/")) return <ProtectedRoute allowedRoles={['CANDIDATE']}><CandidateJobDetailsPage jobId={path.split("/")[3]} /></ProtectedRoute>
    if (path === "/candidate/applications") return <ProtectedRoute allowedRoles={['CANDIDATE']}><CandidateDashboard /></ProtectedRoute>
    if (path.startsWith("/candidate/applications/")) return <ProtectedRoute allowedRoles={['CANDIDATE']}><CandidateApplicationDetailsPage applicationId={path.split("/")[3]} /></ProtectedRoute>
    if (path === "/candidate") return <ProtectedRoute allowedRoles={['CANDIDATE']}><CandidateDashboard /></ProtectedRoute>
    if (path === "/candidate/dashboard") return <ProtectedRoute allowedRoles={['CANDIDATE']}><CandidateDashboard /></ProtectedRoute>
    
    // Not found fallback
    return <LandingPage />
  }

  return <Layout>{renderPage()}</Layout>
}

export default App
