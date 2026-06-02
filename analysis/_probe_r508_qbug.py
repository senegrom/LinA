#!/usr/bin/env python3
r"""Confirm the trailing-'?' bug: comparand strings like 'ko-ri-to?' fail to
syllabify, so skeleton_match/strict_match silently return False and the
per-comparand null returns nan.  Show clean vs '?'-suffixed behaviour."""
import io, sys, importlib.util
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
spec = importlib.util.spec_from_file_location(
    "r421", "E:/OneDrive/Coding/LinA/analysis/r421_linb_value_transfer_audit.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

for comp in ["ko-ri-to", "ko-ri-to?", "e-ra", "ku-pa-ri-so?", "a-mi-ni-so?"]:
    print(f"syllabify({comp!r:16s}) = {m.syllabify(comp)}")

print()
print("skeleton_match('ki-ri-ta2','ko-ri-to')  =", m.skeleton_match("ki-ri-ta2", "ko-ri-to"))
print("skeleton_match('ki-ri-ta2','ko-ri-to?') =", m.skeleton_match("ki-ri-ta2", "ko-ri-to?"))
