import unittest
from app.services.candidate_service import CandidateService, CandidateNotFoundError

class TestCandidateService(unittest.TestCase):
    def setUp(self):
        self.service = CandidateService()

    def test_candidates_load_successfully(self):
        candidates = self.service.get_all_candidates()
        self.assertIsInstance(candidates, list)
        self.assertGreater(len(candidates), 0)

    def test_get_known_candidate(self):
        candidate = self.service.get_candidate("CAND-001")
        self.assertEqual(candidate["member"]["id"], "CAND-001")
        self.assertEqual(candidate["member"]["name"], "Sarah Johnson")

    def test_invalid_candidate_raises_error(self):
        with self.assertRaises(CandidateNotFoundError):
            self.service.get_candidate("INVALID-ID")

    def test_candidate_missions(self):
        completed = self.service.get_completed_missions("CAND-001")
        self.assertGreater(len(completed), 0)
        self.assertTrue(completed[0].get("passed"))

        skipped = self.service.get_skipped_missions("CAND-001")
        self.assertGreater(len(skipped), 0)
        self.assertTrue(skipped[0].get("skipped"))

        failed = self.service.get_failed_missions("CAND-001")
        self.assertIsInstance(failed, list)

if __name__ == "__main__":
    unittest.main()
