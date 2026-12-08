#!/usr/bin/env python3
"""Knowledge follow-ups whose state is worked out on every read, not ticked off by hand.

A follow-up (in knowledge-followups.md, outside the bundle) keeps one or more questions the bundle cannot answer
yet. Its state is derived each time this script runs:

  open           no concept in the bundle looks like an answer, or every candidate was judged not to answer it;
  assigned       open, and someone owns it (the only state written down: `(assigned: <who>)`);
  to-judge       a concept now looks like an answer, and nobody has judged whether it really is one;
  to-confirm     an agent judged it answered, but it is marked `Hard rule: yes`, so a person must confirm;
  settled        every question has an answering concept, judged (and confirmed where needed) against that
                 concept's current text.

Similarity only proposes candidates; it never settles anything. A close match is often the concept that records
the gap itself, or one that talks about the same thing without answering it. A judgement is stored with a hash of
the question and the concept's current text, so it stops counting the moment either changes: the item goes back
to to-judge (or open, if the concept was deleted or deprecated) without anyone editing it. A concept that still
cites the item (normally in its Unknown: line) never counts as an answer, and once an item settles, any concept still citing
it there is reported as stale.

Format (one bullet per item; sub-bullets are optional and written by this script or by hand):

  * **F01** (open) - `path#symbol`. Why it matters: ... Ask: "..." Concept: area/file.md
    * Q: <the question, stated as the gap, with no names of who asked or how they phrased it>
    * Hard rule: yes
    * Judged Q1: area/answer.md @1a2b3c4d5e6f answers (agent:<model>, 2026-12-04)
    * Confirmed Q1: area/answer.md @1a2b3c4d5e6f (human:<id>, 2026-12-04)

With no Q: lines the quoted Ask: text is the question. The status word in brackets is ignored except
`assigned: <who>`; `(done ...)` is reported when the check does not agree.

Commands:
  status  <followups> --bundle <dir> [--json] [--min-score 0.3]
  judge   <followups> --bundle <dir> <ID> --concept <path> --verdict answers|does-not-answer --by agent:<model> [--q N]
  confirm <followups> --bundle <dir> <ID> --by human:<id> [--q N]
  assign  <followups> <ID> --to "<role or name>"
  add     <followups> --anchor <path#symbol> --q "<question>" [--why "<one line>"] [--hard-rule]
          for an agent that hit a gap while using the bundle: appends the next F-number, open
  baseline <followups> --bundle <dir> --by <agent or process>
           right after writing a bundle: record that every current candidate does not answer the open items
           (true by construction, since they were logged because the bundle did not answer them), so later reads
           surface only concepts added or changed since.
Standard library only.
"""
import argparse
import datetime
import hashlib
import json
import math
import re
import sys
from pathlib import Path

FM = re.compile(r"\A---\n(.*?)\n---\n", re.S)
ITEM = re.compile(r"^\*\s+\*\*(F\d{2,3})\*\*(?:\s*\(([^)]*)\))?(.*)$")
SUB = re.compile(r"^\s+\*\s+(.*)$")
JUDGED = re.compile(r"^Judged(?: Q(\d+))?:\s*((?:\S+\s+@[0-9a-f]{12}(?:,\s*)?)+)\s+(answers|does-not-answer)\s*\(([^,)]*)(?:,\s*([^)]*))?\)")
PAIR = re.compile(r"(\S+)\s+@([0-9a-f]{12})")
CONFIRMED = re.compile(r"^Confirmed(?: Q(\d+))?:\s*(\S+)\s+@([0-9a-f]{12})\s*\(([^,)]*)(?:,\s*([^)]*))?\)")
ASK = re.compile(r'Ask(?:\s+[^:"]{0,40})?:\s*"([^"]+)"')
GENERIC = re.compile(r"^Agents (?:changing this had to guess|found)", re.I)
CITE = re.compile(r"follow-?ups?\s+((?:F\d{2,3}(?:\s*(?:,|and)\s*)?)+)", re.I)
UNKNOWN = re.compile(r"(?ms)^\*\*Unknown:?\*\*.*?(?=\n\s*\n|\Z)")
STOP = set("""a an and are as at be been before but by can could did do does done for from had has have how if in
into is it its may more must no not of on or our over should so than that the their them then there these they this
those to under up was we were what when where which who why will with would you your any each every other""".split())


def today():
    return datetime.date.today().isoformat()


