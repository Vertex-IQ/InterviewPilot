import { Search } from "lucide-react"
import type { Candidate } from "../../lib/data"
import { CandidateCard } from "./CandidateCard"
import { Input } from "../ui/Input"
import { useState } from "react"

interface CandidateListProps {
  candidates: Candidate[]
  selectedId: string | null
  onSelect: (id: string) => void
}

export function CandidateList({ candidates, selectedId, onSelect }: CandidateListProps) {
  const [query, setQuery] = useState("")
  
  const filtered = candidates.filter(c => {
    const q = query.toLowerCase()
    return c.member.name.toLowerCase().includes(q) || 
           c.member.id.toLowerCase().includes(q)
  })

  return (
    <div className="flex flex-col gap-6">
      <div className="relative">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
        <Input 
          className="pl-9 bg-card"
          placeholder="Search by name or ID..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-1 xl:grid-cols-2">
        {filtered.map(c => (
          <CandidateCard 
            key={c.member.id}
            candidate={c}
            selected={c.member.id === selectedId}
            onClick={() => onSelect(c.member.id)}
          />
        ))}
        
        {filtered.length === 0 && (
          <div className="col-span-full py-12 text-center text-sm text-muted-foreground border border-dashed border-border rounded-xl">
            No candidates found matching "{query}"
          </div>
        )}
      </div>
    </div>
  )
}
