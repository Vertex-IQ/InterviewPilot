import { Layout } from "./components/layout/Layout"
import { LandingPage } from "./pages/LandingPage"
import { InterviewPage } from "./pages/InterviewPage"
import { usePath } from "./lib/router"

function App() {
  const path = usePath()

  const renderPage = () => {
    switch (path) {
      case "/interview":
        return <InterviewPage />
      default:
        return <LandingPage />
    }
  }

  return <Layout>{renderPage()}</Layout>
}

export default App