def words(text):
    out = []
    for w in re.findall(r"[a-z0-9]+", text.lower().replace("_", " ").replace("-", " ")):
        if len(w) < 3 or w in STOP:
            continue
        if len(w) > 4 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        out.append(w)
    return out


def scalar(fm, key):
    m = re.search(rf"(?m)^{key}:[ \t]*(.+)$", fm)
    if not m:
        return ""
    v = m.group(1).strip()
    return v[1:-1] if len(v) > 1 and v[0] == v[-1] and v[0] in "'\"" else v


def load_concepts(bundle):
    concepts = {}
    for md in sorted(bundle.rglob("*.md")):
        if md.name in ("index.md", "log.md"):
            continue
        raw = md.read_text(encoding="utf-8")
        m = FM.match(raw)
        if not m or not scalar(m.group(1), "type"):
            continue
        fm, body = m.group(1), raw[m.end():]
        rel = md.relative_to(bundle).as_posix()
        # Any citation of a follow-up marks the concept as recording that gap (the skill puts it in the Unknown: line,
        # but a citation in Applies to: or the body says the same thing).
        cited = {i for m in CITE.finditer(body) for i in re.findall(r"F\d{2,3}", m.group(1))}
        text = re.sub(r"(?m)^\[\^[^\]]+\]:.*$", "", UNKNOWN.sub("", body))   # the answer, not the gap or sources
        title = scalar(fm, "title")
        concepts[rel] = {
            "path": rel, "title": title, "deprecated": scalar(fm, "status") == "deprecated",
            "unknown_ids": cited, "body": body,
            "words": words(f"{title} {scalar(fm, 'description')} {text}"),
        }
    return concepts


def fingerprint(question, concept):
    return hashlib.sha256(f"{question.strip()}\0{concept['title']}\0{concept['body'].strip()}".encode()).hexdigest()[:12]


