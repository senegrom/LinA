#!/usr/bin/env python3
r"""Confirm every R508 candidate is actually attested in the corpus (freq>=1)
and parses as a fully-readable syllabic token (no PARTIAL / unparseable)."""
import io, sys, importlib.util
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
spec = importlib.util.spec_from_file_location(
    "r508", "E:/OneDrive/Coding/LinA/analysis/r508_linb_transfer_reading_tests.py")
r508 = importlib.util.module_from_spec(spec)
# import the module WITHOUT running main()
spec.loader.exec_module(r508)
r421 = r508.r421

freq, sites, supports = r421.extract_tokens(r421.load_corpus())
bad = []
for tok, *_ in r508.CANDIDATES:
    f = freq.get(tok, 0)
    signs = r421.split_signs(tok)
    st = r421.token_signs_status(signs) if signs else "UNPARSEABLE"
    flag = "" if (f >= 1 and st in ("SECURE", "READABLE")) else "  <-- CHECK"
    if flag:
        bad.append(tok)
    print(f"  {tok:14s} freq={f:2d} status={st:10s}{flag}")
print(f"\nProblem candidates: {bad if bad else 'NONE -- all attested & readable'}")
