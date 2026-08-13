#!/usr/bin/env python3
"""Safe launcher for the Linear-A dialogue prompt generator.

The original corrected-lineation generator is preserved verbatim as
``build_prompt_corpus_grouped_pilot_source.txt``. Its grouped presentation was
an invalid register-separation surface, so this launcher makes the deterministic
shuffled order the default. Pass ``--grouped`` only to reproduce the archived
pilot layout.
"""
from __future__ import annotations

import importlib.util
import sys
from importlib.machinery import SourceFileLoader
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "build_prompt_corpus_grouped_pilot_source.txt"


def main() -> int:
    args = sys.argv[1:]
    grouped = "--grouped" in args
    args = [arg for arg in args if arg != "--grouped"]
    if not grouped and "--shuffle" not in args:
        args.append("--shuffle")
    sys.argv = [str(SOURCE), *args]

    loader = SourceFileLoader("_lina_dialogue_prompt_source", str(SOURCE))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    if spec is None:
        raise ImportError(f"could not build module spec for {SOURCE}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    loader.exec_module(module)
    return int(module.main())


if __name__ == "__main__":
    raise SystemExit(main())
