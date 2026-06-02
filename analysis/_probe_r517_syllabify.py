#!/usr/bin/env python3
r"""Probe: check how r421.syllabify() handles the CV-skeleton forms I intend to
use as Anatolian/Semitic/Hurrian comparands.  syllabify expects hyphen-joined
(C)V syllables; a comparand with a coda or cluster must be pre-syllabified into
the CV-skeleton a LinB-value transfer would render (e.g. Hittite 'tarhunt' ->
the matchable open-syllable skeleton 'ta-ru-(...)').  Anything that returns ()
is unusable and must be re-expressed.  This guards against silently-nan nulls.
"""
import importlib.util
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

spec = importlib.util.spec_from_file_location(
    "r421", "E:/OneDrive/Coding/LinA/analysis/r421_linb_value_transfer_audit.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# Candidate comparand CV-skeletons (open-syllable, LinB-renderable) I plan to use
TESTS = [
    # Anatolian / Luwian
    "ta-ru", "ta-ru-na", "ku-pa-pa", "ti-wa", "ti-wa-ta", "ru-wa", "ar-ma",
    "a-ru-na", "la-ba-ra", " pa-ra ", "ma-ru-wa", "ti-ti", "ne-sa", "wa-na",
    # Semitic
    "ka-ru", "ku-mi-nu", "sa-pa", "ba-la", "ma-li-ku", "sa-ma", "ka-na",
    "ku-na", "se-me", "ra-pa", "ya-mu", "a-bu", "da-ga-na", "se-sa-ma",
    # Hurrian
    "te-su", "te-su-pa", "ki-ya", "se-ri", "hu-ra", "ar-de", "ti-sa",
    "a-la", "e-we", "ni-ru", "pu-ru-li", "sa-u-sa", "u-mi-ni",
    # forms with codas/clusters (EXPECT () -> must avoid / re-express)
    "tarhunt", "kupapa", "teshub", "yamm", "malik",
]
for s in TESTS:
    cv = s.replace("?", "").strip()
    syl = m.syllabify(cv)
    ok = "OK " if syl else "FAIL"
    print(f"  {ok} {s!r:18s} -> {syl}")
