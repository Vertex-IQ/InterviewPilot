from app.services.candidate_service import CandidateService, CandidateNotFoundError
from app.services.curriculum_service import CurriculumService, CurriculumNotFoundError
from app.models.interview_plan import InterviewPlan, PlannedQuestion

class InsufficientTopicsError(Exception):
    """Exception raised when a candidate does not have enough eligible curriculum topics."""
    pass

class InterviewPlanner:
    def __init__(self, candidate_service: CandidateService, curriculum_service: CurriculumService):
        self.candidate_service = candidate_service
        self.curriculum_service = curriculum_service

    def generate_plan(self, candidate_id: str) -> InterviewPlan:
        """
        Deterministically generates an interview plan for a given candidate.
        Requires at least 8 questions covering at least 4 unique curriculum days.
        """
        # 1. Fetch candidate (Raises CandidateNotFoundError if unknown)
        self.candidate_service.get_candidate(candidate_id) 
        
        # 2. Identify completed missions, avoiding skipped or failed ones
        completed_missions = self.candidate_service.get_completed_missions(candidate_id)
        
        unique_completed_days = {m["day"] for m in completed_missions}
        
        # 3. Check hard constraints
        if len(unique_completed_days) < 4:
            raise InsufficientTopicsError(
                f"Candidate {candidate_id} has only {len(unique_completed_days)} eligible unique days, "
                "but at least 4 are required to generate a valid interview plan."
            )
        
        # 4. Sort missions deterministically
        # Prefer higher attempt counts for deeper assessment.
        # Fallback to day number to ensure deterministic ordering.
        sorted_missions = sorted(completed_missions, key=lambda m: (-m.get("attempts", 1), m.get("day", 0)))
        
        planned_questions = []
        question_number = 1
        target_question_count = 8
        
        # 5. Round-robin selection to maximize unique topics while reaching the required question count
        while len(planned_questions) < target_question_count:
            for mission in sorted_missions:
                if len(planned_questions) >= target_question_count:
                    break
                    
                day_num = mission["day"]
                attempts = mission.get("attempts", 1)
                
                # Verify curriculum day exists and fetch truth topic title
                try:
                    curr_day = self.curriculum_service.get_day(day_num)
                    topic = curr_day.get("title", mission.get("title", "Unknown Topic"))
                except CurriculumNotFoundError:
                    raise ValueError(f"Curriculum day {day_num} found in candidate {candidate_id}'s profile but missing from curriculum data.")
                
                # 6. Deterministic initial difficulty assignment
                # - 1 attempt -> medium
                # - 2-3 attempts -> medium/hard
                # - 4+ attempts -> hard
                if attempts == 1:
                    difficulty = "medium"
                elif attempts <= 3:
                    difficulty = "medium/hard"
                else:
                    difficulty = "hard"
                    
                planned_questions.append(
                    PlannedQuestion(
                        question_number=question_number,
                        curriculum_day=day_num,
                        topic=topic,
                        difficulty=difficulty
                    )
                )
                question_number += 1

        covered_days = sorted(list({q.curriculum_day for q in planned_questions}))

        return InterviewPlan(
            candidate_id=candidate_id,
            planned_questions=planned_questions,
            total_questions=len(planned_questions),
            covered_days=covered_days
        )