def parse(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    items, cur = [], None
    for n, line in enumerate(lines):
        m = ITEM.match(line)
        if m:
            status = (m.group(2) or "").strip()
            cur = {"id": m.group(1), "line": n, "end": n, "status": status, "text": m.group(3),
                   "assigned": status[len("assigned:"):].strip() if status.startswith("assigned:") else "",
                   "questions": [], "hard": False, "judged": [], "confirmed": []}
            items.append(cur)
            continue
        s = SUB.match(line) if cur else None
        if not s:
            if cur and line.strip():
                cur = None
            continue
        cur["end"] = n
        body = s.group(1).strip()
        if body.startswith("Q:"):
            cur["questions"].append(body[2:].strip())
        elif re.match(r"Hard rule:\s*yes", body, re.I):
            cur["hard"] = True
        elif JUDGED.match(body):
            j = JUDGED.match(body)
            for concept, digest in PAIR.findall(j.group(2)):
                cur["judged"].append({"q": int(j.group(1) or 1), "concept": concept.rstrip(","), "hash": digest, "verdict": j.group(3), "by": j.group(4).strip(), "date": (j.group(5) or "").strip()})
        elif CONFIRMED.match(body):
            c = CONFIRMED.match(body)
            cur["confirmed"].append({"q": int(c.group(1) or 1), "concept": c.group(2), "hash": c.group(3), "by": c.group(4).strip()})
    for it in items:
        if not it["questions"]:
            ask = ASK.search(it["text"])
            if ask and not GENERIC.match(ask.group(1)):
                it["questions"].append(ask.group(1).strip())
    return lines, items


def candidates(question, concepts, idf, exclude, min_score, limit=3):
    q = set(words(question))
    total = sum(idf.get(w, 0) for w in q) or 1.0
    scored = []
    for c in concepts.values():
        if c["deprecated"] or c["path"] in exclude:
            continue
        score = sum(idf.get(w, 0) for w in q & set(c["words"])) / total
        if score >= min_score:
            scored.append((round(score, 2), c["path"]))
    return sorted(scored, reverse=True)[:limit]


def evaluate(items, concepts, min_score, limit=3):
    n = max(len(concepts), 1)
    df = {}
    for c in concepts.values():
        for w in set(c["words"]):
            df[w] = df.get(w, 0) + 1
    idf = {w: math.log(1 + n / d) for w, d in df.items()}
    report = []
    for it in items:
        gap_holders = sorted(p for p, c in concepts.items() if it["id"] in c["unknown_ids"] and not c["deprecated"])
        qs, notes = [], []
        for qi, question in enumerate(it["questions"], 1):
            current, stale = {}, []
            for j in it["judged"]:
                if j["q"] != qi:
                    continue
                c = concepts.get(j["concept"])
                if not c or c["deprecated"]:
                    stale.append(f"Q{qi}: judged concept {j['concept']} is gone or deprecated")
                elif j["hash"] != fingerprint(question, c):
                    stale.append(f"Q{qi}: {j['concept']} or the question changed since it was judged; judge again")
                else:
                    current[j["concept"]] = j
            notes += stale
            # A concept that still records this item as unknown is not an answer, however close it reads.
            exclude = set(gap_holders) | {p for p, j in current.items() if j["verdict"] == "does-not-answer"}
            answering = [p for p, j in current.items() if j["verdict"] == "answers" and p not in gap_holders]
            for p, j in current.items():
                if j["verdict"] == "answers" and p in gap_holders:
                    notes.append(f"Q{qi}: {p} was judged an answer but still cites {it['id']} as open; it cannot count until that citation is resolved")
            confirmed = [p for p in answering if any(c["q"] == qi and c["concept"] == p and c["hash"] == current[p]["hash"] for c in it["confirmed"])]
            if answering and (not it["hard"] or confirmed):
                state, by = "answered", (confirmed or answering)[0]
            elif answering:
                state, by = "to-confirm", answering[0]
            else:
                by = None
                cands = [c for c in candidates(question, concepts, idf, exclude | set(answering), min_score, limit)]
                state = "to-judge" if cands else "open"
            q = {"n": qi, "question": question, "state": state, "answered_by": by}
            if state == "to-judge":
                q["candidates"] = [{"concept": p, "score": s, "hash": fingerprint(question, concepts[p])} for s, p in cands]
            qs.append(q)
        states = [q["state"] for q in qs]
        if not qs:
            state = "needs-question"
            notes.append("no checkable question: add a `Q:` sub-bullet stating the gap")
        elif all(s == "answered" for s in states):
            state = "settled"
        elif "to-judge" in states:
            state = "to-judge"
        elif all(s in ("answered", "to-confirm") for s in states):
            state = "to-confirm"
        else:
            state = "assigned" if it["assigned"] else "open"
        if state == "settled" and gap_holders:
            notes.append(f"settled, but {it['id']} is still cited as open in {', '.join(gap_holders)}; update that text")
        if it["status"].startswith("done") and state != "settled":
            notes.append(f"marked '{it['status']}' by hand, but the check finds it {state}")
        report.append({"id": it["id"], "state": state, "assigned": it["assigned"] or None, "hard_rule": it["hard"],
                       "questions": qs, "gap_recorded_in": gap_holders, "notes": notes})
    return report


def print_report(report):
    counts = {}
    for r in report:
        counts[r["state"]] = counts.get(r["state"], 0) + 1
        extra = f" (assigned: {r['assigned']})" if r["assigned"] else ""
        print(f"{r['id']} {r['state']}{extra}{' [hard rule]' if r['hard_rule'] else ''}")
        for q in r["questions"]:
            line = f"  Q{q['n']} {q['state']}: {q['question']}"
            if q.get("answered_by"):
                line += f"  <- {q['answered_by']}"
            print(line)
            for c in q.get("candidates", []):
                print(f"     candidate {c['concept']} (lexical score {c['score']}): read it, then judge whether an agent "
                      f"reading only that concept would get this right")
        if r["gap_recorded_in"] and r["state"] != "settled":
            print(f"  gap recorded in: {', '.join(r['gap_recorded_in'])}")
        for note in r["notes"]:
            print(f"  note: {note}")
    print(", ".join(f"{v} {k}" for k, v in sorted(counts.items())) or "no follow-ups")


def find_item(items, fid):
    for it in items:
        if it["id"] == fid:
            return it
    sys.exit(f"{fid} not found")


def insert(path, lines, item, text):
    lines.insert(item["end"] + 1, f"  * {text}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    st = sub.add_parser("status")
    jd = sub.add_parser("judge")
    cf = sub.add_parser("confirm")
    asg = sub.add_parser("assign")
    ad = sub.add_parser("add")
    ad.add_argument("--anchor", required=True)
    ad.add_argument("--q", action="append", required=True)
    ad.add_argument("--why", default="an agent using the bundle found it did not cover this")
    ad.add_argument("--hard-rule", action="store_true")
    bl = sub.add_parser("baseline")
    bl.add_argument("--by", required=True)
    for s in (st, jd, cf, asg, bl, ad):
        s.add_argument("followups", type=Path)
    for s in (st, jd, cf, bl):
        s.add_argument("--bundle", type=Path, required=True)
        s.add_argument("--min-score", type=float, default=0.3, help="lexical score a concept needs to be proposed (default 0.3)")
    st.add_argument("--json", action="store_true")
    for s in (jd, cf, asg):
        s.add_argument("id")
    for s in (jd, cf):
        s.add_argument("--q", type=int, default=1)
        s.add_argument("--by", required=True)
    jd.add_argument("--concept", required=True)
    jd.add_argument("--verdict", choices=("answers", "does-not-answer"), required=True)
    asg.add_argument("--to", required=True)
    a = p.parse_args(argv)

    if a.cmd == "add":
        if not a.followups.exists():
            a.followups.write_text("# Knowledge follow-ups\n\n", encoding="utf-8")
        lines, items = parse(a.followups)
        n = max((int(it["id"][1:]) for it in items), default=0) + 1
        new = [f"* **F{n:02d}** - `{a.anchor}`. Why it matters: {' '.join(a.why.split())}. Ask: \"{' '.join(a.q[0].split())}\" Concept: none yet."]
        new += [f"  * Q: {' '.join(q.split())}" for q in a.q] + (["  * Hard rule: yes"] if a.hard_rule else [])
        while lines and not lines[-1].strip():
            lines.pop()
        a.followups.write_text("\n".join(lines + new) + "\n", encoding="utf-8")
        print(f"added F{n:02d}")
        return 0
    lines, items = parse(a.followups)
    if a.cmd == "assign":
        it = find_item(items, a.id)
        lines[it["line"]] = re.sub(r"^(\*\s+\*\*F\d+\*\*)(?:\s*\([^)]*\))?", rf"\1 (assigned: {a.to})", lines[it["line"]], count=1)
        a.followups.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return 0
    concepts = load_concepts(a.bundle)
    if a.cmd == "baseline":
        added = 0
        for it in reversed(items):   # bottom up, so earlier line numbers stay valid
            r = evaluate([it], concepts, a.min_score / 2, limit=None)[0]   # a margin, so adding concepts (which shifts scores) does not resurface these
            new = [f"Judged Q{q['n']}: " + ", ".join(f"{c['concept']} @{c['hash']}" for c in q["candidates"]) + f" does-not-answer ({a.by}, {today()})"
                   for q in r["questions"] if q.get("candidates")]
            for text in reversed(new):
                lines.insert(it["end"] + 1, f"  * {text}")
            added += sum(len(q.get("candidates", [])) for q in r["questions"])
        a.followups.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"recorded {added} does-not-answer judgement(s)")
        return 0
    if a.cmd == "status":
        report = evaluate(items, concepts, a.min_score)
        print(json.dumps(report, indent=2)) if a.json else print_report(report)
        return 0
    it = find_item(items, a.id)
    if not 1 <= a.q <= len(it["questions"]):
        sys.exit(f"{a.id} has no question Q{a.q}")
    question = it["questions"][a.q - 1]
    if a.cmd == "judge":
        rel = a.concept.removeprefix(str(a.bundle).rstrip("/") + "/")
        c = concepts.get(rel)
        if not c:
            sys.exit(f"{rel}: not a concept in {a.bundle}")
        if a.verdict == "answers" and a.id in c["unknown_ids"]:
            sys.exit(f"{rel} still cites {a.id} as open, so it records the gap; update that line first")
        insert(a.followups, lines, it, f"Judged Q{a.q}: {rel} @{fingerprint(question, c)} {a.verdict} ({a.by}, {today()})")
        return 0
    if not a.by.startswith("human:"):
        sys.exit("confirm --by must name a person as human:<id>")
    report = evaluate([it], concepts, a.min_score)[0]
    q = report["questions"][a.q - 1]
    if q["state"] not in ("to-confirm", "answered") or not q["answered_by"]:
        sys.exit(f"{a.id} Q{a.q} is {q['state']}: nothing judged as an answer to confirm")
    insert(a.followups, lines, it, f"Confirmed Q{a.q}: {q['answered_by']} @{fingerprint(question, concepts[q['answered_by']])} ({a.by}, {today()})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
