import { Navbar } from "./Navbar"

export function Layout({ children }: { children: React.ReactNode }) {
  return (
    <div className="relative flex min-h-screen flex-col bg-background font-sans antialiased">
      <Navbar />
      <main className="flex-1">{children}</main>
    </div>
  )
}
