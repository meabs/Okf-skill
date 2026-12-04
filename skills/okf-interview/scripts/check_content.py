#!/usr/bin/env python3
"""Mechanical content checks for interview-derived OKF concepts (complements validate.py and check_links.py).

Errors (exit 1):
  - leftover scaffold placeholders or TODO/TBD/FIXME markers;
  - a footnote reference with no definition;
  - raw interview dialogue lines (Q:/A: style) in a concept body;
  - with --log FILE: a follow-up/review ID cited in a concept (F01, R01, K03, ...) that is not in the log;
  - with --log FILE: a follow-up's question (a `Q:` line or the quoted Ask) copied into a concept: questions carry who
    asked and how they phrased it and stay in the follow-ups file; a concept states the gap and cites the ID;
  - a generated.at that is in the future or not an RFC 3339 time (it must be the real time of the change, or
    check_anchors.py misses code that moved after it);
  - a concept that cites no source (no footnote reference): a claim nobody can trace is a follow-up, not a rule;
  - a stale_after that does not parse (OKF never treats it as fresh);
  - a human verification that still looks current (not older than generated.at) although the title or body changed
    since it was recorded with verify.py (x-okf-interview-verified-digest): the person never read this text.
Warnings (printed, exit 0), each a prompt to cut or move text:
  - a sentence that looks like a description of what code does (the agent can read the code);
  - a concept body longer than --max-words (default 300) words;
  - a concept with no reason in it (no **Why:** and no because/so that/to avoid ...), except type Known Unknown;
  - interview-gap commentary outside an 'Unknown:' or 'Limit:' paragraph;
  - a footnote definition that is never cited;
  - a concept past its stale_after date (check it again against its source; stale means "check", not "false");
  - a human verification recorded without verify.py's digest, so a later edit could not be detected;
  - with --log FILE: an Unknown: paragraph that cites no follow-up ID (followups.py can then never tell when the gap
    is answered), or a follow-up ID cited outside an Unknown: paragraph.
Passing does not show the content is true, useful or complete.  Standard library only.
Usage: python3 -I check_content.py <bundle-root> [--log knowledge-followups.md] [--max-words 300]
"""
import datetime
import hashlib
import re
import sys
from pathlib import Path

PLACEHOLDER = re.compile(r"<Lead with|<The reason|<Anchors and|<What to do|<What nobody|<Interview topic|<Code evidence|<Specific decision|\bTODO\b|\bTBD\b|\bFIXME\b")
DIALOGUE = re.compile(r"^\s*(?:Q\d*|A\d*|Engineer|Interviewer)\s*[:)]", re.M)
GAP = re.compile(r"not established|was not supplied|were not supplied|to be confirmed|needs? clarification|unanswered|open question|not yet known|unconfirmed|not provided|unknown from", re.I)
ITEM = re.compile(r"(?:review|follow-ups?|followups?)(?: items?)?\s+([A-Z]\d{2,3}(?:\s*(?:,|and)\s*[A-Z]\d{2,3})*)", re.I)
ID = re.compile(r"[A-Z]\d{2,3}")
# "`symbol` sets/returns/calls ..." or "The function/method/class ... returns ..." : narration of code behaviour.
CODE_VERB = r"(?:sets|returns|calls|passes|raises|catches|imports|defines|creates|posts|sends|parses|reads|writes|wraps|strips|loops|iterates|instantiates|initiali[sz]es|invokes|checks whether|is called)"
RESTATE = re.compile(r"`[^`]+`(?:\s+\w+){0,3}\s+" + CODE_VERB + r"\b|\b(?:the|this) (?:function|method|class|module|handler|constructor)\b[^.]{0,80}\b" + CODE_VERB + r"\b", re.I)
REASON = re.compile(r"\*\*Why:?\*\*|\bbecause\b|\bso that\b|\bto avoid\b|\bto prevent\b|\botherwise\b|\bafter (?:the|an?) \w+ (?:incident|outage)\b|\brequire[sd]?\b|\bcontract\b|\bagreed\b|\bdeliberate(?:ly)?\b|\bintentional(?:ly)?\b", re.I)
RULE = re.compile(r"\b(?:never|must|do not|don't|only|always|avoid|keep|treat|use|ask|check|nobody knows)\b", re.I)


