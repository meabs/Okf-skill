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

    # followups.py: state is derived on read; similarity proposes, a judgement pinned to the text settles.
    import json
    d = fresh(tmp, "settle")
    fu = tmp / "settle-followups.md"
    fu.write_text(
        "* **F06** - `src/invoices/client.py#BatchClient.submit`. Why it matters: x. Ask: \"Where did 3 s connect and 20 s read come from?\" Concept: invoices/timeouts-have-no-known-reason.md\n"
        "  * Q: Where did the 3 s connect and 20 s read timeouts in submit come from, and who approves a change to them?\n"
        "* **F20** (done 2026-01-01) - `src/invoices/`. Why it matters: y. Ask: \"Agents changing this had to guess what the note describes. What is the right answer?\" Concept: none yet.\n")
    def status():
        r = run(SC / "followups.py", "status", fu, "--bundle", d, "--json")
        return {x["id"]: x for x in json.loads(r.stdout)}
    check("followups: baseline runs", run(SC / "followups.py", "baseline", fu, "--bundle", d, "--by", "process:test").returncode == 0)
    st = status()
    check("followups: after baseline the item is open and the gap holder is named", st["F06"]["state"] == "open" and st["F06"]["gap_recorded_in"] == ["invoices/timeouts-have-no-known-reason.md"])
    check("followups: a generic friction Ask needs a question, and a hand-written done is reported", st["F20"]["state"] == "needs-question" and any("by hand" in n for n in st["F20"]["notes"]))
    ans = d / "invoices/timeout-values-came-from-vendor.md"
    ans.write_text("---\ntype: History\ntitle: \"The 3 s connect and 20 s read timeouts in submit came from the vendor's 2019 guide; the integration owner approves changes\"\n"
                   "description: \"Read before changing the timeouts in submit.\"\nstatus: draft\nx-okf-interview-anchors: [\"src/invoices/client.py#BatchClient.submit\"]\n---\n\n"
                   "The connect and read timeouts were copied from the vendor's 2019 integration guide. The integration owner approves any change.\n\n**Why:** the vendor closes idle reads after 25 s.\n")
    look = d / "invoices/timeouts-are-logged.md"
    look.write_text("---\ntype: Gotcha\ntitle: \"Log the connect and read timeout values in submit when a timeout fires\"\n"
                    "description: \"Read before changing timeout handling in submit.\"\nstatus: draft\nx-okf-interview-anchors: [\"src/invoices/client.py#BatchClient.submit\"]\n---\n\n"
                    "When submit hits its connect or read timeout, log both values so the 3 s and 20 s timeouts can be compared with the vendor's.\n\n**Why:** ops asked for it.\n")
    st = status()
    cands = [c["concept"] for c in st["F06"]["questions"][0].get("candidates", [])]
    check("followups: a new concept that looks like an answer makes the item to-judge", st["F06"]["state"] == "to-judge" and "invoices/timeout-values-came-from-vendor.md" in cands)
    j = lambda c, v: run(SC / "followups.py", "judge", fu, "--bundle", d, "F06", "--concept", c, "--verdict", v, "--by", "agent:test")
    check("followups: judging a concept that still cites the item as an answer is refused", j("invoices/timeouts-have-no-known-reason.md", "answers").returncode != 0)
    j("invoices/timeouts-are-logged.md", "does-not-answer")
    st = status()
    check("followups: a look-alike judged not to answer does not settle the item", st["F06"]["state"] in ("to-judge", "open") and "invoices/timeouts-are-logged.md" not in [c["concept"] for c in st["F06"]["questions"][0].get("candidates", [])])
    j("invoices/timeout-values-came-from-vendor.md", "answers")
    st = status()
    check("followups: judged answer settles it and the stale Unknown: line is reported", st["F06"]["state"] == "settled" and any("still cited as open" in n for n in st["F06"]["notes"]))
    sub(ans, "approves any change", "approves any change, after a load test")
    check("followups: editing the answering concept reopens the item for judging", status()["F06"]["state"] == "to-judge")
    sub(ans, "approves any change, after a load test", "approves any change")
    t = fu.read_text(); fu.write_text(t.replace("who approves a change to them?\n", "who approves a change to them?\n  * Hard rule: yes\n", 1))
    check("followups: a hard rule needs a person to confirm", status()["F06"]["state"] == "to-confirm")
    check("followups: confirm refuses anyone but a human:<id>", run(SC / "followups.py", "confirm", fu, "--bundle", d, "F06", "--by", "agent:x").returncode != 0)
    run(SC / "followups.py", "confirm", fu, "--bundle", d, "F06", "--by", "human:reviewer")
    check("followups: confirmed hard rule settles", status()["F06"]["state"] == "settled")
    run(SC / "followups.py", "assign", fu, "F20", "--to", "partner integration owner")
    check("followups: assign is the one stored state", status()["F20"]["assigned"] == "partner integration owner")
    sub(d / "invoices/timeouts-have-no-known-reason.md", "(follow-up F06)", "(follow-up F99)")
    sub(d / "invoices/timeouts-have-no-known-reason.md", "Nobody knows why", "Where did the 3 s connect and 20 s read timeouts in submit come from, and who approves a change to them? Nobody knows why")
    r = run(SC / "check_content.py", d, "--log", fu)
    check("check_content: a copied question fails and an unknown follow-up ID is caught", r.returncode == 1 and "copies a follow-up question" in r.stdout and "F99" in r.stdout)

    # No source, no rule; stale_after; verification pinned to the text; gaps added by agents.
    d = fresh(tmp, "trust")
    c = d / "invoices/timeouts-have-no-known-reason.md"
    t = c.read_text()
    c.write_text(re.sub(r"\[\^(engineer|code)\](?!:)", "", t))
    r = run(SC / "check_content.py", d)
    check("check_content: a concept that cites no source fails", r.returncode == 1 and "cites no source" in r.stdout)
    c.write_text(t)
    sub(c, "status: draft", "status: draft\nstale_after: \"2020-01-01\"")
    r = run(SC / "check_content.py", d)
    check("check_content: past stale_after warns", "stale since 2020-01-01" in r.stdout)
    sub(c, 'stale_after: "2020-01-01"', 'stale_after: "next spring"')
    check("check_content: malformed stale_after fails", run(SC / "check_content.py", d).returncode == 1)
    sub(c, 'stale_after: "next spring"\n', "")
    check("verify.py refuses anyone but human:<id>", run(SC / "verify.py", c, "--by", "agent:x").returncode != 0)
    check("verify.py records a human verification", run(SC / "verify.py", c, "--by", "human:reviewer").returncode == 0)
    r = run(SC / "check_content.py", d)
    check("verified concept passes", r.returncode == 0)
    sub(c, "change them only in a PR of their own", "change them freely")
    r = run(SC / "check_content.py", d)
    check("check_content: text edited after verification without moving generated.at fails", r.returncode == 1 and "changed after its human verification" in r.stdout)
    gf = tmp / "gaps.md"
    r1 = run(SC / "followups.py", "add", gf, "--anchor", "src/invoices/client.py#BatchClient.submit", "--q", "Is a 409 from the vendor a duplicate or a conflict?")
    r2 = run(SC / "followups.py", "add", gf, "--anchor", "src/invoices/", "--q", "Who approves a new partner account?", "--hard-rule")
    st = {x["id"]: x for x in json.loads(run(SC / "followups.py", "status", gf, "--bundle", EX, "--json").stdout)}
    check("followups add numbers gaps and they are checkable", r1.stdout.strip() == "added F01" and r2.stdout.strip() == "added F02"
          and st["F02"]["hard_rule"] and st["F01"]["questions"][0]["question"].startswith("Is a 409"))

    # rule_tests.py: test candidates become skipped stubs; rerunning adds nothing; --check reports stubs.
    E2 = ROOT / "examples/invoice-import/after-run2"
    out = tmp / "rt" / "test_knowledge_rules.py"
    r = run(SC / "rule_tests.py", E2 / "knowledge-followups.md", "--bundle", E2 / "knowledge", "--out", out)
    text = out.read_text() if out.exists() else ""
    check("rule_tests writes one skipped stub per test candidate", r.returncode == 0 and text.count("@pytest.mark.skip") == 4 and "Rule: Never add any retry" in text)
    check("rule_tests is idempotent", "no new stubs" in run(SC / "rule_tests.py", E2 / "knowledge-followups.md", "--bundle", E2 / "knowledge", "--out", out).stdout)
    check("rule_tests stubs compile", subprocess.run([sys.executable, "-m", "py_compile", str(out)]).returncode == 0)
    check("rule_tests --check counts stubs", "0 written, 4 still stubs" in run(SC / "rule_tests.py", E2 / "knowledge-followups.md", "--bundle", E2 / "knowledge", "--out", out, "--check").stdout)
    out.write_text(re.sub(r"(?m)^.*okf-stub: F\d+\.1 .*\n", "", out.read_text(), count=1))
    check("rule_tests --check counts a written test", "1 written, 3 still stubs" in run(SC / "rule_tests.py", E2 / "knowledge-followups.md", "--bundle", E2 / "knowledge", "--out", out, "--check").stdout)
    for name, marker in (("KnowledgeRulesTest.java", "@Disabled("), ("knowledge-rules.test.ts", "test.skip("), ("knowledge-rule-tests.md", "<!-- okf-stub:")):
        o = tmp / "rt" / name
        r = run(SC / "rule_tests.py", E2 / "knowledge-followups.md", "--bundle", E2 / "knowledge", "--out", o)
        t = o.read_text() if o.exists() else ""
        check(f"rule_tests writes {name} stubs in its framework", r.returncode == 0 and t.count(marker) == 4 and "Rule: Never add any retry" in t
              and "no new stubs" in run(SC / "rule_tests.py", E2 / "knowledge-followups.md", "--bundle", E2 / "knowledge", "--out", o).stdout
              and "0 written, 4 still stubs" in run(SC / "rule_tests.py", E2 / "knowledge-followups.md", "--bundle", E2 / "knowledge", "--out", o, "--check").stdout)
    jt = (tmp / "rt" / "KnowledgeRulesTest.java").read_text()
    check("rule_tests JUnit file is one balanced class", jt.count("class KnowledgeRulesTest {") == 1 and jt.count("{") == jt.count("}"))

print(f"\n{len(fails)} failure(s)")
sys.exit(1 if fails else 0)
