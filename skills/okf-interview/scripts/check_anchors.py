#!/usr/bin/env python3
"""Check that the code each concept is about still exists, and flag concepts whose code changed after they were written.

Reads `x-okf-interview-anchors` (a list of repo-relative `path` or `path#symbol`) from each concept's frontmatter.
Errors (exit 1):
  - an anchored path that no longer exists in --repo;
  - an anchored symbol that no longer appears in its file.
Warnings (exit 0):
  - with git available: an anchored file with commits after the concept's generated.at (re-ask the engineer, or
    re-check the concept against the code, before an agent relies on it);
  - a concept with no anchors (it cannot be checked for drift).
Knowledge that has drifted from the code misleads agents confidently; run this in CI or before each use.
Standard library only.  Usage: python3 -I check_anchors.py <bundle-root> --repo <repository-root>
"""
import re
import subprocess
import sys
from pathlib import Path

FM = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def field(fm, key):
    m = re.search(rf"(?m)^{re.escape(key)}:[ \t]*(.*)$", fm)
    if not m:
        return None
    v = m.group(1).strip()
    if v.startswith("["):
        return [x.strip().strip("'\"") for x in v.strip("[]").split(",") if x.strip()]
    if v == "":  # block list
        items, rest = [], fm[m.end():].splitlines()
        for line in rest[1:] if rest and not rest[0].strip() else rest:
            lm = re.match(r"^\s+-\s+(.*)$", line)
            if not lm:
                break
            items.append(lm.group(1).strip().strip("'\""))
        return items
    return v.strip("'\"")


def generated_at(fm):
    m = re.search(r"(?m)^\s+at:\s*['\"]?([^'\"\n]+)", fm.split("generated:", 1)[1]) if "generated:" in fm else None
    if not m:
        m = re.search(r"generated:\s*\{[^}]*\bat:\s*['\"]?([^'\",}]+)", fm)
    return m.group(1).strip() if m else None


def commits_since(repo, path, since):
    try:
        r = subprocess.run(["git", "-C", str(repo), "log", "--oneline", f"--since={since}", "--", path],
                           capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout.strip().splitlines() if r.returncode == 0 else None


def main(root, repo):
    errs, warns = [], []
    for md in sorted(root.rglob("*.md")):
        if md.name in ("index.md", "log.md"):
            continue
        m = FM.match(md.read_text(encoding="utf-8"))
        if not m or not re.search(r"(?m)^type:\s*\S", m.group(1)):
            continue
        rel = md.relative_to(root)
        anchors = field(m.group(1), "x-okf-interview-anchors") or []
        if isinstance(anchors, str):
            anchors = [anchors]
        if not anchors:
            warns.append(f"{rel}: no x-okf-interview-anchors, so drift from the code cannot be detected")
            continue
        since = generated_at(m.group(1))
        for a in anchors:
            path, _, symbol = a.partition("#")
            f = repo / path
            if not f.exists():
                errs.append(f"{rel}: anchor {a}: {path} no longer exists")
                continue
            if symbol and f.is_file():
                text = f.read_text(encoding="utf-8", errors="replace")
                if not re.search(r"\b" + re.escape(symbol.split(".")[-1]) + r"\b", text):
                    errs.append(f"{rel}: anchor {a}: symbol {symbol} not found in {path}")
            if since:
                c = commits_since(repo, path, since)
                if c:
                    warns.append(f"{rel}: {path} has {len(c)} commit(s) since the concept was written ({since}); re-check it")
    for w in warns:
        print("warning:", w)
    for e in errs:
        print("error:", e)
    print(f"{len(errs)} error(s), {len(warns)} warning(s)")
    return 1 if errs else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--repo" not in a:
        sys.exit("usage: check_anchors.py <bundle-root> --repo <repository-root>")
    i = a.index("--repo")
    repo = Path(a[i + 1]); del a[i:i + 2]
    if len(a) != 1 or not Path(a[0]).is_dir() or not repo.is_dir():
        sys.exit("usage: check_anchors.py <bundle-root> --repo <repository-root>")
    sys.exit(main(Path(a[0]), repo))
