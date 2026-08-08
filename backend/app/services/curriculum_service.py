import json
from pathlib import Path
from typing import Any, Dict, List, Optional

class CurriculumNotFoundError(Exception):
    """Exception raised when a curriculum item is not found."""
    pass

class CurriculumService:
    def __init__(self, file_path: Optional[str] = None):
        if file_path:
            self.file_path = Path(file_path)
        else:
            # Resolve path relative to this file's location to work from anywhere
            # backend/app/services/curriculum_service.py -> root/data/curriculum.json
            base_dir = Path(__file__).resolve().parent.parent.parent.parent
            self.file_path = base_dir / "data" / "curriculum.json"
            
        self._data = None

    def _load_data(self) -> Dict[str, Any]:
        if self._data is not None:
            return self._data

        if not self.file_path.exists():
            raise FileNotFoundError(f"Curriculum data file not found at {self.file_path}")

        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                self._data = json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"Malformed JSON in curriculum file: {e}")

        return self._data

    def get_full_curriculum(self) -> Dict[str, Any]:
        return self._load_data()

    def get_all_days(self) -> List[Dict[str, Any]]:
        data = self._load_data()
        return data.get("days", [])

    def get_day(self, day_number: int) -> Dict[str, Any]:
        days = self.get_all_days()
        for day in days:
            if day.get("day") == day_number:
                return day
        raise CurriculumNotFoundError(f"Curriculum day {day_number} not found.")

    def get_all_modules(self) -> List[Dict[str, Any]]:
        data = self._load_data()
        return data.get("modules", [])

    def get_module(self, module_n: int) -> Dict[str, Any]:
        modules = self.get_all_modules()
        for module in modules:
            if module.get("n") == module_n:
                return module
        raise CurriculumNotFoundError(f"Curriculum module {module_n} not found.")
