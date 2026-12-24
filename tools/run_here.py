#!/usr/bin/env python3
"""Run a script or a test of this repository from a checkout at any place.

The scripts up to r573 name their files by a folder on the author's disk. On another computer they stop; started from a
second checkout on the author's own, they read the first one and write into it. This runner reads every source, also of
the scripts that a script loads, with the folder of this checkout in the place of that one. It changes no script. A
script writes its results as ever, but into this checkout, where `git diff` shows what came out otherwise (a line that
names the path of the corpus always differs).

    python tools/run_here.py analysis/r527_arithmetic_error_typology.py
    python tools/run_here.py -m unittest tests.test_r724_theonym_positive_control

It does not help rounds that start old scripts in further processes of Python (R711 to R713, R742's examination, R745
and the rounds that adopted corrections of the corpus, up to R746), nor R726, which reads the text of an old script
itself. From a second checkout on the author's computer these still reach into the first one. Only the standard
library is needed.
"""

from __future__ import annotations

import importlib.machinery
import os
import re
import runpy
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
# The author's folder as those scripts spell it. (The brackets keep tools/repo_audit.py from taking it for a path that
# this file uses.)
ELSEWHERE = re.compile(rb"[E]:/OneDrive/Coding/LinA(?=[/\"'])")


def local(source: bytes) -> bytes:
    """The source of a script with the folder of this checkout in the place of the author's."""
    return ELSEWHERE.sub(lambda _: HERE.as_posix().encode("utf-8"), source)


def main(args: list[str]) -> int | None:
    if not args or args[0] in ("-h", "--help") or args == ["-m"]:
        print(__doc__)
        return 2
    sys.dont_write_bytecode = True
    # Read no compiled copy that an ordinary run has left: it holds the old folder. (The one named here is never made.)
    sys.pycache_prefix = str(HERE / "__no_pycache__")
    plain = importlib.machinery.SourceFileLoader.get_data
    importlib.machinery.SourceFileLoader.get_data = lambda self, path: (
        local(plain(self, path)) if str(path).endswith(".py") else plain(self, path)
    )
    os.chdir(HERE)
    if args[0] == "-m":
        sys.argv = args[1:]
        sys.path[:0] = [str(HERE), str(HERE / "tests")]
        runpy.run_module(sys.argv[0], run_name="__main__", alter_sys=True)
        return None
    script = (HERE / args[0]).resolve()
    sys.argv = list(args)
    sys.path.insert(0, str(script.parent))
    module = types.ModuleType("__main__")
    module.__file__ = str(script)
    sys.modules["__main__"] = module
    exec(compile(local(script.read_bytes()), str(script), "exec"), module.__dict__)
    return None


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
