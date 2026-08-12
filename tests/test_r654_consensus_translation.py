from __future__ import annotations

import base64
import csv
import gzip
import hashlib
import importlib.util
import json
import lzma
import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "analysis/r654_consensus_translation_edition.py"
spec = importlib.util.spec_from_file_location("r654", SCRIPT)
assert spec and spec.loader
r654 = importlib.util.module_from_spec(spec)
sys.modules["r654"] = r654
spec.loader.exec_module(r654)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# Repository-surface guard (added at the master merge review): generate()
# rewrites top-level translation surfaces, including the canonical
# CORPUS_TRANSLATION.md maintained by r573+r653 (edition 4).  Running the
# test suite must never leave the flagship replaced by the R654 landing
# stub, so the touched committed surfaces are snapshotted before
# generation and restored afterwards.  The R654 rebuild products under
# artifacts/ and data/consensus/ are rebuild-only by the round's own
# commit policy and are left as generated (gitignored).
GUARDED_SURFACES = (
    REPO / "CORPUS_TRANSLATION.md",
    REPO / "CORPUS_TRANSLATION_CONSENSUS.md",
    REPO / "CORPUS_TRANSLATION_INTERPRETIVE.md",
    REPO / "CORPUS_TRANSLATION_COMPARISON.md",
    REPO / "CORPUS_TRANSLATION_COMPARISON.html",
    REPO / "analysis/r654_consensus_translation_edition_results.txt",
)


class ConsensusEditionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._snapshots = {p: (p.read_bytes() if p.exists() else None)
                          for p in GUARDED_SURFACES}
        cls.stats = r654.generate()
        cls.structured = json.loads(lzma.decompress(r654.read_base64_parts(r654.OUT_CONSENSUS_JSON_PARTS)).decode("utf-8"))
        cls.by_id = {x["inscription_id"]: x for x in cls.structured["records"]}

    @classmethod
    def tearDownClass(cls) -> None:
        for p, data in cls._snapshots.items():
            if data is not None:
                p.write_bytes(data)
            elif p.exists():
                p.unlink()

    def test_frozen_inputs_are_hash_locked(self) -> None:
        r573 = r654.R573_CONTROL.read_bytes()
        self.assertEqual(r654.sha256_bytes(r573), r654.R573_SHA256)
        self.assertEqual(r654.git_blob_sha1(r573), r654.R573_GIT_BLOB)
        interpretive = lzma.decompress(r654.read_base64_parts(r654.INTERPRETIVE_PARTS))
        self.assertEqual(r654.sha256_bytes(interpretive), r654.INTERPRETIVE_SOURCE_SHA256)

    def test_complete_corpus(self) -> None:
        self.assertEqual(self.stats["records"], 1721)
        self.assertEqual(len(self.structured["records"]), 1721)
        consensus = lzma.decompress(r654.read_base64_parts(r654.OUT_CONSENSUS_MD_PARTS)).decode("utf-8")
        interpretive = lzma.decompress(r654.read_base64_parts(r654.OUT_INTERPRETIVE_MD_PARTS)).decode("utf-8")
        self.assertEqual(consensus.count("\n### "), 1721)
        self.assertEqual(interpretive.count("\n### "), 1721)
        self.assertIn("losslessly", r654.OUT_CANONICAL.read_text(encoding="utf-8"))

    def test_only_selected_text_change_is_ht119(self) -> None:
        selected = [d for d in r654.DECISIONS if d.decision_class == "ADOPTED"]
        self.assertEqual([d.decision_id for d in selected], ["R617-HT119"])
        changed_without_variant = []
        variant_keys = {(v.record_id, v.line_no) for v in r654.LINE_VARIANTS}
        for rec in self.structured["records"]:
            rid = rec["inscription_id"]
            for line in rec["lines"]:
                if line["baseline"] != line["consensus"] and (rid, line["line_no"]) not in variant_keys:
                    changed_without_variant.append((rid, line["line_no"], line["baseline"], line["consensus"]))
        self.assertEqual(changed_without_variant, [("HT119", 2, "PERSONNEL(+unread-adjunct) 67", "PERSONNEL(+unread-adjunct) 68")])
        self.assertIn("residual +1", self.by_id["HT119"]["closure"])

    def test_all_simple_open_variants_are_visible(self) -> None:
        for v in r654.LINE_VARIANTS:
            line = next(x for x in self.by_id[v.record_id]["lines"] if x["line_no"] == v.line_no)
            self.assertIn("⟦", line["consensus"], v.decision_id)
            self.assertIn("|", line["consensus"], v.decision_id)
            self.assertIn("open transcription variant", line["interpretive"], v.decision_id)

    def test_metadata_census_and_headers(self) -> None:
        metadata = [d for d in r654.DECISIONS if d.decision_class == "METADATA_ONLY"]
        self.assertEqual(len(metadata), 53)
        for rid, (_old, new, _kind) in r654.METADATA_CHANGES.items():
            self.assertIn(f" · {new} ·", self.by_id[rid]["header"], rid)
        self.assertIn(" · Nodule ·", self.by_id["HTWd1617"]["header"])
        self.assertIn(" · Tablet ·", self.by_id["ZA1a"]["header"])
        self.assertIn(" · Clay vessel ·", self.by_id["ZAZb39"]["header"])

    def test_decision_ledger_is_complete_and_classed(self) -> None:
        ledger = lzma.decompress(base64.b64decode(r654.OUT_DECISIONS.read_text(encoding="ascii").strip())).decode("utf-8")
        rows = list(csv.DictReader(ledger.splitlines(), delimiter="\t"))
        self.assertEqual(len(rows), len(r654.DECISIONS))
        self.assertEqual({x["decision_class"] for x in rows}, r654.VALID_CLASSES)
        self.assertEqual(sum(x["decision_class"] == "OPEN_VARIANT" for x in rows), 27)
        self.assertEqual(sum(x["decision_class"] == "PARTIAL_CONSENSUS" for x in rows), 4)

    def test_html_contains_valid_1721_record_payload(self) -> None:
        text = r654.OUT_COMPARISON_HTML.read_text(encoding="utf-8")
        self.assertIn("corpus_translation_comparison_payload.part00.js", text)
        encoded_parts = []
        for path in r654.OUT_BROWSER_PAYLOAD_PARTS:
            payload_text = path.read_text(encoding="utf-8")
            match = re.search(r'R654_PAYLOAD_PARTS\.push\("([A-Za-z0-9+/=]+)"\)', payload_text)
            self.assertIsNotNone(match)
            encoded_parts.append(match.group(1))
        payload = json.loads(gzip.decompress(base64.b64decode("".join(encoded_parts))).decode("utf-8"))
        self.assertEqual(len(payload), 1721)
        self.assertEqual(payload[0]["id"], self.structured["records"][0]["inscription_id"])

    def test_deterministic_rerun(self) -> None:
        paths = [
            r654.OUT_CANONICAL, r654.OUT_CONSENSUS, r654.OUT_INTERPRETIVE,
            *r654.OUT_CONSENSUS_MD_PARTS, *r654.OUT_INTERPRETIVE_MD_PARTS,
            r654.OUT_COMPARISON_MD, r654.OUT_COMPARISON_HTML, *r654.OUT_BROWSER_PAYLOAD_PARTS,
            r654.OUT_DECISIONS, *r654.OUT_CONSENSUS_TSV_PARTS,
            *r654.OUT_CONSENSUS_JSON_PARTS, r654.OUT_OPEN,
            r654.OUT_IMPACT_TSV, r654.OUT_IMPACT_MD, r654.OUT_README,
            r654.OUT_MANIFEST, r654.OUT_INTERPRETIVE_MANIFEST, r654.OUT_INTERPRETIVE_README,
        ]
        before = {p: sha(p) for p in paths}
        r654.generate()
        after = {p: sha(p) for p in paths}
        self.assertEqual(before, after)

    def test_manifests_pin_source_surfaces(self) -> None:
        manifest = json.loads(r654.OUT_MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["r573_control"]["git_blob"], r654.R573_GIT_BLOB)
        self.assertEqual(manifest["r653_source_trust_snapshot"]["git_blob"], r654.R653_SOURCE_TRUST_GIT_BLOB)
        self.assertEqual(manifest["r653_interpretive_source"]["uncompressed_sha256"], r654.INTERPRETIVE_SOURCE_SHA256)
        self.assertEqual(manifest["policy"]["selected_text_changes"], 1)
        self.assertEqual(manifest["policy"]["selected_metadata_changes"], 53)

    def test_canonical_and_named_consensus_are_identical(self) -> None:
        self.assertEqual(r654.OUT_CANONICAL.read_bytes(), r654.OUT_CONSENSUS.read_bytes())

    def test_consensus_footer_is_current(self) -> None:
        text = lzma.decompress(r654.read_base64_parts(r654.OUT_CONSENSUS_MD_PARTS)).decode("utf-8")
        self.assertIn("*End of corpus rendering. EDITION 4 / CONSENSUS EDITION", text)
        self.assertNotIn("*End of corpus rendering. EDITION 2 — generated by", text)


if __name__ == "__main__":
    unittest.main()
