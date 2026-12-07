"""Scan publishable files for denylisted terms. Exit 0 clean, 1 hits, 2 no denylist."""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGETS = ["docs", "mkdocs.yml", "README.md", ".github", "scripts", "tests", "requirements.txt"]


def find_hits(paths, terms):
    pats = [(t, re.compile(r"(?<![\w-])" + r"\s+".join(re.escape(w) for w in t.split()) + r"(?![\w-])", re.I)) for t in terms]
    hits = []
    for p in paths:
        try:
            lines = Path(p).read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for n, line in enumerate(lines, 1):
            for term, pat in pats:
                if pat.search(line):
                    hits.append((p, n, term))
    return hits


def collect(root):
    files = []
    for t in TARGETS:
        p = root / t
        if p.is_file():
            files.append(p)
        elif p.is_dir():
            files += sorted(f for f in p.rglob("*") if f.is_file() and "__pycache__" not in f.parts)
    return files


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--denylist", type=Path, default=None)
    a = ap.parse_args(argv)
    dl = a.denylist or a.root / "_private" / "denylist.txt"
    if not dl.is_file():
        print(f"ERROR: denylist not found: {dl} (run scripts/build_denylist.py)", file=sys.stderr)
        return 2
    terms = [l.strip() for l in dl.read_text(encoding="utf-8").splitlines() if l.strip()]
    if not terms:
        print(f"ERROR: denylist is empty: {dl}", file=sys.stderr)
        return 2
    hits = find_hits(collect(a.root), terms)
    for p, n, term in hits:
        try:
            p = p.relative_to(a.root)
        except ValueError:
            pass
        print(f"{p}:{n}: {term}")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
