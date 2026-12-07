"""Build _private/denylist.txt (local only, gitignored) from a seeds file.

Seeds live in the gitignored _private/denylist-seeds.txt (override with --seeds).
Format: sections in [brackets], one value per line, '#' starts a comment.

    [workspace]          directory containing the repos below (first value used)
    /path/to/workspace
    [repos]              internal repo names; authors are mined via git shortlog
    acmeproj
    acme-portal
    [domains]            internal domains / prefixes
    corp.example
    [exclude_authors]    names never added (e.g. yourself), case-insensitive
    jane placeholder
    [project_id_files]   files with one project ID per line
    /path/to/project_ids.txt

Exits 2 if the seeds file is missing.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SEEDS = ROOT / "_private" / "denylist-seeds.txt"
DEFAULT_OUT = ROOT / "_private" / "denylist.txt"


def parse_seeds(text):
    sections = {}
    cur = None
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = re.fullmatch(r"\[(\w+)\]", line)
        if m:
            cur = sections.setdefault(m.group(1), [])
        elif cur is not None:
            cur.append(line)
    return sections


def split_names(raw, exclude=()):
    """Split a shortlog author field ("A and B", "A, B") into valid person names."""
    excl = {e.lower() for e in exclude} | {"devops"}
    names = set()
    for piece in re.split(r",| and ", raw):
        name = piece.strip()
        if " " not in name or "\\" in name or name.lower() in excl:
            continue
        names.add(name)
    return names


def authors(repo, exclude=()):
    r = subprocess.run(["git", "-C", str(repo), "shortlog", "-sne", "HEAD"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(f"WARNING: git shortlog failed for {repo.name} (rc={r.returncode})", file=sys.stderr)
        return set()
    names = set()
    for line in r.stdout.splitlines():
        parts = line.strip().split("\t", 1)
        if len(parts) == 2:
            names |= split_names(parts[1].split("<")[0], exclude)
    return names


def build_terms(seeds):
    repos = seeds.get("repos", [])
    exclude = seeds.get("exclude_authors", [])
    terms = set(repos) | set(seeds.get("domains", []))
    ws = Path(seeds["workspace"][0]) if seeds.get("workspace") else None
    if ws:
        for r in repos:
            if (ws / r / ".git").exists():
                terms |= authors(ws / r, exclude)
    for f in seeds.get("project_id_files", []):
        p = Path(f)
        if p.is_file():
            for line in p.read_text().splitlines():
                line = line.strip()
                if line and not line.startswith("#"):
                    terms.add(line)
    return terms


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=Path, default=DEFAULT_SEEDS)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    a = ap.parse_args(argv)
    if not a.seeds.is_file():
        print(f"ERROR: seeds file not found: {a.seeds} (see scripts/build_denylist.py docstring)",
              file=sys.stderr)
        return 2
    terms = build_terms(parse_seeds(a.seeds.read_text(encoding="utf-8")))
    a.out.parent.mkdir(exist_ok=True)
    a.out.write_text("\n".join(sorted(terms, key=str.lower)) + "\n")
    print(f"wrote {len(terms)} terms to {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
