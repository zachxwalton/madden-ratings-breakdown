import csv
import os
import re
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestMVSPipeline(unittest.TestCase):
    def test_ratings_integrity(self):
        path = os.path.join(BASE, "scraper/output/madden27_ratings.csv")
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 1989, f"Expected 1989 rows, got {len(rows)}")
        ids = [r["player_id"] for r in rows]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate player_id found")
        for r in rows:
            ovr = int(float(r["overall"]))
            self.assertTrue(40 <= ovr <= 99, f"OVR out of bounds: {ovr}")

    def test_no_pipe_concatenated_flags(self):
        path = os.path.join(BASE, "analysis/output/parm_attribute_flags.csv")
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            self.assertNotIn("|", r["flag_reason"], f"Un-deduplicated pipe flag: {r['flag_reason']}")

    def test_abc_validation_exists_and_finite(self):
        path = os.path.join(BASE, "analysis/output/abc_validation_summary.csv")
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        models = {r["model"] for r in rows}
        self.assertEqual(models, {"Model_A_CORE", "Model_B_CORE_SEC", "Model_C_WEIGHTED_PARM"})
        for r in rows:
            for col in ("cv_r2_mean", "cv_mae_mean", "cv_rmse_mean"):
                val = float(r[col])
                self.assertEqual(val, val, f"NaN in {col}")

    def test_aapv_rankings_sorted(self):
        path = os.path.join(BASE, "analysis/output/mvs_aapv_rankings.csv")
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertGreater(len(rows), 1900)
        vals = [float(r["aapv"]) for r in rows]
        self.assertEqual(vals, sorted(vals, reverse=True), "AAPV rankings must be sorted descending")



def test_fantasy_draft_board_integrity(self):
    path = os.path.join(BASE, "analysis/output/fantasy_draft_board.csv")
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    self.assertEqual(len(rows), 1989)
    scores = [float(r["draft_value_score"]) for r in rows]
    self.assertEqual(scores, sorted(scores, reverse=True), "Draft value score must be sorted descending")



def test_master_valuations_integrity(self):
    path = os.path.join(BASE, "analysis/output/mvs_master_valuations.csv")
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    self.assertEqual(len(rows), 1989)
    for r in rows:
        aapv = float(r["aapv_5yr"])
        self.assertTrue(40.0 <= aapv <= 99.0, f"5yr AAPV out of bounds: {aapv}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
