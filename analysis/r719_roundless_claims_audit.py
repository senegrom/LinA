"""
R719 -- DID THE PURGE TAKE ANY SYNOPSIS CLAIM'S EVIDENCE WITH IT? (post hoc)
===========================================================================

Why. R714 kept a script when something cited its round, or when current code used it. R718 found two synopsis
sentences, cited by sentence rather than by round, whose evidence scripts the 2026-09-25 purge (364c7df) had
deleted. This round checks every other sentence in the synopsis surfaces the same way.

Surfaces (SURFACES): STATE.md, FINDINGS.md, README.md, ABSTRACT.md and START_HERE.md, as of HEAD.

Method (mechanical, then read by hand).
  1. Split each surface into units (a bullet or a paragraph; an indented bullet belongs to its parent) and those into
     sentences. A sentence is EMPIRICAL if it carries a number, a percentage or a test word (detected, fails,
     null, ...).
  2. A sentence is CITED if its unit or a parent bullet names a round (R###) or a REEVALUATION section.
  3. An uncited sentence is MAPPED if it shares its numbers with one of R712's 30 synopsis claims. Each of those
     claims names its source script, and R712 re-ran it. R712's claim table is read as audited (at AUDITED), since
     later rounds regenerate it (R728).
  4. The rest are looked up by their numbers, in the forms a results file prints them, in the computational
     outputs only (analysis/*_results.txt; reports/*.json, *.tsv, *.txt, *.csv):
     - those kept at HEAD;
     - those the purge deleted, read from 21cf43d.
     A file supports a sentence when two of its numbers co-occur there, or, for a one-number sentence, the number
     and one of its content words.
     Status: KEPT, PURGED_ONLY (the purged outputs support it better than any kept one), NOT_FOUND, or NO_NUMBERS.
  5. Every sentence in step 4 is read by hand, and REVIEW records where its evidence is.
Outputs: reports/r719/roundless_claims.tsv (every empirical sentence), reports/r719/roundless_claims_audit.json,
analysis/r719_roundless_claims_audit_results.txt.
Standard library only; deterministic.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SURFACES = ["STATE.md", "FINDINGS.md", "README.md", "ABSTRACT.md", "START_HERE.md"]
PRE_PURGE, PURGE = "21cf43d", "364c7df"
AUDITED = "89db670"                   # HEAD before R719: the surfaces and kept outputs as audited
R712_CLAIMS = ROOT / "reports" / "r712" / "claims.tsv"
OUT_DIR = ROOT / "reports" / "r719"
OUT_TSV = OUT_DIR / "roundless_claims.tsv"
OUT_JSON = OUT_DIR / "roundless_claims_audit.json"
OUT_RESULTS = ROOT / "analysis" / "r719_roundless_claims_audit_results.txt"
MAX_BYTES = 3_000_000
EVIDENCE_EXT = {".txt", ".json", ".tsv", ".csv"}
TEST_WORDS = re.compile(r"\b(detected|not detected|fails?|failed|null|survives?|replicat\w*|robust|significant|"
                        r"p\s*[=<]|power|holds|closes|passes|rejected)\b", re.I)
ROUND_RE = re.compile(r"\b[Rr](\d{3})\b")
NUM_RE = re.compile(r"(?<![\w.])[-+−]?\d+(?:[.,]\d+)*(?:\s?%)?")
STOP = set("""about above after again against because before being below between could every first found makes
might never other shows since their there these those though three under until where which while would within
without linear corpus tablet tablets words word signs sign value values reading readings result results round rounds
current baseline their""".split())

# ----------------------------------------------------------------------------- read by hand (step 5)
# NOT_A_CLAIM: bibliography, headers, pointers, framing, project facts. SOURCED_KEPT: the evidence is in a kept
# round (named). STALE_TEXT: the evidence is there but the sentence no longer says what it shows; R719 corrects the
# wording (STALE_FIXES). LOST would mean the only evidence was purged: no sentence is LOST.
def _r(verdict: str, note: str) -> dict:
    return {"verdict": verdict, "note": note}


REVIEW: dict[str, dict] = {
    "STATE:0.0": _r("STALE_TEXT", "header: 'maintained through Round 717'; the number is a round count"),
    "ABSTRACT:16.1": _r("NOT_A_CLAIM", "bibliography (Etudes Cretoises 31)"),
    "ABSTRACT:18.2": _r("NOT_A_CLAIM", "bibliography (Aegaeum 36)"),
    "START_HERE:2.0": _r("NOT_A_CLAIM", "maintenance history (rounds 574-616)"),
    "STATE:90.0": _r("SOURCED_KEPT", "R701: the 45,942 marginal-fallback proposals are in r701's docstring"),
    "STATE:93.1": _r("SOURCED_KEPT", "R704: false-positive rate 0.007 in its results and JSON"),
    "STATE:96.2": _r("SOURCED_KEPT", "R707: p(G) = 0.0002 in its results"),
    "STATE:147.0": _r("NOT_A_CLAIM", "a tablet number in R715's list (the entry is R715's)"),
    "START_HERE:65.0": _r("NOT_A_CLAIM", "a list number"),
    "STATE:3.0": _r("NOT_A_CLAIM", "headline: dates and record count"),
    "STATE:13.0": _r("SOURCED_KEPT", "R543 (C 0.9455 at Phaistos) and R712"),
    "STATE:14.0": _r("SOURCED_KEPT", "R538: pooled identical-pair share 0.767, per-family mean 0.761 (R712 C17)"),
    "STATE:218.1": _r("SOURCED_KEPT", "R654's METADATA_CHANGES and R702 (the Zakros mistag)"),
    "FINDINGS:2.1": _r("SOURCED_KEPT", "coverage v3 (R572; R712 C10-C11): 68.1% function-assigned + 18.2% read"),
    "FINDINGS:117.0": _r("SOURCED_KEPT", "R415 (joint posterior 0.1647) and R491"),
    "README:27.0": _r("STALE_TEXT", "KU-RO closure quoted as 64% with an 80% bound; R716 gives 60% and 79%"),
    "README:27.1": _r("SOURCED_KEPT", "coverage v3 (R572; R712)"),
    "README:27.2": _r("SOURCED_KEPT", "R415 and R491"),
    "README:35.1": _r("SOURCED_KEPT", "coverage v3 (R572; R712)"),
    "README:40.0": _r("NOT_A_CLAIM", "pointer to R563's predictions ledger"),
    "README:42.0": _r("STALE_TEXT", "'standard-library Python 3 only ... no randomness': the rounds seed their random "
                                    "draws, and tools/signreader needs PyTorch"),
    "README:43.0": _r("NOT_A_CLAIM", "where the snapshot is"),
    "README:48.0": _r("NOT_A_CLAIM", "bibliography count"),
    "README:83.0": _r("SOURCED_KEPT", "quotes STATE; R415 and R491"),
    "ABSTRACT:0.1": _r("STALE_TEXT", "'Program period: Rounds 1-573'"),
    "ABSTRACT:3.0": _r("NOT_A_CLAIM", "background"),
    "ABSTRACT:3.1": _r("STALE_TEXT", "'~573-round computational investigation'"),
    "ABSTRACT:4.4": _r("SOURCED_KEPT", "R462 and R489 (R712 C06)"),
    "ABSTRACT:4.5": _r("SOURCED_KEPT", "R478 and R485 (R712 C01, C02)"),
    "ABSTRACT:4.6": _r("SOURCED_KEPT", "the chancery rounds (R459, R527, R533; R712)"),
    "ABSTRACT:5.2": _r("SOURCED_KEPT", "R547 (R712 C25)"),
    "ABSTRACT:6.0": _r("SOURCED_KEPT", "R572 (R712 C10-C12)"),
    "ABSTRACT:6.1": _r("SOURCED_KEPT", "R572 (R712 C11)"),
    "ABSTRACT:6.5": _r("SOURCED_KEPT", "R559 and R572 (R712 C13, C15)"),
    "ABSTRACT:9.2": _r("SOURCED_KEPT", "R415 and R491"),
    "ABSTRACT:12.0": _r("NOT_A_CLAIM", "pointer to CORPUS_TRANSLATION.md"),
    "ABSTRACT:14.0": _r("NOT_A_CLAIM", "pointer to R563's 35 predictions"),
    "ABSTRACT:21.1": _r("NOT_A_CLAIM", "bibliography"),
    "ABSTRACT:23.3": _r("SOURCED_KEPT", "R415 and R491"),
    "FINDINGS:55.0": _r("SOURCED_KEPT", "the propose-and-test dichotomy (R508-R519, R567; qualified by R688)"),
    "README:19.1": _r("NOT_A_CLAIM", "framing"),
    "README:37.1": _r("STALE_TEXT", "'every specific reading ... fails its within-corpus null': R688 found most could "
                                    "not have passed by construction; unsupported, not refuted"),
    "ABSTRACT:5.5": _r("SOURCED_KEPT", "R558 (R712 C24)"),
    "ABSTRACT:7.1": _r("SOURCED_KEPT", "as FINDINGS:55.0"),
    "START_HERE:68.1": _r("NOT_A_CLAIM", "tool behaviour"),
    # hand checks among the CITED_ELSEWHERE group
    "FINDINGS:8.3": _r("SOURCED_KEPT", "R464: 43/51 hands write one tag, hand-entropy z = -20 (also R489)"),
    "FINDINGS:9.0": _r("SOURCED_KEPT", "R467: numeral present on 4.6% of roundels"),
    "STATE:209.0": _r("SOURCED_KEPT", "R415: joint posterior 0.1647 (R491)"),
    "STATE:20.0": _r("SOURCED_KEPT", "R525: quantity-sort effect +0.036 (R712 C22)"),
}
# the rest of CITED_ELSEWHERE: each cites a round that R714 kept; the numbers are there reprinted, rounded or
# re-run (R712, R716), and the 62 files that tie on the purged side are coincidences of small numbers (their topics
# are unrelated: translators, Anatolian Bayes runs, the corpus index)
GROUP_REVIEW = {"CITED_ELSEWHERE": _r("SOURCED_KEPT", "cited round kept; numbers reprinted, rounded or re-run")}
STALE_FIXES = {
    "STATE:0.0": "'maintained through Round 719'",
    "README:27.0": "KU-RO 'closes on 60% of testable sections (one-sided bound 79%)'",
    "README:37.1": "'No specific phonetic/lexical reading of an opaque item has passed a within-corpus null' + R688's "
                   "qualification",
    "README:42.0": "'The analysis rounds are deterministic and use standard-library Python 3 only ... random draws "
                   "are seeded; the sign reader (tools/signreader) needs PyTorch'",
    "ABSTRACT:0.1": "'Rounds 1-719'",
    "ABSTRACT:3.1": "'~720-round'",
}

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, check=True).stdout.decode("utf-8")


# ----------------------------------------------------------------------------- the synopsis, as sentences

ABBREV = ["e.g.", "i.e.", "c.", "cf.", "vs.", "et al.", "p.", "pp.", "No.", "Fig.", "ca.", "approx."]


def units(text: str) -> list[tuple[str, str]]:
    """(unit, context) for each bullet or paragraph, where context is the section heading plus the unit's parent
    bullets (tables and code blocks dropped)."""
    out, cur, cur_indent, stack, in_code, heading = [], [], 0, [], False, ""

    def flush():
        nonlocal cur
        if cur:
            text = " ".join(cur)
            while stack and stack[-1][0] >= cur_indent:
                stack.pop()
            out.append((text, " ".join([heading] + [t for _, t in stack])))
            stack.append((cur_indent, text))
            cur = []

    for line in text.splitlines():
        s = line.rstrip()
        if s.lstrip().startswith("```"):
            in_code = not in_code
            flush()
            continue
        if s.startswith("#") and not in_code:
            flush()
            stack.clear()
            heading = s
            continue
        if in_code or s.lstrip().startswith("|"):
            flush()
            stack.clear()
            continue
        if not s.strip():
            flush()
            continue
        m = re.match(r"(\s*)([-*]|\d+\.)\s", s)
        if m:
            flush()
            cur_indent = len(m.group(1)) + 1
        elif not cur:
            cur_indent = 0
            stack.clear()
        cur.append(s.strip())
    flush()
    return out


def sentences(unit: str) -> list[str]:
    t = unit
    for i, a in enumerate(ABBREV):
        t = t.replace(a, f"\x00{i}\x00")
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z*\"(\[`_])", t)
    out = []
    for p in parts:
        for i, a in enumerate(ABBREV):
            p = p.replace(f"\x00{i}\x00", a)
        out.append(p.strip())
    return [p for p in out if p]


def numbers_in(sentence: str) -> list[str]:
    s = ROUND_RE.sub(" ", sentence)
    s = re.sub(r"\b(1[89]\d\d|20[0-3]\d)\b", " ", s)          # years
    s = re.sub(r"`[^`]*`", " ", s)                          # code spans (file names, sign codes)
    s = re.sub(r"\*\d+", " ", s)                              # sign numbers such as *301
    out = []
    for m in NUM_RE.finditer(s):
        tok = m.group(0).replace("−", "-").replace(" ", "").lstrip("+")
        core = tok.lstrip("-").rstrip("%")
        if len(core.replace(".", "").replace(",", "")) < 2:
            continue
        out.append(tok)
    return list(dict.fromkeys(out))


def forms(tok: str) -> set[str]:
    """How a results file would print the number."""
    t = tok.lstrip("-")
    out = {t, t.replace(",", "")}
    if t.endswith("%"):
        v = t[:-1].replace(",", "")
        out |= {v, v + ".0%", v + ".0"}
        try:
            f = float(v)
            out |= {f"{f / 100:.2f}", f"{f / 100:.3f}", f"{f / 100:.4f}", f"{f:.1f}%", f"{f:.1f}"}
        except ValueError:
            pass
    elif re.fullmatch(r"\d+\.\d+", t):
        out |= {t + "0", t.rstrip("0").rstrip(".")}
    return out


def content_words(sentence: str) -> set[str]:
    return {x for x in re.findall(r"[a-z]{6,}", sentence.lower()) if x not in STOP}


# ----------------------------------------------------------------------------- evidence

def index_text(text: str) -> tuple[set[str], set[str]]:
    nums = {m.group(0).replace(" ", "").lstrip("+-−") for m in NUM_RE.finditer(text)}
    nums |= {n.rstrip("%") for n in nums} | {n.replace(",", "") for n in nums}
    return nums, set(re.findall(r"[a-z]{6,}", text.lower()))


def is_evidence(rel: str) -> bool:
    p = Path(rel)
    if p.suffix.lower() not in EVIDENCE_EXT:
        return False
    return rel.startswith("reports/") or (rel.startswith("analysis/") and p.name.endswith("_results.txt"))


def read_at(rev: str, paths: list[str]) -> dict[str, str]:
    """The files' text at a revision (one git cat-file call)."""
    req = "".join(f"{rev}:{p}\n" for p in paths).encode("utf-8")
    raw = subprocess.run(["git", "-C", str(ROOT), "cat-file", "--batch"], input=req, capture_output=True,
                         check=True).stdout
    out, pos = {}, 0
    for p in paths:
        nl = raw.index(b"\n", pos)
        size = int(raw[pos:nl].decode().split()[2])
        out[p] = raw[nl + 1:nl + 1 + size].decode("utf-8", errors="replace")
        pos = nl + 1 + size + 1
    return out


