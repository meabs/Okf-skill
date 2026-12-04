#!/usr/bin/env python3
"""Record that a named person has read and confirmed a concept's current text.

OKF counts a verification only while it is not older than `generated.at`, so it relies on whoever edits a concept
to bump `generated.at` when the meaning changes. This script also pins the verification to the text: it stores a
hash of the title and body in `x-okf-interview-verified-digest`, and `check_content.py` fails a concept whose text
has changed since then while the verification still looks current. Only a `human:<id>` the person gave you may be
recorded; never infer an id from a login or git configuration, and never record your own confirmation.

Usage: python3 -I verify.py <concept.md> --by human:<id> [--at 2026-12-04T17:00:00Z]
       python3 -I verify.py <concept.md> --digest        (print the current digest)
Standard library only.
"""
import argparse
import datetime
import hashlib
import re
import sys
from pathlib import Path

FM = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def split(raw):
    m = FM.match(raw)
    if not m:
        sys.exit("no frontmatter")
    return m.group(1), raw[m.end():]


def title_of(fm):
    m = re.search(r"(?m)^title:[ \t]*(.+)$", fm)
    v = m.group(1).strip() if m else ""
    return v[1:-1] if len(v) > 1 and v[0] == v[-1] and v[0] in "'\"" else v


def digest(fm, body):
    """Hash of what a reader confirms: the title and the body, ignoring trailing whitespace on lines."""
    text = "\n".join(line.rstrip() for line in body.strip().splitlines())
    return hashlib.sha256(f"{title_of(fm)}\0{text}".encode()).hexdigest()[:16]


def main():
    a = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    a.add_argument("concept", type=Path)
    a.add_argument("--by")
    a.add_argument("--at")
    a.add_argument("--digest", action="store_true")
    a = a.parse_args()
    raw = a.concept.read_text(encoding="utf-8")
    fm, body = split(raw)
    d = digest(fm, body)
    if a.digest:
        print(d)
        return 0
    if not a.by or not re.fullmatch(r"human:[A-Za-z0-9._@-]+", a.by):
        sys.exit("--by must be human:<id>, the id the person gave you")
    at = a.at or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    event = f'  - {{ by: "{a.by}", at: "{at}" }}'
    lines = fm.split("\n")
    i = next((n for n, l in enumerate(lines) if re.match(r"verified:", l)), None)
    if i is None:
        lines += ["verified:", event]
    elif lines[i].strip() == "verified:":
        j = i + 1
        while j < len(lines) and lines[j].startswith((" ", "\t")):
            j += 1
        lines.insert(j, event)
    else:
        sys.exit("verified: is written inline; rewrite it as a block list (verified:\\n  - { by: ..., at: ... }) first")
    lines = [l for l in lines if not l.startswith("x-okf-interview-verified-digest:")]
    lines.append(f"x-okf-interview-verified-digest: {d}")
    a.concept.write_text("---\n" + "\n".join(lines) + "\n---\n" + body, encoding="utf-8")
    print(f"recorded {a.by} at {at}; digest {d}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
