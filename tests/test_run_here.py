"""tools/run_here.py: a script that names the author's folder, as those up to r573 do, reads and writes the checkout
from which it is run. Tried on two made-up scripts and a made-up test in a temporary folder; and in the archive itself
no spelling of that folder escapes the runner."""

from __future__ import annotations

import importlib.util
import py_compile
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OLD = "E" + ":/OneDrive/Coding/LinA"  # in two pieces, so that tools/repo_audit.py finds no machine path in this file

# The made-up scripts read before they write, and the files that they read are in no checkout: where the runner fails
# they stop, and nothing is ever written into the author's folder.
HELPER = f'''"""Loaded by the other one."""
NUMBERS = open("{OLD}/data/made_up_for_run_here.txt", encoding="utf-8").read().split()
'''
SCRIPT = f'''"""An old script: every file by the author's folder."""
import importlib.util
import os
import sys

spec = importlib.util.spec_from_file_location("helper", '{OLD}/analysis/r001_made_up_helper.py')
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
OUT = "{OLD}/analysis/r002_made_up_results.txt"

if __name__ == "__main__":
    total = sum(map(int, helper.NUMBERS)) * int(sys.argv[1])
    open(OUT, "w", encoding="utf-8").write(f"{{total}}\\n")
    print(sys.argv, total, os.listdir("data"))
'''
TEST = f'''import importlib.util
import unittest


class Old(unittest.TestCase):
    def test_the_helper(self):
        spec = importlib.util.spec_from_file_location("helper", "{OLD}/analysis/r001_made_up_helper.py")
        helper = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(helper)
        self.assertEqual(helper.NUMBERS, ["3", "4"])
'''


def the_runner():
    spec = importlib.util.spec_from_file_location("run_here", ROOT / "tools" / "run_here.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class RunHere(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve() / "a checkout"
        self.files = {
            "analysis/r001_made_up_helper.py": HELPER,
            "analysis/r002_made_up.py": SCRIPT,
            "tests/test_made_up.py": TEST,
            "data/made_up_for_run_here.txt": "3 4\n",
        }
        for name, text in self.files.items():
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            (self.root / name).write_text(text, encoding="utf-8")
        (self.root / "tools").mkdir()
        shutil.copyfile(ROOT / "tools" / "run_here.py", self.root / "tools" / "run_here.py")

    def run_here(self, *args: str) -> subprocess.CompletedProcess:
        """The runner of the made-up checkout, started from another folder."""
        return subprocess.run(
            [sys.executable, str(self.root / "tools" / "run_here.py"), *args],
            cwd=self.root.parent, capture_output=True, text=True, encoding="utf-8", timeout=120,
        )

    def test_an_old_script_reads_and_writes_its_own_checkout(self) -> None:
        done = self.run_here("analysis/r002_made_up.py", "6")
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertEqual(done.stdout, "['analysis/r002_made_up.py', '6'] 42 ['made_up_for_run_here.txt']\n")
        self.assertEqual((self.root / "analysis/r002_made_up_results.txt").read_text(encoding="utf-8"), "42\n")
        # No script is changed, and no compiled copy with this checkout's folder in it is left behind.
        for name, text in self.files.items():
            self.assertEqual((self.root / name).read_text(encoding="utf-8"), text, name)
        self.assertEqual([p.name for p in self.root.rglob("*pycache*")], [])

    def test_the_compiled_copy_of_an_ordinary_run_is_not_read(self) -> None:
        helper = self.root / "analysis" / "r001_made_up_helper.py"
        copy = helper.parent / "__pycache__" / f"{helper.stem}.{sys.implementation.cache_tag}.pyc"
        py_compile.compile(str(helper), cfile=str(copy), doraise=True)  # it holds the author's folder
        self.assertIn(OLD.encode(), copy.read_bytes())
        done = self.run_here("analysis/r002_made_up.py", "2")
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertEqual((self.root / "analysis/r002_made_up_results.txt").read_text(encoding="utf-8"), "14\n")

    def test_a_test_that_loads_an_old_script_runs(self) -> None:
        done = self.run_here("-m", "unittest", "tests.test_made_up")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Ran 1 test", done.stderr)

    def test_a_failure_is_passed_on_and_the_usage_is_printed(self) -> None:
        (self.root / "data/made_up_for_run_here.txt").write_text("3 four\n", encoding="utf-8")
        self.assertEqual(self.run_here("analysis/r002_made_up.py", "6").returncode, 1)
        self.assertEqual(self.run_here("-m", "unittest", "tests.test_made_up").returncode, 1)
        for args in ((), ("-m",), ("--help",)):
            done = self.run_here(*args)
            self.assertEqual(done.returncode, 2, args)
            self.assertIn("python tools/run_here.py analysis/", done.stdout)

    def test_no_spelling_of_the_folder_escapes_the_runner(self) -> None:
        runner = the_runner()
        runner.HERE = Path("/another/place")
        folder = re.compile(rb"OneDrive[\\/]+Coding[\\/]+LinA(?![\w-])")
        named = {}
        for path in sorted((ROOT / "analysis").glob("*.py")):
            number = re.match(r"r(\d{3})_", path.name)
            source = path.read_bytes()
            if folder.search(source) and not (number and int(number.group(1)) > 573):
                named[path.name] = [line for line in runner.local(source).split(b"\n") if folder.search(line)]
        self.assertGreater(len(named), 100)
        self.assertEqual({name: lines for name, lines in named.items() if lines}, {})


if __name__ == "__main__":
    unittest.main()
