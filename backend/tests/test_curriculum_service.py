import unittest
from app.services.curriculum_service import CurriculumService, CurriculumNotFoundError

class TestCurriculumService(unittest.TestCase):
    def setUp(self):
        self.service = CurriculumService()

    def test_curriculum_loads_successfully(self):
        curriculum = self.service.get_full_curriculum()
        self.assertIsNotNone(curriculum)
        self.assertIn("days", curriculum)
        self.assertIn("modules", curriculum)

    def test_get_known_day(self):
        day = self.service.get_day(1)
        self.assertEqual(day["day"], 1)
        self.assertIn("title", day)

    def test_invalid_day_raises_error(self):
        with self.assertRaises(CurriculumNotFoundError):
            self.service.get_day(999)

if __name__ == "__main__":
    unittest.main()
