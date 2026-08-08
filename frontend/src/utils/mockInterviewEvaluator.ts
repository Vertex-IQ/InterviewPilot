export type QuestionType = "planned" | "follow_up"

export interface EvaluationResult {
  needs_follow_up: boolean
  reason: string
  next_question_type: QuestionType
  next_question_text?: string
}

export function mockInterviewEvaluator(
  plannedIndex: number,
  followUpCount: number
): EvaluationResult {
  // Max 2 follow-ups per planned question
  if (followUpCount >= 2) {
    return {
      needs_follow_up: false,
      reason: "Sufficient depth reached. Moving to next topic.",
      next_question_type: "planned"
    }
  }

  // Deterministic mock logic for demonstration
  // Q1 -> 1 follow-up
  // Q2 -> 0 follow-ups
  // Q3 -> 1 follow-up
  // Q4 -> 0 follow-ups
  // Q5 -> 2 follow-ups
  // others -> 0 follow-ups

  const generateFollowUp = (q: string): EvaluationResult => ({
    needs_follow_up: true,
    reason: "The response needs deeper technical explanation.",
    next_question_type: "follow_up",
    next_question_text: q
  })

  if (plannedIndex === 0 && followUpCount === 0) {
    return generateFollowUp("You mentioned that embeddings capture semantic meaning. How would you use that property when designing retrieval for a RAG system?")
  }

  if (plannedIndex === 2 && followUpCount === 0) {
    return generateFollowUp("If domain-specific jargon is heavily used, would you rely solely on dense retrieval, or combine it with keyword matching? Explain why.")
  }

  if (plannedIndex === 4 && followUpCount === 0) {
    return generateFollowUp("How does MCP specifically handle context isolation between different underlying models?")
  }
  
  if (plannedIndex === 4 && followUpCount === 1) {
    return generateFollowUp("Can you provide an example of a security risk that arises if MCP is bypassed?")
  }

  return {
    needs_follow_up: false,
    reason: "The response demonstrates sufficient understanding.",
    next_question_type: "planned"
  }
}
