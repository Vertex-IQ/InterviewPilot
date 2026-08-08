export interface StrengthItem {
  icon: string
  title: string
  description: string
}

export interface ImprovementItem {
  title: string
  description: string
  priority: "High" | "Medium" | "Low"
}

export interface CurriculumPerformanceItem {
  day: number
  topic: string
  score: number
  label: "Strong" | "Moderate" | "Needs Review"
}

export interface InsightItem {
  text: string
}

export interface RecommendationItem {
  priority: number
  topic: string
  reason: string
  action: string
}

export interface AssessmentDimension {
  label: string
  score: number
}

export interface InterviewStatistics {
  questionsAsked: number
  adaptiveFollowUps: number
  curriculumAreas: number
  completion: number
}

export interface MockFeedback {
  candidateId: string
  overallScore: number
  overallLabel: string
  summary: string
  strengths: StrengthItem[]
  improvements: ImprovementItem[]
  curriculumPerformance: CurriculumPerformanceItem[]
  insights: InsightItem[]
  recommendations: RecommendationItem[]
  statistics: InterviewStatistics
  assessment: AssessmentDimension[]
  learningJourneySummary: string
  completedAreas: string[]
  reviewAreas: string[]
}

export const mockFeedback: MockFeedback = {
  candidateId: "CAND-001",

  overallScore: 82,
  overallLabel: "Strong Performance",
  summary:
    "Your responses demonstrated solid technical understanding with strong reasoning across several AI engineering topics. You clearly have a good grasp of embeddings, retrieval, and prompt engineering. Some answers would benefit from deeper production-level detail, particularly around deployment and MCP architecture.",

  strengths: [
    {
      icon: "brain",
      title: "Strong RAG Fundamentals",
      description: "Demonstrated clear understanding of the retrieval and generation flow, including chunking and embedding strategies.",
    },
    {
      icon: "sparkles",
      title: "Clear Technical Reasoning",
      description: "Explained concepts using logical step-by-step reasoning, making complex topics accessible.",
    },
    {
      icon: "message-square",
      title: "Good Prompt Engineering Awareness",
      description: "Showed awareness of prompt structure, few-shot techniques, and how prompts affect LLM reliability.",
    },
    {
      icon: "check-circle",
      title: "Responsive to Follow-ups",
      description: "Handled adaptive follow-up questions well, expanding on initial answers without becoming confused.",
    },
  ],

  improvements: [
    {
      title: "Production Deployment",
      description: "Strengthen understanding of container orchestration trade-offs between Docker Compose and full Kubernetes deployments.",
      priority: "High",
    },
    {
      title: "MCP Architecture",
      description: "Review the relationship between MCP servers, tools, resources, and the transport protocol layer.",
      priority: "High",
    },
    {
      title: "Retrieval Evaluation",
      description: "Practice articulating how retrieval quality can be measured — precision@k, recall, and NDCG.",
      priority: "Medium",
    },
    {
      title: "Multi-Agent Failure Handling",
      description: "Explore how multi-agent systems handle task delegation failures and recovery strategies.",
      priority: "Medium",
    },
  ],

  curriculumPerformance: [
    { day: 7,  topic: "Embeddings Explained",           score: 88, label: "Strong" },
    { day: 8,  topic: "Vector Databases Overview",      score: 80, label: "Strong" },
    { day: 10, topic: "Retrieval & Matching Engine",    score: 85, label: "Strong" },
    { day: 12, topic: "Prompt Engineering Fundamentals",score: 78, label: "Moderate" },
    { day: 16, topic: "Chatbot Backend & API Integration", score: 82, label: "Strong" },
    { day: 22, topic: "Multi-Agent Orchestration",      score: 72, label: "Moderate" },
    { day: 23, topic: "Model Context Protocol",         score: 55, label: "Needs Review" },
    { day: 28, topic: "Docker & Kubernetes Deployment", score: 63, label: "Needs Review" },
  ],

  insights: [
    { text: "Your strongest answers were on retrieval fundamentals and embeddings." },
    { text: "You consistently explained concepts clearly but sometimes skipped implementation-level detail." },
    { text: "You responded well to adaptive follow-up questions, demonstrating conversational depth." },
    { text: "Production architecture questions — especially deployment and orchestration — required more specificity." },
  ],

  recommendations: [
    {
      priority: 1,
      topic: "Deepen MCP Architecture",
      reason: "MCP was the weakest area of your interview.",
      action: "Review MCP clients, servers, tools, resources, and the transport flow. Practice explaining how a tool is exposed and consumed.",
    },
    {
      priority: 2,
      topic: "Practice Production RAG Systems",
      reason: "RAG fundamentals were strong, but production-level detail was missing.",
      action: "Design a RAG system with retrieval evaluation, caching, observability, and failure handling.",
    },
    {
      priority: 3,
      topic: "Strengthen Deployment Knowledge",
      reason: "Deployment trade-offs need more clarity.",
      action: "Practice explaining Docker vs. Kubernetes decisions, resource limits, readiness probes, and rolling deployments.",
    },
  ],

  statistics: {
    questionsAsked: 8,
    adaptiveFollowUps: 3,
    curriculumAreas: 8,
    completion: 100,
  },

  assessment: [
    { label: "Technical Understanding", score: 82 },
    { label: "Reasoning Depth",         score: 86 },
    { label: "Communication Clarity",   score: 78 },
    { label: "Adaptability",            score: 84 },
  ],

  learningJourneySummary:
    "InterviewPilot evaluated concepts from your completed AI Cohort missions and adapted follow-up questions based on your answers. Your interview covered 8 curriculum areas across the 31-day program.",

  completedAreas: [
    "Embeddings Explained",
    "Vector Databases Overview",
    "Retrieval & Matching Engine",
    "Prompt Engineering Fundamentals",
    "Chatbot Backend & API Integration",
    "Multi-Agent Orchestration",
  ],

  reviewAreas: [
    "Model Context Protocol",
    "Docker & Kubernetes Deployment",
  ],
}
