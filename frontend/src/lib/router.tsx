import { createContext, useContext, useState, useEffect, useCallback } from "react"

type NavigateFunction = (path: string) => void

const NavigateContext = createContext<NavigateFunction>(() => {})

export function useNavigate() {
  return useContext(NavigateContext)
}

export function usePath() {
  const [path, setPath] = useState(window.location.pathname)

  useEffect(() => {
    const onPop = () => setPath(window.location.pathname)
    window.addEventListener("popstate", onPop)
    return () => window.removeEventListener("popstate", onPop)
  }, [])

  // Listen for custom pushstate events
  useEffect(() => {
    const onPush = () => setPath(window.location.pathname)
    window.addEventListener("pushstate", onPush)
    return () => window.removeEventListener("pushstate", onPush)
  }, [])

  return path
}

export function RouterProvider({ children }: { children: React.ReactNode }) {
  const navigate: NavigateFunction = useCallback((path: string) => {
    window.history.pushState({}, "", path)
    window.dispatchEvent(new Event("pushstate"))
    // Scroll to top on navigate
    window.scrollTo({ top: 0, behavior: "instant" })
  }, [])

  return (
    <NavigateContext.Provider value={navigate}>
      {children}
    </NavigateContext.Provider>
  )
}
