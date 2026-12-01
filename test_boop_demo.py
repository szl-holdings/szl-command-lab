import json
import unittest
from pathlib import Path

from boop_demo import all_reviews, page_data, review


class BoopDemoContracts(unittest.TestCase):
    def test_three_synthetic_cases_and_model_binding(self):
        rows = all_reviews()
        self.assertEqual([row["name"] for row in rows], ["intact", "gap", "late"])
        self.assertEqual(rows[0]["summary"]["first_remote_issue"]["state"], "supported")
        self.assertEqual(rows[1]["summary"]["first_remote_issue"]["state"], "indeterminate")
        self.assertFalse(rows[2]["model"]["agrees_with_replay"])
        self.assertTrue(all(row["record"]["synthetic"] for row in rows))
        self.assertTrue(all(len(row["model"]["model_sha256"]) == 64 for row in rows))

    def test_page_payload_is_finite_json(self):
        self.assertEqual(len(json.loads(page_data())), 3)
        self.assertIn("Holographic timeline", (Path(__file__).parent / "space" / "boop.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
