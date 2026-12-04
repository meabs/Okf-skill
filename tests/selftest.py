#!/usr/bin/env python3
"""Regression test for the helper scripts. Standard library only (validate.py is run too when PyYAML is installed).
Usage: python3 -I tests/selftest.py"""
import shutil
import subprocess
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SC = ROOT / "skills/okf-interview/scripts"
EX = ROOT / "examples/invoice-import/after/knowledge"
REPO = ROOT / "examples/invoice-import/after/repo"
FOLLOW = ROOT / "examples/invoice-import/after/knowledge-followups.md"
fails = []


def run(*args):
    return subprocess.run([sys.executable, "-I", *map(str, args)], capture_output=True, text=True)


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


def fresh(tmp, name):
    d = tmp / name
    shutil.copytree(EX, d)
    return d


def sub(path, old, new):
    t = path.read_text()
    assert old in t, (path, old)
    path.write_text(t.replace(old, new, 1))


with tempfile.TemporaryDirectory() as td:
    tmp = Path(td)
    log = tmp / "log.md"
    log.write_text("".join(f"* **F0{i}** (open) q\n" for i in range(1, 8)))
    check("example passes check_links", run(SC / "check_links.py", EX).returncode == 0)
    r = run(SC / "check_content.py", EX, "--log", FOLLOW)
    check("example passes check_content with no warnings", r.returncode == 0 and "0 warning(s)" in r.stdout)
    r = run(SC / "check_anchors.py", EX, "--repo", REPO)
    check("example anchors resolve", r.returncode == 0 and "0 error(s)" in r.stdout)
    try:
        import yaml  # noqa: F401
        check("example passes validate --strict", run(SC / "validate.py", EX, "--strict").returncode == 0)
    except ImportError:
        print("skip validate.py (PyYAML not installed)")

    d = fresh(tmp, "broken-link")
    sub(d / "invoices/index.md", "(accepted-means-queued.md)", "(nope.md)")
    r = run(SC / "check_links.py", d)
    check("check_links flags a dangling link and the orphan", r.returncode == 1 and "broken link" in r.stdout and "not linked" in r.stdout)

    d = fresh(tmp, "placeholder")
    f = d / "invoices/accepted-means-queued.md"
    f.write_text(f.read_text() + "\nTODO write this\n")
    check("check_content flags TODO", run(SC / "check_content.py", d).returncode == 1)

    d = fresh(tmp, "footnote")
    f = d / "invoices/accepted-means-queued.md"
    f.write_text(f.read_text() + "\nA claim.[^ghost]\n")
    r = run(SC / "check_content.py", d)
    check("check_content flags undefined footnote", r.returncode == 1 and "ghost" in r.stdout)

    d = fresh(tmp, "dialogue")
    f = d / "invoices/accepted-means-queued.md"
    f.write_text(f.read_text() + "\nQ1: why? A: because\n")
    check("check_content flags raw dialogue", run(SC / "check_content.py", d).returncode == 1)

    d = fresh(tmp, "limit")
    f = d / "invoices/accepted-means-queued.md"
    f.write_text(f.read_text() + "\nLimit: recall unknown; see follow-up F09.\n")
    check("check_content flags unknown review item", run(SC / "check_content.py", d, "--log", log).returncode == 1)
    f.write_text(f.read_text().replace("F09", "F02"))
    check("check_content accepts a known review item", run(SC / "check_content.py", d, "--log", log).returncode == 0)

    d = fresh(tmp, "gap")
    f = d / "invoices/accepted-means-queued.md"
    f.write_text(f.read_text() + "\nThe procedure was not supplied.\n")
    check("check_content warns on bare gap phrase", "interview-gap" in run(SC / "check_content.py", d).stdout)
    f.write_text(f.read_text().replace("The procedure was not supplied.", 'A rule, for example "was not supplied" or `not established`.\n\nLimit: recall is not established; see follow-up F02.'))
    r = run(SC / "check_content.py", d, "--log", log)
    check("check_content ignores quoted phrases and Limit paragraphs", "interview-gap" not in r.stdout and r.returncode == 0)

    d = fresh(tmp, "restate")
    f = d / "invoices/accepted-means-queued.md"
    f.write_text(f.read_text() + "\n`BatchClient.submit` posts the batch to the gateway and parses the JSON body.\n")
    check("check_content warns on code restatement", "description of code" in run(SC / "check_content.py", d).stdout)

    d = fresh(tmp, "long")
    f = d / "invoices/accepted-means-queued.md"
    f.write_text(f.read_text() + "\nword " * 400 + "\n")
    check("check_content warns on a long concept", "words; concepts over" in run(SC / "check_content.py", d).stdout)

    d = fresh(tmp, "noreason")
    f = d / "invoices/one-client-per-partner-account.md"
    t2 = f.read_text()
    f.write_text(t2[:t2.index("**Why:**")] + "\n[^engineer]: Engineer interview\n")
    check("check_content warns when no reason is given", "no reason given" in run(SC / "check_content.py", d).stdout)

    d = fresh(tmp, "future")
    f = d / "invoices/no-chunking-here.md"
    t2 = f.read_text()
    old_at = re.search(r'(?m)^  at: "([^"]+)"', t2).group(1)
    f.write_text(t2.replace(old_at, "2999-01-01T09:00:00+00:00", 1))
    r = run(SC / "check_content.py", d)
    check("check_content rejects a generated.at in the future", r.returncode == 1 and "in the future" in r.stdout)

    d = fresh(tmp, "anchors")
    f = d / "invoices/no-chunking-here.md"
    sub(f, "src/invoices/client.py", "src/invoices/gone.py")
    r = run(SC / "check_anchors.py", d, "--repo", REPO)
    check("check_anchors flags a missing anchored file", r.returncode == 1 and "no longer exists" in r.stdout)
    sub(f, "src/invoices/gone.py", "src/invoices/client.py")
    t2 = f.read_text()
    f.write_text(t2.replace("#BatchClient.submit", "#BatchClient.vanished", 1) if "#BatchClient.submit" in t2 else t2.replace("#BatchClient.__init__", "#BatchClient.vanished", 1))
    r = run(SC / "check_anchors.py", d, "--repo", REPO)
    check("check_anchors flags a missing symbol", r.returncode == 1 and "not found" in r.stdout)

    r = run(SC / "find_concepts.py", EX, "src/invoices/client.py#__init__")
    check("find_concepts narrows by symbol", r.returncode == 0 and "trust_env" in r.stdout and "chunking" not in r.stdout)
    d = fresh(tmp, "blocklist")
    f = d / "invoices/no-chunking-here.md"
    t2 = f.read_text()
    line = next(l for l in t2.splitlines() if l.startswith("x-okf-interview-anchors:"))
    items = [x.strip().strip("'\"") for x in line.split(":", 1)[1].strip().strip("[]").split(",")]
    f.write_text(t2.replace(line, "x-okf-interview-anchors:\n" + "\n".join(f"  - {x}" for x in items + ["src/invoices/client.py"])))
    r = run(SC / "check_anchors.py", d, "--repo", REPO)
    check("check_anchors reads a YAML block list of anchors", "error: invoices/no-chunking-here" not in r.stdout)
    d = fresh(tmp, "blocklist2")
    f = d / "invoices/no-chunking-here.md"
    f.write_text(f.read_text().replace(line, "x-okf-interview-anchors:\n  - src/invoices/batching.py\n  - src/invoices/client.py"))
    r = run(SC / "find_concepts.py", d, "src/invoices/batching.py")
    check("find_concepts keeps the first item of a block list", "chunking" in r.stdout)

    r = run(SC / "find_concepts.py", EX, "README.md")
    check("find_concepts prints nothing for unrelated files", r.returncode == 0 and r.stdout == "")

    import hashlib
    pin = (ROOT / "skills/okf-interview/references/UPSTREAM-PIN.txt").read_text()
    check("validate.py still matches the recorded upstream hash", hashlib.sha256((SC / "validate.py").read_bytes()).hexdigest() in pin)

    d = tmp / "scaffold"
    r = run(SC / "new_concept.py", d / "decisions/x.md", "--type", "Decision", "--title", 'A "quoted" title', "--description", "d",
            "--interview", "Interview about x on 2026-01-01; no recording retained", "--anchor", "src/y.py#f",
            "--by", "process:test", "--index-note", "note")
    text = (d / "decisions/x.md").read_text() if (d / "decisions/x.md").exists() else ""
    check("scaffold writes frontmatter and index entry", r.returncode == 0 and "status: draft" in text and "* [A \"quoted\" title](x.md) - note" in (d / "decisions/index.md").read_text())
    check("unfilled scaffold is caught by check_content", run(SC / "check_content.py", d).returncode == 1)
    check("scaffold refuses to overwrite", run(SC / "new_concept.py", d / "decisions/x.md", "--type", "T", "--title", "t", "--description", "d",
                                              "--interview", "i", "--by", "p").returncode != 0)

print(f"\n{len(fails)} failure(s)")
sys.exit(1 if fails else 0)
