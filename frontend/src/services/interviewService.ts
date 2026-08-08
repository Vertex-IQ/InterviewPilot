import { fetchApi } from "./api"
import type { InterviewResponse, InterviewStartRequest, InterviewContinueRequest } from "../types/interview"

export const interviewService = {
  startInterview: (sessionId: string, candidateId: string): Promise<InterviewResponse> => {
    const payload: InterviewStartRequest = {
      sessionId,
      candidate: { id: candidateId },
    }
    return fetchApi<InterviewResponse>("/api/interview", {
      method: "POST",
      body: JSON.stringify(payload),
    })
  },

  submitAnswer: (sessionId: string, message: string): Promise<InterviewResponse> => {
    const payload: InterviewContinueRequest = {
      sessionId,
      message,
    }
    return fetchApi<InterviewResponse>("/api/interview", {
      method: "POST",
      body: JSON.stringify(payload),
    })
  }
}
