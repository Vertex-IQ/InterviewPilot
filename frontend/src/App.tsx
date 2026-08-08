import { Layout } from "./components/layout/Layout"
import { LandingPage } from "./pages/LandingPage"
import { InterviewPage } from "./pages/InterviewPage"
import { CandidatesPage } from "./pages/CandidatesPage"
import { FeedbackPage } from "./pages/FeedbackPage"
import { usePath } from "./lib/router"

function App() {
  const path = usePath()

  const renderPage = () => {
    switch (path) {
      case "/candidates":
        return <CandidatesPage />
      case "/interview":
        return <InterviewPage />
      case "/feedback":
        return <FeedbackPage />
      default:
        return <LandingPage />
    }
  }

  return <Layout>{renderPage()}</Layout>
}

export default App
