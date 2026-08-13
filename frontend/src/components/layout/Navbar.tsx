import { Bot, Home, Menu, X, LogOut, User as UserIcon } from "lucide-react"
import { ThemeToggle } from "../ui/ThemeToggle"
import { Button } from "../ui/Button"
import { useNavigate, usePath } from "../../lib/router"
import { useState } from "react"
import { useAuth } from "../../context/AuthContext"

export function Navbar() {
  const [mobileOpen, setMobileOpen] = useState(false)
  const navigate = useNavigate()
  const path = usePath()
  const { user, isAuthenticated, logout } = useAuth()
  const navClass = (active: boolean) => `rounded-md px-2.5 py-1.5 transition-colors cursor-pointer ${active ? "bg-primary/10 text-primary" : "text-muted-foreground hover:bg-muted hover:text-foreground"}`
  const recruiterHome = "/"
  const isRecruiterJobDetail = /^\/recruiter\/jobs\/[^/]+$/.test(path) && path !== "/recruiter/jobs/new"
  const isRecruiterJobEdit = /^\/recruiter\/jobs\/[^/]+\/edit$/.test(path)
  const isRecruiterJobsActive = path === "/recruiter/jobs" || isRecruiterJobDetail
  const isRecruiterCreateJobActive = path === "/recruiter/jobs/new" || isRecruiterJobEdit
  const isRecruiterApplicationsActive = path === "/recruiter/applications" || path.startsWith("/recruiter/applications/")
  const candidateHomeActive = path === "/candidate" || path === "/candidate/dashboard"
  const candidateJobsActive = path === "/candidate/jobs" || path.startsWith("/candidate/jobs/")
  const candidateApplicationsActive = path === "/candidate/applications" || path.startsWith("/candidate/applications/")

  const scrollTo = (id: string) => {
    setMobileOpen(false)
    const el = document.getElementById(id)
    if (el) el.scrollIntoView({ behavior: "smooth" })
  }

  const handleLogout = () => {
    logout();
    navigate('/login');
  }

  return (
    <header className="sticky top-0 z-50 w-full border-b border-border bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="flex h-16 w-full items-center justify-between px-4 sm:px-6 lg:px-8">
        <div className="flex items-center">
          {/* Brand */}
          <button
            onClick={() => navigate("/")}
            className="flex items-center gap-2 font-bold text-lg tracking-tight text-foreground cursor-pointer"
          >
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary/10">
              <Bot className="h-4.5 w-4.5 text-primary" />
            </div>
            <span className="hidden sm:inline-block">InterviewPilot</span>
          </button>

          {/* Desktop nav */}
          <nav className="ml-8 hidden items-center gap-8 text-sm font-medium md:flex" aria-label="Main navigation">
            <button
              onClick={() => navigate(recruiterHome)}
              className={`flex items-center gap-1.5 ${navClass(path === recruiterHome)}`}
              aria-current={path === recruiterHome ? "page" : undefined}
            >
              <Home className="h-4 w-4" />
              Home
            </button>
            {isAuthenticated && user?.role === 'RECRUITER' && (
              <>
                <button onClick={() => navigate("/recruiter/dashboard")} className={navClass(path === "/recruiter/dashboard" || path === "/applications")}>
                  Dashboard
                </button>
                <button onClick={() => navigate("/recruiter/jobs")} className={navClass(isRecruiterJobsActive)}>
                  Jobs
                </button>
                <button onClick={() => navigate("/recruiter/applications")} className={navClass(isRecruiterApplicationsActive)}>
                  Applications
                </button>
                <button onClick={() => navigate("/recruiter/jobs/new")} className={navClass(isRecruiterCreateJobActive)}>
                  Create Job
                </button>
              </>
            )}
            {isAuthenticated && user?.role === 'CANDIDATE' && <><button onClick={() => navigate("/candidate")} className={navClass(candidateHomeActive)}>Home</button><button onClick={() => navigate("/candidate/jobs")} className={navClass(candidateJobsActive)}>Jobs</button><button onClick={() => navigate("/candidate/applications")} className={navClass(candidateApplicationsActive)}>My Applications</button></>}
          </nav>
        </div>

        {/* Desktop right */}
        <div className="hidden md:flex items-center gap-3">
          <ThemeToggle />
          
          {isAuthenticated ? (
            <div className="flex items-center gap-4 ml-4">
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <UserIcon className="w-4 h-4" />
                <span className="truncate max-w-[100px]">{user?.name}</span>
              </div>
              <Button size="sm" variant="ghost" onClick={handleLogout} title="Logout">
                <LogOut className="h-4 w-4" />
              </Button>
            </div>
          ) : (
            <div className="flex gap-2">
              <Button size="sm" variant="outline" onClick={() => navigate("/login")}>
                Login
              </Button>
              <Button size="sm" onClick={() => navigate("/register")}>
                Register
              </Button>
            </div>
          )}
        </div>

        {/* Mobile toggle */}
        <div className="flex md:hidden items-center gap-2">
          <ThemeToggle />
          <Button
            variant="ghost"
            size="icon"
            onClick={() => setMobileOpen(!mobileOpen)}
            aria-label={mobileOpen ? "Close menu" : "Open menu"}
          >
            {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </Button>
        </div>
      </div>

      {/* Mobile menu */}
      {mobileOpen && (
        <div className="md:hidden border-t border-border bg-background px-4 pb-4 pt-2">
          <nav className="flex flex-col gap-3" aria-label="Mobile navigation">
            <button
              onClick={() => { setMobileOpen(false); navigate(recruiterHome) }}
              className={`flex items-center gap-2 text-left text-sm font-medium ${navClass(path === recruiterHome)}`}
              aria-current={path === recruiterHome ? "page" : undefined}
            >
              <Home className="h-4 w-4" />
              Home
            </button>
            {!isAuthenticated ? (
              <>
                <button
                  onClick={() => scrollTo("how-it-works")}
                  className="text-left text-sm font-medium text-muted-foreground transition-colors hover:text-foreground py-2 cursor-pointer"
                >
                  How it works
                </button>
                <Button size="sm" className="w-full mt-1" onClick={() => { setMobileOpen(false); navigate("/login") }}>
                  Login
                </Button>
                <Button size="sm" variant="outline" className="w-full" onClick={() => { setMobileOpen(false); navigate("/register") }}>
                  Register
                </Button>
              </>
            ) : (
              <>
                {user?.role === 'RECRUITER' && (
                  <>
                    <button onClick={() => { setMobileOpen(false); navigate("/recruiter/dashboard"); }} className={`text-left text-sm font-medium ${navClass(path === "/recruiter/dashboard" || path === "/applications")}`}>
                      Dashboard
                    </button>
                    <button onClick={() => { setMobileOpen(false); navigate("/recruiter/jobs"); }} className={`text-left text-sm font-medium ${navClass(isRecruiterJobsActive)}`}>
                      Jobs
                    </button>
                    <button onClick={() => { setMobileOpen(false); navigate("/recruiter/applications"); }} className={`text-left text-sm font-medium ${navClass(isRecruiterApplicationsActive)}`}>
                      Applications
                    </button>
                    <button onClick={() => { setMobileOpen(false); navigate("/recruiter/jobs/new"); }} className={`text-left text-sm font-medium ${navClass(isRecruiterCreateJobActive)}`}>
                      Create Job
                    </button>
                  </>
                )}
                {user?.role === 'CANDIDATE' && <><button onClick={() => { setMobileOpen(false); navigate("/candidate"); }} className={`text-left text-sm font-medium ${navClass(candidateHomeActive)}`}>Home</button><button onClick={() => { setMobileOpen(false); navigate("/candidate/jobs"); }} className={`text-left text-sm font-medium ${navClass(candidateJobsActive)}`}>Jobs</button><button onClick={() => { setMobileOpen(false); navigate("/candidate/applications"); }} className={`text-left text-sm font-medium ${navClass(candidateApplicationsActive)}`}>My Applications</button></>}
                <Button size="sm" variant="destructive" className="w-full mt-2" onClick={() => { setMobileOpen(false); handleLogout(); }}>
                  Logout
                </Button>
              </>
            )}
          </nav>
        </div>
      )}
    </header>
  )
}
