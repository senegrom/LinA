"""Sparse, shallow fetch of mwenge/linearb.xyz (LinearBExplorer): only images/ and
the root data .js files (imagemaps.js = sign boxes, LinearBInscriptions.js, ...).
The papers/ PDFs (copyrighted books) are deliberately NOT fetched.
Afterwards the .git directory is removed so the copy is not a git repository."""
import shutil
import subprocess
from pathlib import Path

from common import ROOT  # noqa: E402
DEST = ROOT / "linearb_xyz"
URL = "https://github.com/mwenge/linearb.xyz.git"
PATTERNS = ["/images/", "/imagemaps.js", "/LinearBInscriptions.js", "/annotations.js",
            "/lexicon.js", "/lookups.js", "/contexts.js", "/groups.js", "/grapheme.js",
            "/manifest.json", "/imagemapper/README.md", "/imagemapper/imagemapper.js"]


def run(*args, cwd=None):
    print("+", " ".join(args), flush=True)
    subprocess.run(list(args), cwd=cwd, check=True)


def main():
    if DEST.exists() and (DEST / "images").exists():
        print("already present")
        return
    run("git", "-c", "http.userAgent=LinA-research-catalogue/1.0 (non-commercial academic research)",
        "clone", "--filter=blob:none", "--no-checkout", "--depth", "1", URL, str(DEST))
    run("git", "sparse-checkout", "init", "--no-cone", cwd=DEST)
    (DEST / ".git" / "info" / "sparse-checkout").write_text("\n".join(PATTERNS) + "\n",
                                                            encoding="utf-8")
    run("git", "-c", "http.userAgent=LinA-research-catalogue/1.0 (non-commercial academic research)",
        "checkout", "master", cwd=DEST)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=DEST, capture_output=True,
                          text=True).stdout.strip()
    (DEST / "_SOURCE.txt").write_text(
        f"source: {URL}\ncommit: {head}\nfetched: sparse (images/ + root data js), papers/ not fetched\n"
        "licence: none stated in repository (all rights reserved by default); "
        "local research copy only (UrhG 60c/60d); do not redistribute\n", encoding="utf-8")
    import os
    import stat

    def _onexc(func, p, exc):
        os.chmod(p, stat.S_IWRITE)
        func(p)

    shutil.rmtree(DEST / ".git", onexc=_onexc)
    print("done", head, "git dir removed:", not (DEST / ".git").exists())


if __name__ == "__main__":
    main()