def norm(text):
    return " ".join(re.sub(r"[`*_\"'\u201c\u201d]", "", text).lower().split())


UNKNOWN_PARA = re.compile(r"(?ms)^\*\*Unknown:?\*\*.*?(?=\n\s*\n|\Z)")


def text_digest(raw, b):
    """Same as verify.py: hash of the title and the body, ignoring trailing whitespace on lines."""
    m = re.search(r"(?m)^title:[ \t]*(.+)$", raw.split("\n---", 1)[0])
    t = m.group(1).strip() if m else ""
    t = t[1:-1] if len(t) > 1 and t[0] == t[-1] and t[0] in "'\"" else t
    text = "\n".join(line.rstrip() for line in b.strip().splitlines())
    return hashlib.sha256(f"{t}\0{text}".encode()).hexdigest()[:16]


def body(text):
    return re.sub(r"\A---\n.*?\n---\n", "", text, count=1, flags=re.S)


def sentences(text):
    text = re.sub(r"(?m)^\[\^[^\]]+\]:.*$", "", text)          # footnote definitions
    text = re.sub(r"\[\^[^\]]+\]", "", text)                    # footnote references
    text = re.sub(r"(?m)^\s*\*\*(?:Applies to|Anchors?):?\*\*.*$", "", text)  # anchor lines may name code freely
    for s in re.split(r"(?<=[.!?])\s+|\n\s*\n", text):
        s = s.strip()
        if s:
            yield s


def generated_at(raw):
    fm = raw.split("\n---", 1)[0]
    m = re.search(r"(?m)^\s+at:\s*['\"]?([^'\"\n]+)", fm.split("generated:", 1)[1]) if "generated:" in fm else None
    if not m:
        m = re.search(r"generated:\s*\{[^}]*\bat:\s*['\"]?([^'\",}]+)", fm)
    return m.group(1).strip() if m else None


def parse_time(value):
    try:
        t = datetime.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)


