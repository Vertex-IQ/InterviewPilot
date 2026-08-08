export interface InterviewFeedback {
  summary: string
  strengths: string[]
  gaps: string[]
  next: string[]
}

export interface InterviewResponse {
  reply: string
  done: boolean
  feedback?: InterviewFeedback
}

export interface InterviewStartRequest {
  sessionId: string
  candidate: { id: string }
}

export interface InterviewContinueRequest {
  sessionId: string
  message: string
}