def indexed(texts: dict[str, str]) -> dict[str, tuple[set[str], set[str]]]:
    return {p: index_text(t) for p, t in texts.items() if len(t.encode("utf-8")) <= MAX_BYTES}


def kept_files() -> dict[str, tuple[set[str], set[str]]]:
    paths = [p for p in git("ls-tree", "-r", "--name-only", AUDITED, "analysis", "reports").splitlines()
             if is_evidence(p)]
    return indexed(read_at(AUDITED, paths))


def purged_files() -> dict[str, tuple[set[str], set[str]]]:
    paths = [p for p in git("diff", "--name-only", "--diff-filter=D", PRE_PURGE, PURGE).splitlines() if is_evidence(p)]
    return indexed(read_at(PRE_PURGE, paths))


def ranked(files: dict, nums: list[str], words: set[str], n: int = 3) -> list[tuple]:
    """The n files that support the sentence best: (file, numbers found, word hit)."""
    fs = [forms(x) for x in nums]
    scored = []
    for rel, (fnums, fwords) in files.items():
        k = sum(1 for f in fs if f & fnums)
        if k:
            scored.append((k, bool(words & fwords), rel))
    scored.sort(key=lambda t: (-t[0], -t[1], t[2]))
    return [(rel, k, hit) for k, hit, rel in scored[:n]]