def main(root, log, max_words):
    now = datetime.datetime.now(datetime.timezone.utc)
    errs, warns = [], []
    log_text = log.read_text(encoding="utf-8") if log else ""
    ids = set(ID.findall(log_text)) if log else None
    questions = [q.strip() for q in re.findall(r'(?m)^\s+\*\s+Q:\s*(.+)$', log_text) + re.findall(r'Ask[^:"\n]{0,40}:\s*"([^"]+)"', log_text)]
    questions = [norm(q) for q in questions if len(q) >= 40]
    for md in sorted(root.rglob("*.md")):
        if md.name in ("index.md", "log.md") or any(p.startswith(".") for p in md.relative_to(root).parts):
            continue
        rel = md.relative_to(root)
        raw = md.read_text(encoding="utf-8")
        if not raw.startswith("---\n"):
            continue
        b = body(raw)
        at = generated_at(raw)
        if at is not None:
            t = parse_time(at)
            if t is None:
                errs.append(f"{rel}: generated.at {at!r} is not an RFC 3339 time")
            elif t > now + datetime.timedelta(minutes=10):
                errs.append(f"{rel}: generated.at {at} is in the future; set it to the real time of the change (date -u +%Y-%m-%dT%H:%M:%SZ)")
        fm = raw.split("\n---", 1)[0]
        st = re.search(r"(?m)^stale_after:[ \t]*['\"]?([^'\"\n]*)", fm)
        if st and st.group(1).strip() not in ("", "null", "~"):
            t = parse_time(st.group(1).strip())
            if t is None:
                errs.append(f"{rel}: stale_after {st.group(1).strip()!r} is not an RFC 3339 time or date; OKF treats it as stale")
            elif t <= now:
                warns.append(f"{rel}: stale since {st.group(1).strip()}; check it again against its source, then update the text or move stale_after")
        gen = parse_time(at) if at else None
        human = [parse_time(v) for v in re.findall(r"by:\s*['\"]?human:[^,'\"}\n]+['\"]?\s*,\s*at:\s*['\"]?([^'\"}\n,]+)", fm)]
        current = [t for t in human if t and (gen is None or t >= gen)]
        dg = re.search(r"(?m)^x-okf-interview-verified-digest:[ \t]*(\S+)", fm)
        if current and dg and dg.group(1).strip("'\"") != text_digest(raw, b):
            errs.append(f"{rel}: text changed after its human verification, but generated.at was not moved; the person never read this text "
                        "(set generated.at to now and tell the user earlier verifications no longer count, or restore the text)")
        elif current and not dg:
            warns.append(f"{rel}: human verification has no x-okf-interview-verified-digest; record it with verify.py so a later edit is caught")
        prose = re.sub(r"```.*?```", "", b, flags=re.S)
        if PLACEHOLDER.search(prose):
            errs.append(f"{rel}: placeholder or TODO marker left in body")
        refs = set(re.findall(r"\[\^([^\]]+)\](?!:)", prose))
        if not refs:
            errs.append(f"{rel}: cites no source; every rule needs one (interview, incident, PR, code or document), "
                        "so write it as a follow-up question instead until someone can say where it comes from")
        defs = set(re.findall(r"^\[\^([^\]]+)\]:\s*\S", prose, flags=re.M))
        for r in sorted(refs - defs):
            errs.append(f"{rel}: footnote [^{r}] is used but not defined")
        for r in sorted(defs - refs):
            warns.append(f"{rel}: footnote [^{r}] is defined but never cited (remove it and its source, or cite it)")
        if DIALOGUE.search(prose):
            errs.append(f"{rel}: raw interview dialogue in concept body (keep it outside the bundle)")
        if ids is not None:
            for m in ITEM.finditer(prose):
                for i in ID.findall(m.group(1).upper()):
                    if i not in ids:
                        errs.append(f"{rel}: cites follow-up {i}, not found in {log.name}")
        if ids is not None:
            flat = norm(prose)
            for q in questions:
                if q in flat:
                    errs.append(f"{rel}: copies a follow-up question (\"{q[:60]}...\"); keep questions in {log.name} and cite the ID in the Unknown: line")
            unknowns = UNKNOWN_PARA.findall(prose)
            for u in unknowns:
                if not ITEM.search(u):
                    warns.append(f"{rel}: Unknown: line cites no follow-up ID; log the question in {log.name} and end the line with (follow-up Fnn)")
            outside = UNKNOWN_PARA.sub("", prose)
            for m in ITEM.finditer(outside):
                warns.append(f"{rel}: follow-up {m.group(1)} cited outside the Unknown: line; move the gap there, so the item can settle when it is answered")
        words = len(re.findall(r"\w+", re.sub(r"(?m)^\[\^[^\]]+\]:.*$", "", prose)))
        if words > max_words:
            warns.append(f"{rel}: {words} words; concepts over {max_words} usually hold two rules or describe code (split or cut)")
        known_unknown = re.search(r"(?m)^type:\s*['\"]?Known Unknown", raw) is not None
        if not known_unknown and not REASON.search(prose):
            warns.append(f"{rel}: no reason given (add **Why:**); a rule without its reason cannot be applied to a case it did not foresee")
        for s in sentences(prose):
            if RESTATE.search(s) and not (REASON.search(s) or RULE.search(s)):
                short = (s[:110] + "...") if len(s) > 110 else s
                warns.append(f"{rel}: looks like a description of code, which the agent can read: \"{short}\" (cut it, or say why it matters)")
        scan = re.sub(r"(?m)^(?:\*\*)?(?:Limit|Unknown):.*(?:\n(?!\n).*)*", "", prose)  # sanctioned place for gaps
        scan = re.sub(r"`[^`]*`|\"[^\"]*\"|\u201c[^\u201d]*\u201d", "", scan)       # quoted examples are not commentary
        for m in GAP.finditer(scan):
            warns.append(f"{rel}: interview-gap commentary: \"{m.group(0)}\" (put the gap in one 'Unknown:' line and the question in the follow-ups file)")
    for w in warns:
        print("warning:", w)
    for e in errs:
        print("error:", e)
    print(f"{len(errs)} error(s), {len(warns)} warning(s)")
    return 1 if errs else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    log, max_words = None, 300
    if "--log" in a:
        i = a.index("--log")
        log = Path(a[i + 1]); del a[i:i + 2]
    if "--max-words" in a:
        i = a.index("--max-words")
        max_words = int(a[i + 1]); del a[i:i + 2]
    if len(a) != 1 or not Path(a[0]).is_dir() or (log and not log.is_file()):
        sys.exit("usage: check_content.py <bundle-root> [--log knowledge-followups.md] [--max-words 300]")
    sys.exit(main(Path(a[0]), log, max_words))
