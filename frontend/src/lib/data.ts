import candidatesData from "../../../data/candidates.json"
import curriculumData from "../../../data/curriculum.json"

export type Candidate = {
  member: {
    id: string
    name: string
    jobRole: string
    yearsExperience: number
    education: string
    status: string
  }
  missions: {
    day: number
    title: string
    passed?: boolean
    skipped?: boolean
    attempts?: number
  }[]
  signals: {
    commitDays: number
    missionsCompleted: number
    missionsFirstTry: number
  }
}

export type CurriculumModule = {
  n: number
  title: string
  days: number[]
}

export type CurriculumDay = {
  day: number
  title: string
  type: string
}

export const candidates: Candidate[] = candidatesData.candidates
export const curriculumModules: CurriculumModule[] = curriculumData.modules
export const curriculumDays: CurriculumDay[] = curriculumData.days
