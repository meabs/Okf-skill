#!/usr/bin/env python3
"""List the concepts an agent should read before changing the given files (just-in-time retrieval).

Matches each path against the `x-okf-interview-anchors` of every concept (an anchor `src/a.py#Sym` matches the file
`src/a.py`; an anchor that is a directory matches every file under it). Pass `path#symbol` to narrow to concepts
anchored on that symbol (or on the whole file). Prints one line per concept:
the rule (title), its file, the type, and a flag when the agent should check before relying on it: [stale since
<date>] past stale_after, [unverified] with no current human verification.  Prints nothing when no concept applies, so it is cheap to call before
every change, from an agent instructions file or a pre-edit hook.  Deprecated concepts are skipped.
Standard library only.
Usage: python3 -I find_concepts.py <bundle-root> <path>[#symbol] [...]   (paths relative to the repository root)
"""
import datetime
import re
import sys
from pathlib import Path

FM = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def scalar(fm, key):
    m = re.search(rf"(?m)^{key}:[ \t]*(.+)$", fm)
    if not m:
        return ""
    v = m.group(1).strip()
    if len(v) > 1 and v[0] == v[-1] and v[0] in "'\"":
        v = v[1:-1].replace('\\"', '"')
    return v


def anchors(fm):
    m = re.search(r"(?m)^x-okf-interview-anchors:[ \t]*(.*)$", fm)
    if not m:
        return []
    v = m.group(1).strip()
    if v.startswith("["):
        return [x.strip().strip("'\"") for x in v.strip("[]").split(",") if x.strip()]
    return [lm.group(1).strip().strip("'\"") for lm in re.finditer(r"(?m)^\s+-\s+(.*)$", re.split(r"\n(?=\S)", fm[m.end():], maxsplit=1)[0])]


def matches(anchor, query):
    a, _, asym = anchor.partition("#")
    p, _, qsym = query.partition("#")
    a, p = a.strip("/"), p.strip("/").removeprefix("./")
    if not (p == a or p.startswith(a + "/")):
        return False
    return not (asym and qsym) or asym == qsym or asym.endswith("." + qsym) or qsym.endswith("." + asym)


def when(v):
    try:
        t = datetime.datetime.fromisoformat(v.strip().strip("'\"").replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)


def flags(fm):
    out = []
    st = scalar(fm, "stale_after")
    if st and st not in ("null", "~"):
        t = when(st)
        if t is None or t <= datetime.datetime.now(datetime.timezone.utc):
            out.append(f"stale since {st}" if t else f"stale (malformed stale_after {st})")
    gen = re.search(r"(?m)^\s+at:\s*['\"]?([^'\"\n]+)", fm.split("generated:", 1)[1]) if "generated:" in fm else None
    g = when(gen.group(1)) if gen else None
    human = [when(v) for v in re.findall(r"by:\s*['\"]?human:[^,'\"}\n]+['\"]?\s*,\s*at:\s*['\"]?([^'\"}\n,]+)", fm)]
    if not any(t and (g is None or t >= g) for t in human):
        out.append("unverified")
    return "".join(f" [{f}]" for f in out)


def main(root, paths):
    hits = []
    for md in sorted(root.rglob("*.md")):
        if md.name in ("index.md", "log.md"):
            continue
        m = FM.match(md.read_text(encoding="utf-8"))
        if not m or not scalar(m.group(1), "type") or scalar(m.group(1), "status") == "deprecated":
            continue
        if any(matches(a, p) for a in anchors(m.group(1)) for p in paths):
            hits.append((md.relative_to(root), scalar(m.group(1), "title") or md.stem, scalar(m.group(1), "type"), flags(m.group(1))))
    for rel, title, typ, fl in hits:
        print(f"- {title} ({typ}){fl}: {root / rel}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 3 or not Path(sys.argv[1]).is_dir():
        sys.exit("usage: find_concepts.py <bundle-root> <path> [<path> ...]")
    sys.exit(main(Path(sys.argv[1]), sys.argv[2:]))
