from __future__ import annotations
import importlib.util, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
def load(name, rel):
    s = importlib.util.spec_from_file_location(name, ROOT / rel); assert s and s.loader
    m = importlib.util.module_from_spec(s); sys.modules[name] = m; s.loader.exec_module(m); return m
r648 = load("r648", "analysis/r648_ch_role_identifiability_audit.py")
r649 = load("r649", "analysis/r649_ch_atomic_position_profiles.py")
r650 = load("r650", "analysis/r650_ch_sign031_materiality_audit.py")
r651 = load("r651", "analysis/r651_davis_syllabotactic_inference_audit.py")
class CHRounds648651Tests(unittest.TestCase):
    def test_r648_identifiability(self):
        d=r648.evaluate(); self.assertEqual((d["valid_context_cells"],d["cells_with_tied_top_score"]),(12,5)); self.assertEqual(d["unique_winner_counts"]["QUANTIFIED_ENTRY_HEAD"],0)
    def test_r648_heldout_tie_and_null_invariance(self):
        d=r648.evaluate(); self.assertEqual(d["r643_heldout_context"]["winners"],list(r648.ROLES)); self.assertFalse(d["r643_verdict_invariance"]["changed_by_this_audit"])
    def test_r649_is_observable_only(self):
        d=r649.pending(ROOT/"data/external/cretan_hieroglyphic/derived",10000,3,2); self.assertFalse(d["semantic_role_names_tested"]); self.assertEqual(len(d["profiles"]),7)
    def test_r650_materiality(self):
        d=r650.evaluate(); self.assertEqual((d["attestation_rows"],d["apparent_stem_families"]),(66,5)); self.assertEqual(d["secure_within_material_pairs"],0); self.assertFalse(d["promotion"])
    def test_r650_counterexamples(self):
        self.assertEqual({x["document_id"] for x in r650.evaluate()["orientation_counterexamples"]},{"254","272"})
    def test_r651_numbers_and_typo(self):
        d=r651.evaluate(r651.read_rows()); p=d["primary_result"]; self.assertEqual((p["observed"],p["target_pairs"]),(32,60)); self.assertAlmostEqual(p["recalculated_z"],2.9084428603); self.assertEqual(d["typographical_audit"]["correct_value"],"32/60")
    def test_r651_density_calibration(self):
        for r in r651.evaluate(r651.read_rows())["published_results"]:
            if r["comparison"].startswith("Cretan_Hieroglyphic"): self.assertLess(abs(r["density_minus_null_mean"]),0.3)
if __name__ == "__main__": unittest.main()
