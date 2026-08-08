# AI Usage Log — InterviewPilot

This document records the AI-assisted development prompts used during the
Vibe Code Hackathon to build InterviewPilot.

---

## Step 1 — Backend Foundation

### Goal
Create the initial FastAPI backend foundation.

### Prompt
Created a modular FastAPI backend with:
- FastAPI application
- Environment configuration
- CORS
- Health endpoint
- Requirements file
- Docker configuration
- Basic project structure

### Result
The backend was successfully initialized and the health endpoint was tested.

---

## Step 2 — Curriculum and Candidate Data

### Goal
Integrate the organizer-provided curriculum and candidate datasets.

### Prompt
Instructed the coding agent to inspect the actual hackathon-provided:

- `data/curriculum.json`
- `data/candidates.json`
- `docs/technical-specification.md`

and create services for accessing curriculum and candidate information without modifying the source files.

### Result
Implemented:

- `CurriculumService`
- `CandidateService`

Added tests for loading and retrieving curriculum and candidate information.

---

## Step 3 — Interview API Contract

### Goal
Implement the API contract required by the hackathon.

### Prompt
Instructed the coding agent to implement:

`POST /api/interview`

with request/response validation based on the organizer-provided technical specification.

The API supports:
- Starting an interview
- Continuing an interview
- Returning completion status
- Returning structured feedback

### Result
Implemented the interview API models, router, validation, and tests.

---

## Step 4 — Interview Session State

### Goal
Maintain interview state across multiple requests using `sessionId`.

### Prompt
Instructed the coding agent to create an in-memory session store that maintains:

- Candidate
- Conversation history
- Questions
- Answers
- Evaluations
- Covered curriculum days
- Current question
- Question count
- Completion status

### Result
Implemented `SessionStore` and `InterviewState`.

Added tests for:
- Creating sessions
- Retrieving sessions
- Updating sessions
- Deleting sessions
- Invalid sessions
- API session behavior

---

## Step 5 — LLM Service

### Goal
Create a reusable and provider-isolated LLM communication layer.

### Prompt
Instructed the coding agent to create a generic asynchronous LLM service that:

- Reads configuration from environment variables
- Keeps API keys out of source code
- Handles provider errors
- Supports mocked testing
- Can be replaced with another provider later

### Result
Implemented the LLM service and configuration.

Added tests using mocked LLM responses instead of real API calls.

---

## Step 6 — Personalized Interview Planner

### Goal
Create an interview plan based on the candidate's actual learning journey.

### Prompt
Instructed the coding agent to inspect the supplied candidate and curriculum JSON files and create a deterministic interview planner.

The planner was required to:

- Use completed missions
- Consider attempts and learning signals
- Avoid skipped topics
- Use official curriculum titles
- Plan at least 8 questions when sufficient data exists
- Cover at least 4 curriculum days
- Assign initial difficulty levels
- Never invent candidate or curriculum data

### Result
Implemented:

- `InterviewPlan`
- `InterviewPlanner`

The planner was tested with a real candidate from the supplied dataset.

For `CAND-001`, the generated plan contained:

- 8 planned questions
- 8 unique curriculum days
- No skipped Day 29
- Official curriculum titles
- Difficulty levels based on candidate learning signals

---

## Development Principles

Throughout development:

- Organizer-provided files are treated as the source of truth.
- API keys and secrets are kept outside the repository.
- Features are implemented incrementally.
- Each major feature is tested before moving to the next stage.
- The LLM is not responsible for deterministic constraints such as the
  minimum number of questions or curriculum-day coverage.
- The system is designed to separate short-term interview state from
  meaningful AI memory.