def supports(top: tuple | None, n: int) -> bool:
    if not top:
        return False
    _, k, hit = top
    return k >= 2 or (n == 1 and k == 1 and hit)


def r712_claims() -> list[dict]:
    """R712's claim table as audited (at AUDITED, like the surfaces), so that the audit still reproduces after later
    rounds regenerate R712 on a corrected layer (R728)."""
    out = []
    rel = R712_CLAIMS.relative_to(ROOT).as_posix()
    for row in csv.DictReader(io.StringIO(read_at(AUDITED, [rel])[rel], newline=""), delimiter="\t"):
        text = " ".join([row["claim"], row["committed"], row["current"]])
        out.append({"id": row["id"], "source": row["source"], "status": row["status"],
                    "nums": index_text(text)[0], "words": content_words(row["claim"])})
    return out


def r712_match(nums: list[str], words: set[str], claims: list[dict]) -> dict | None:
    fs = [forms(x) for x in nums]
    for c in claims:
        k = sum(1 for f in fs if f & c["nums"])
        if k >= 2 or (k == 1 and len(nums) == 1 and len(words & c["words"]) >= 1):
            return c
    return None


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    kept, purged, claims = kept_files(), purged_files(), r712_claims()
    surfaces = read_at(AUDITED, SURFACES)
    rows = []
    for surface in SURFACES:
        text = surfaces[surface]
        for ui, (unit, context) in enumerate(units(text)):
            scope = unit + " " + context
            cited = sorted({int(r) for r in ROUND_RE.findall(scope)})
            reeval = "REEVALUATION" in scope
            for si, s in enumerate(sentences(unit)):
                nums = numbers_in(s)
                if not nums and not TEST_WORDS.search(s):
                    continue
                words = content_words(s)
                row = {"id": f"{surface.split('.')[0]}:{ui}.{si}", "surface": surface, "sentence": s,
                       "numbers": nums, "cited_rounds": cited, "reeval": reeval}
                own = [rel for rel in kept if any(re.search(rf"(^|/)r{r:03d}(_|/)", rel) for r in cited)]
                if (cited or reeval) and (not nums or not cited or supports(
                        (ranked({k: kept[k] for k in own}, nums, words, 1) or [None])[0], len(nums))):
                    row["status"] = "CITED"
                elif cited and (c := r712_match(nums, words, claims)):
                    row["status"], row["r712"] = "R712_MAPPED", f"{c['id']} {c['source']} ({c['status']})"
                elif cited:
                    kt, pt = ranked(kept, nums, words), ranked(purged, nums, words)
                    row["kept"], row["purged"] = kt, pt
                    k0, p0 = (kt[0] if kt else None), (pt[0] if pt else None)
                    row["status"] = ("CITED_PURGED" if supports(p0, len(nums)) and
                                     (not supports(k0, len(nums)) or p0[1] > k0[1]) else
                                     "CITED_ELSEWHERE" if supports(k0, len(nums)) else "CITED_UNMATCHED")
                    if row["id"] in REVIEW:
                        row["review"] = REVIEW[row["id"]]
                elif nums and (c := r712_match(nums, words, claims)):
                    row["status"], row["r712"] = "R712_MAPPED", f"{c['id']} {c['source']} ({c['status']})"
                else:
                    kt, pt = ranked(kept, nums, words), ranked(purged, nums, words)
                    row["kept"], row["purged"] = kt, pt
                    k0, p0 = (kt[0] if kt else None), (pt[0] if pt else None)
                    if not nums:
                        row["status"] = "NO_NUMBERS"
                    elif supports(p0, len(nums)) and (not supports(k0, len(nums)) or p0[1] > k0[1]):
                        row["status"] = "PURGED_ONLY"
                    elif supports(k0, len(nums)):
                        row["status"] = "KEPT"
                    else:
                        row["status"] = "NOT_FOUND"
                    if row["id"] in REVIEW:
                        row["review"] = REVIEW[row["id"]]
                rows.append(row)
    counts = Counter(r["status"] for r in rows)
    reviewed = [r for r in rows if r["status"] not in ("CITED", "R712_MAPPED")]
    for r in reviewed:
        rev = REVIEW.get(r["id"]) or GROUP_REVIEW.get(r["status"])
        if rev:
            r["review"] = rev
    verdicts = Counter(r["review"]["verdict"] for r in reviewed if "review" in r)
    unreviewed = [r["id"] for r in reviewed if "review" not in r]
    lost = [r["id"] for r in reviewed if r.get("review", {}).get("verdict") == "LOST"]
    verdict = ("NO_EVIDENCE_LOST" if not lost and not unreviewed else
               "EVIDENCE_LOST" if lost else "REVIEW_INCOMPLETE")
    w("=" * 78)
    w("R719 -- DID THE PURGE TAKE ANY SYNOPSIS CLAIM'S EVIDENCE WITH IT? (post hoc)")
    w("=" * 78)
    w(f"audited: the surfaces and kept outputs at {AUDITED}; purged outputs read from {PRE_PURGE}")
    w(f"evidence: {len(kept)} kept output files, {len(purged)} purged output files")
    w(f"empirical sentences: {len(rows)}; " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    w(f"read by hand: {len(reviewed)} ({len(REVIEW)} individually, the rest of CITED_ELSEWHERE as a group): "
      + ", ".join(f"{k} {v}" for k, v in sorted(verdicts.items())))
    w(f"VERDICT: {verdict}. Stale wording corrected by R719: {len(STALE_FIXES)} sentences.")
    w()
    for status in ("CITED_PURGED", "PURGED_ONLY", "CITED_UNMATCHED", "NOT_FOUND", "KEPT", "NO_NUMBERS",
                   "CITED_ELSEWHERE"):
        sel = [r for r in reviewed if r["status"] == status]
        w(f"--- {status} ({len(sel)})")
        for r in sel:
            if status == "CITED_ELSEWHERE" and r["id"] not in REVIEW:
                continue
            w(f"[{r['id']}] {r['sentence'][:240]}")
            w(f"     numbers {r['numbers']}")
            w(f"     kept {r.get('kept')}")
            w(f"     purged {r.get('purged')}")
            if "review" in r:
                w(f"     REVIEW: {r['review']['verdict']} -- {r['review']['note']}")
        w()
    with OUT_TSV.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("id\tstatus\tcited_rounds\tr712\tnumbers\tbest_kept\tbest_purged\treview\tsentence\n")
        for r in rows:
            fh.write("\t".join([r["id"], r["status"], ",".join(map(str, r["cited_rounds"])), r.get("r712", ""),
                                " ".join(r["numbers"]), (r.get("kept") or [[""]])[0][0],
                                (r.get("purged") or [[""]])[0][0], (r.get("review") or {}).get("verdict", ""),
                                r["sentence"].replace("\t", " ")]) + "\n")
    result = {"round": "r719", "post_hoc": True, "surfaces": SURFACES, "pre_purge": PRE_PURGE, "purge": PURGE,
              "n_kept_outputs": len(kept), "n_purged_outputs": len(purged), "counts": dict(sorted(counts.items())),
              "reviewed": reviewed, "review_verdicts": dict(sorted(verdicts.items())), "verdict": verdict,
              "lost": lost, "unreviewed": unreviewed, "stale_fixes": STALE_FIXES, "audited_rev": AUDITED,
              "surface_sha256": {s: hashlib.sha256(t.encode("utf-8")).hexdigest() for s, t in surfaces.items()}}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
