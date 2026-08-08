import json
from pathlib import Path
from typing import Any, Dict, List, Optional

class CandidateNotFoundError(Exception):
    """Exception raised when a candidate is not found."""
    pass

class CandidateService:
    def __init__(self, file_path: Optional[str] = None):
        if file_path:
            self.file_path = Path(file_path)
        else:
            # Resolve path relative to this file's location to work from anywhere
            # backend/app/services/candidate_service.py -> root/data/candidates.json
            base_dir = Path(__file__).resolve().parent.parent.parent.parent
            self.file_path = base_dir / "data" / "candidates.json"
            
        self._data = None

    def _load_data(self) -> List[Dict[str, Any]]:
        if self._data is not None:
            return self._data

        if not self.file_path.exists():
            raise FileNotFoundError(f"Candidate data file not found at {self.file_path}")

        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                self._data = data.get("candidates", [])
        except json.JSONDecodeError as e:
            raise ValueError(f"Malformed JSON in candidate file: {e}")

        return self._data

    def get_all_candidates(self) -> List[Dict[str, Any]]:
        return self._load_data()

    def get_candidate(self, candidate_id: str) -> Dict[str, Any]:
        candidates = self.get_all_candidates()
        for cand in candidates:
            if cand.get("member", {}).get("id") == candidate_id:
                return cand
        raise CandidateNotFoundError(f"Candidate {candidate_id} not found.")

    def get_completed_missions(self, candidate_id: str) -> List[Dict[str, Any]]:
        candidate = self.get_candidate(candidate_id)
        missions = candidate.get("missions", [])
        return [m for m in missions if m.get("passed") is True]

    def get_skipped_missions(self, candidate_id: str) -> List[Dict[str, Any]]:
        candidate = self.get_candidate(candidate_id)
        missions = candidate.get("missions", [])
        return [m for m in missions if m.get("skipped") is True]

    def get_failed_missions(self, candidate_id: str) -> List[Dict[str, Any]]:
        candidate = self.get_candidate(candidate_id)
        missions = candidate.get("missions", [])
        # A mission is considered failed if it's neither explicitly passed nor explicitly skipped
        return [m for m in missions if not m.get("passed", False) and not m.get("skipped", False)]

    def get_learning_signals(self, candidate_id: str) -> Dict[str, Any]:
        candidate = self.get_candidate(candidate_id)
        return candidate.get("signals", {})

    def get_mission_attempts(self, candidate_id: str, day_number: int) -> int:
        candidate = self.get_candidate(candidate_id)
        missions = candidate.get("missions", [])
        for m in missions:
            if m.get("day") == day_number:
                return m.get("attempts", 0)
        return 0
