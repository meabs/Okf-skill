#!/usr/bin/env python3
"""Scaffold one interview-derived OKF concept with correct frontmatter and matching footnotes.

It fills the real current timestamp, anchors and source entries, and a body skeleton (rule, Why, Applies to,
Instead / how to check, Unknown); you write the body.  It never marks content verified.
Standard library only.

Usage:
  python3 -I new_concept.py <bundle-root>/<dir>/<name>.md --type Decision --title "..." --description "..." \
      --interview "Interview with <role> about <scope> on 2026-01-01; no recording retained" \
      --anchor src/x.py#symbol [--anchor ...] [--code "https://github.com/o/r/blob/<sha>/src/x.py"] \
      --by "<agent>/<model>" [--synthetic] [--tag t ...] [--index-note "one line"] [--stale-after 2027-03-31]
"""
import argparse
import datetime
import sys
from pathlib import Path


def q(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def main():
    a = argparse.ArgumentParser()
    a.add_argument("path")
    a.add_argument("--type", required=True)
    a.add_argument("--title", required=True)
    a.add_argument("--description", required=True)
    a.add_argument("--interview", required=True, help="truthful description of the interview scope (no invented URL or transcript)")
    a.add_argument("--anchor", action="append", default=[], help="repo-relative path or path#symbol the concept is about (repeatable)")
    a.add_argument("--code", help="optional code/history source (pinned URL or revision + path) when the body states something taken from it")
    a.add_argument("--by", required=True, help="real producer, e.g. 'process:okf-interview-author'")
    a.add_argument("--tag", action="append", default=[])
    a.add_argument("--synthetic", action="store_true", help="label as synthetic scenario knowledge")
    a.add_argument("--stale-after", help="only when a source has a known review or refresh date (a vendor guide's next version, a freeze calendar); never guessed")
    a.add_argument("--force", action="store_true")
    a.add_argument("--index-note", help="also append a link to the directory index.md with this one-line description")
    a = a.parse_args()
    p = Path(a.path)
    if p.suffix != ".md" or p.name in ("index.md", "log.md"):
        sys.exit("path must be a concept .md file (not index.md or log.md)")
    if p.exists() and not a.force:
        sys.exit(f"{p} exists; use --force to overwrite")
    now = datetime.datetime.now().astimezone().replace(microsecond=0).isoformat()
    fm = ["---", f"type: {a.type}", f"title: {q(a.title)}", f"description: {q(a.description)}"]
    if a.tag:
        fm.append("tags: [" + ", ".join(a.tag) + "]")
    fm += ["status: draft"]
    if a.stale_after:
        try:
            datetime.datetime.fromisoformat(a.stale_after.replace("Z", "+00:00"))
        except ValueError:
            sys.exit("--stale-after must be an RFC 3339 date or date-time, e.g. 2027-03-31")
        fm.append(f"stale_after: {q(a.stale_after)}")
    if a.anchor:
        fm.append("x-okf-interview-anchors: [" + ", ".join(q(x) for x in a.anchor) + "]")
    if a.synthetic:
        fm.append("x-okf-interview-synthetic: true")
    fm += ["sources:", "  - id: engineer", f"    resource: {q(a.interview)}", f"    title: {q('Engineer interview')}"]
    if a.code:
        fm += ["  - id: code", f"    resource: {q(a.code)}", f"    title: {q('Code evidence')}"]
    fm += ["generated:", f"  by: {q(a.by)}", f"  at: {q(now)}", "---", ""]
    body = ["**Synthetic: from a simulated engineer interview; fictional, unreviewed draft.**", ""] if a.synthetic else []
    body += ["<Lead with the rule, scoped, in one or two sentences.>[^engineer]", "",
             "**Why:** <The reason, incident or outside party: the part only the engineer knew.>", "",
             "**Applies to:** <Anchors and conditions; when it does not apply.>", "",
             "**Instead / how to check:** <What to do, or how to tell you are in this situation. Delete if not relevant.>", "",
             "**Unknown:** <What nobody knows and what to do meanwhile; cite the follow-up ID. Delete if not relevant.>", "",
             "[^engineer]: Engineer interview"]
    if a.code:
        body += ["[^code]: <Code evidence; cite it only where the body states something taken from the code, else remove this line and the source>"]
    body += [""]
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(fm + body), encoding="utf-8")
    if a.index_note:
        idx = p.parent / "index.md"
        head = "" if idx.exists() else "# " + p.parent.name.replace("-", " ").title() + "\n\n"
        with idx.open("a", encoding="utf-8") as f:
            f.write(head + f"* [{a.title}]({p.name}) - {a.index_note}\n")
    print(f"wrote {p}; replace the placeholder body, add it to the directory index.md, then run check_links.py and validate.py")


if __name__ == "__main__":
    main()
