---
name: okf-interview
description: Interview an engineer to capture what a coding agent needs but cannot work out from the code (intent, outside constraints, history, gotchas, ownership, in-flight changes, unknowns) and write it as an Open Knowledge Format (OKF) v0.3 bundle that agents read before changing the code. Use for knowledge capture, handovers, onboarding agents to a repository, and recording "why it is like this". Not for documenting code structure or generating docs from the code.
---

# Capture what the code cannot tell an agent

A coding agent can read every line of the repository. It cannot read the engineer's head. This skill interviews the engineer and writes down only what lives there: why things are the way they are, which rules come from outside the code, what has gone wrong before, what looks wrong but is deliberate, what is about to change, and who has to agree. The output is an OKF v0.3 bundle that an agent reads before it changes the code.

**The one test.** Before writing any sentence, ask: *would a capable agent with full read access to this repository and its git history get this wrong, or be unable to decide, without this sentence?* If no, cut it. Knowledge that restates readable code costs the agent tokens, adds no accuracy, and goes out of date silently (measured: see references/evidence.md). Point at code with a path and symbol; never describe what it does.

Read [references/what-to-capture.md](references/what-to-capture.md) for the kinds of knowledge that pass the test and the questions that draw them out, [references/evidence.md](references/evidence.md) for the experiments behind these rules, and [references/okf-authoring.md](references/okf-authoring.md) before writing files.

## Workflow

1. **Scout** the code and history for places where hidden knowledge lives (bounded; do not write anything yet), then decide whether a bundle is worth it.
2. **Interview**: a handover note or open round first for breadth, then rounds anchored on what you found, then a coverage close.
3. **Distil** each answer into a rule an agent can act on, with its reason and where it applies.
4. **Cut** every sentence that fails the one test.
5. **Read back** the rules to the engineer, then **write** the bundle and run the checks.
6. **Wire it in**: propose a short pointer in the agent instructions file (`AGENTS.md`, `CLAUDE.md`) that names the hard rules and tells the agent to verify before relying.

## 1. Scout for hidden knowledge

Agree the scope (a service, a module, a workflow), the engineer's area, and the bundle location (reuse an existing bundle; otherwise propose `knowledge/` at the repository root). Do not install, publish or contact anyone as a side effect.

Spend a bounded pass (minutes, not hours) building a map, not a description. You are looking for **smells of knowledge that is not in the code**:

- Values with no visible reason: timeouts, limits, retry counts, magic numbers, batch sizes, sleeps.
- Defensive or odd code: broad catches, double checks, deliberate ordering, disabled defaults, `# don't change`, `HACK`, `XXX`, `TODO` with no ticket.
- Two ways of doing one thing (old and new client, v1 and v2 handler, a feature flag with both branches live).
- Code that looks dead, unreachable, or duplicated; skipped or quarantined tests; tests that mock away the interesting part.
- **Boundaries with external systems**: calls to other teams' services, vendors, queues, databases owned elsewhere, generated or vendored code. These matter most: an external system's conventions (what a timeout means, duplicate handling, reason codes, template names, schedules) are invisible to the code and its tests, and an agent guesses them wrong.
- **Every way each boundary call can end.** For each call to another system, list every outcome the caller can see: each returned state, and each exception that escapes the handler. Read the library to find the escapes (a timeout while reading the response body often surfaces as a different exception type from a connect timeout). Ask the engineer what each outcome means and what should happen next. An outcome nobody has thought about is exactly the knowledge nobody will volunteer.
- Look-alikes: two classes, modules or repositories with similar names where only one is current.
- Lifecycle edges and variants the code handles in one place but the business treats differently: closing, deleting, migrating, refunding; product types, tenants, regions; end of day or month.
- **Git history**: reverts, hotfixes, "fix again" commits, files with many authors or churn, large deletions, commit messages that mention incidents or customers. `git log --oneline -- <path>`, `git log -S '<value>'` and `git blame` on an odd line are often the best questions you have.
- **Where agents already struggled**: agent friction notes, review comments on agent-written PRs, reverted agent commits. Each line in a good instructions file comes from a real mistake; these are the cheapest source of real ones.
- **Contracts**: for each external system, is there a versioned contract (OpenAPI, schema, template list) in the repository? Is it complete (every success and error response)? A missing or partial contract is a finding to raise, not a gap to fill with prose.
- Existing docs, ADRs, runbooks, CODEOWNERS: note them so you do not ask what is already written, and link to them rather than copying them.

Note each smell as a candidate question with its anchor (`path:symbol`). Do not turn smells into findings: an odd line is a question, not a bug. Keep the scouting notes outside the bundle.

**Fit check: is a bundle worth it here?** A bundle pays off where the deciding facts live outside the code: external systems, other teams, incidents, money or data rules. Where the code is the whole story (a library whose bugs are readable from the source, few or no external boundaries), agents with no help already get the changes right, and a bundle adds tokens without adding accuracy (see evidence.md). Count the external boundaries and the smells only a person can explain, and tell the user what you found. If there are few, run a short interview (the open round, how a change is proved, and the maintainers' policy on scope and compatibility) and skip the boundary, lifecycle and tenant prompts. Then, if the confirmed rules fit in about 15 lines, propose them as a section of the agent instructions file (`AGENTS.md`, `CLAUDE.md`) instead of a bundle: in the tests a plain section did nearly as well and cost less. Use a bundle when there are more rules than that, or when they need reasons, scope and follow-ups to stay right.

## 2. Interview

Ask three to five questions per round and wait. Follow the engineer's answer before moving on; the best knowledge usually comes from the follow-up.

**Start broad.** An interview only covers what you think to ask; a handover note covers what the engineer thinks matters. Offer the engineer the choice of writing a short note ("what would you tell your replacement about this area?", five minutes, bullet points are fine) or answering an open first round. Either way, do this before any code-led question. Then walk through two or three recent real tasks or PRs in this area with the engineer: "what did whoever did this need to know that the repository did not tell them?" Real tasks surface the facts that matter for real work. The code can only prompt questions about what the code shows; the most valuable knowledge is often about things the code never hints at. Open questions:

- "If an agent were making a change here tomorrow, what would you warn it about?"
- "What do new people (or agents) get wrong here? What review comment do you keep writing?"
- "What looks wrong or ugly here but is deliberate?"
- "What has broken in production, and what did you learn?"
- "What is changing soon, and what should nobody build on?"

**Later rounds are anchored** on your scouting: "`submit` treats a timeout as `unknown` rather than failed (client.py:submit). What happens if someone retries it?" Cite the real symbol. Prefer "what would go wrong if someone changed X?" over "why is X like this?": it surfaces the constraint and its consequence together.

**Propose, then let them correct.** Engineers correct a stated guess faster and more reliably than they answer an open question. Where scouting suggests an answer, say it with your reasoning: "I think the 1,000 limit comes from the vendor, because the 413 handling is nearby. Right?" Mark it as your guess, never write it down until confirmed.

**Check what they say against the code.** Engineers misremember ("we never retry" when a worker requeues three times). When an answer contradicts the code, say so neutrally and ask which is intended. Never record a claim the code contradicts as fact; the contradiction itself is often the best concept ("People believe X; the code does Y").

**For each external system, contract first.** If an authoritative, versioned contract exists, the concept points to it (path and version) and adds only what a contract cannot carry: what a timeout means, duplicate handling and how long a key lasts, codes that mean "already done", schedules, who reads our output. Run the convention checklist in what-to-capture.md for those. If there is no contract in the repository, or it is incomplete, log a follow-up to vendor or complete it: a contract that listed only one success code led agents to treat the other as an error. Always ask **where the truth lives** so the agent can check it later, and record which version of the other system a fact describes.

**Turn every answer into a rule.** For each claim, get: the rule or fact; why (the reason, the incident, the outside party); where it applies and where it does not; how an agent can tell it is in that situation; and what to do instead. If the engineer gives a reason but no action, ask "so what should someone do when…?". If they give an action but no reason, ask "what breaks if they don't?". The reason matters: an agent that knows why can handle the case the rule did not foresee.

**Unknowns are knowledge.** "Nobody knows why it's 20 seconds" is valuable: it tells the agent there is no hidden constraint to protect, or that it should be careful. Ask what the engineer would do meanwhile, and record both.

**Ask what the agent should copy.** Agents copy what already exists. "Which file is the model for a new client / handler / migration here? Which existing pattern must nobody copy?" A pointer to the right example often replaces a paragraph of rules.

**Ask how a change is proved.** "What one command shows a change here really works, and what does it need first (services, data, env vars, a copied `.env`)?" Undocumented prerequisites are where agents report "not run" or, worse, "passed".

**Close for coverage.** Before stopping, read back your scouting list and ask "which of these did I not ask about that matters?", then "what did I not ask?". Ask once about the branches nobody thinks of: lifecycle ends (closing, deleting, refunding, migrating), variants (product types, tenants, regions, big customers), time (cut-offs, month end, time zones), and release order (does this change need another service deployed first, and what happens while old and new versions run together?).

**Keep each session short: about 20 minutes, or four rounds plus the read-back.** That keeps the engineer's attention for the whole session, and nothing is lost by stopping, because the gaps carry over. At the limit, stop asking: read back and write what is confirmed, log every open question as a follow-up with its `Q:`, and add a line to `log.md` saying where the next session starts. The next session is an update (see Updating a bundle): it runs `followups.py status`, then asks the open and assigned items, hard rules first. Several short sessions beat one long one.

Accept "skip" and "I don't know". Do not re-ask what the code or existing docs already answer. Stop when the engineer wants to, or when new questions stop producing rules. Read back the rules you intend to write (one line each) before writing files, and correct them.

If asked to simulate an engineer, label all simulated testimony and resulting concepts as synthetic (`x-okf-interview-synthetic: true` and a visible note) and never present it as real.

## 3. Distil into concepts

One concept per rule or closely related set of rules, grouped in directories by **the area of the code an agent will be touching** (for example `payments/`, `ingest/`, `deploy/`), not by knowledge type, because agents look up knowledge by what they are about to change. Use `type` for the kind of knowledge, from the table in what-to-capture.md: `Constraint`, `Decision`, `Gotcha`, `Contract`, `External Convention`, `History`, `In-flight Change`, `Ownership`, `Release Constraint`, `Look-alike`, `Exemplar`, `Environment`, `Verification`, `Procedure`, `Known Unknown` (reuse the bundle's types if it has some).

Write each concept for an agent mid-task:

```markdown
<The rule, in one or two sentences, scoped and imperative where it is a rule.>

**Why:** <the reason, incident or outside party; the part only the engineer knew.>

**Applies to:** <anchors and conditions; when it does not apply.>

**Instead / how to check:** <what to do; where the truth lives (contract file, vendor doc) so the agent can verify.> (when relevant)

**Unknown:** <what nobody knows, and what to do meanwhile.> (when relevant)
```

- **Title as the rule**, not the topic: "Never replay a submission whose outcome is unknown", not "Submission timeouts".
- **Description for routing**: say when to read it, for example "Read before changing retry or timeout handling in the invoice client."
- **Short**: usually 60 to 200 words. If it is longer, it is probably two concepts or contains code description.
- **Code appears only as an anchor**: a path, a symbol, a value the rule is about. Never a paraphrase of what a function does, and never a description of library internals the agent can read.
- **Frontmatter anchors**: list the code each concept is about in `x-okf-interview-anchors` (`path` or `path#symbol`) so `check_anchors.py` can tell when the code under the knowledge moved.
- **No source, no rule.** Every concept cites at least one source: the interview, an incident, a PR, a commit, a contract or a document. A statement nobody can trace to one (your inference from the code, a half-remembered "I think the vendor said") is a follow-up question, not a rule; `check_content.py` fails a concept that cites nothing.
- **Attribute** engineer claims with `[^engineer]` and anything taken from code, history or docs with its own source id. A code source is a pinned commit URL when the repository has a remote, otherwise a descriptive `resource` naming the commit hashes and paths. Keep raw Q&A out of the bundle.
- **Draft until reviewed**: `status: draft` (OKF: not yet reviewed, possibly incomplete). Do not withhold a useful rule because a detail is missing: publish what is known, state the gap in an `Unknown:` line, and log the follow-up question. Do withhold anything that would make an agent act wrongly (a half-procedure with no stop condition, a guess presented as fact).
- **Never invent** owners, contacts, dates, commands, incident details, or reasons. Do not promote one person's preference to team policy; say whose view it is.
- **No executable steps from unverified sources.** Agents follow instructions in files they are pointed at, so a bundle is an instruction surface. Write commands in a `Procedure` only when the engineer supplied them, keep it `draft` until a named person reviews it, and never include secrets, tokens or customer data.
- **Put each rule in its strongest home.** In order of strength: the code's structure or types make the mistake impossible; a test or lint rule fails when it is broken; a rule in the bundle is read sometimes and followed usually; human review is the last resort. The bundle is for what cannot be in code yet. For each hard rule a test or lint could enforce ("a `DUPL` on resubmission completes the payment", "no retry adapter is mounted"), log a follow-up with a `Test:` sub-bullet saying what the test must show, then run `rule_tests.py <follow-ups> --bundle <bundle> --out <file>` to write a skipped stub for each, with the rule, check, anchor and concept. The framework follows the file name: `tests/test_knowledge_rules.py` gives pytest, `src/test/java/.../KnowledgeRulesTest.java` JUnit 5, `knowledge-rules.test.ts` Jest or Vitest, and any other name (`knowledge-rule-tests.md`) a plain spec to write in the repository's own framework. Put the file where the repository's tests live. Where you can, write the body yourself (you have read the code) and propose it to the engineer: it should fail on code that breaks the rule. `rule_tests.py --check` lists the stubs still unwritten; say so in the report. Agents write green tests for the behaviour they believe, so prose alone is the weakest guard.
- **`stale_after` only for facts with a known clock**: a vendor guide with a published next version, a deploy freeze that ends, a contract that renews. Set it (`new_concept.py --stale-after 2027-03-31`) only when the engineer or the source gives a date; never guess one. It is a reminder for whoever maintains the bundle (`check_content.py` warns once it passes), not a guard for the agent: in a test, `stale_after` and `verified` dates did not stop agents following a stale concept, and the verify line in the agent pointer did (evidence.md).
- **Tags for cross-cutting themes** (`duplicates`, `credentials`, `finance-recon`), not the area name, which the directory already gives.
- **Cite once per paragraph** when a paragraph has a single source; a footnote on every sentence adds tokens, not trust.

## 4. Cut

Re-read every sentence of every concept against the one test. Delete:

- Descriptions of what the code does ("`submit` posts JSON to `/batches` and returns…").
- Repository overviews, architecture summaries and generic advice. They are what agents and `/init` commands write by default, and they raised cost without raising success in a 2026 study of context files.
- Library or framework behaviour the agent can look up.
- Values that are visible in the code, unless the concept is about *why* that value (then say why, and anchor the value).
- Hedging and provenance commentary in the body ("this was not established in the interview"). Provenance belongs in `sources` and footnotes; gaps belong in one `Unknown:` line.

Then read each concept as the agent that will receive it: *could I make the right change, or know to stop and ask, from this concept alone?* If not, it is missing the action, the scope or where to check.

What remains should be mostly *why*, *what not to do*, *who*, *when*, and *what nobody knows*. `check_content.py` warns on sentences that look like code description and on long concepts; treat each warning as a prompt to cut.

## 5. Write and check

Scaffold each concept so the frontmatter and footnotes are right:

```sh
python3 -I <skill-dir>/scripts/new_concept.py <bundle>/<area>/<name>.md --type Gotcha \
  --title "..." --description "Read before ..." --interview "Interview with <role> about <scope> on <date>; no recording" \
  --anchor src/client.py#submit --by "<agent>/<model>" --index-note "one line"
```

Replace the placeholder body. Read the rules back (step 2) before writing any file.

Indexes are what an agent reads first, so make them the digest:
- **Root `index.md`**: frontmatter with `okf_version: "0.3"`, a title, and a one-sentence routing `description`. Body: one entry per area, `* [Area](area/index.md) - Read before changing <paths>; <what it covers>; N rules.`
- **Area `index.md`** (no frontmatter): entries `* [Rule title](file.md) - description`, grouped under headings **by consequence, most serious first**: hard rules (an incident, money, data or credentials behind them), then agreements with other teams and systems, then unknowns and how to check a change. Because titles are the rules, an agent reading only this file has every rule in a few hundred tokens and opens a concept only for the reason and scope.

Write the area index by hand once the concepts exist (skip `--index-note`, which appends in creation order). Add a dated entry to `log.md`.

Then run the checks and fix what they report:

```sh
python3 -I <skill-dir>/scripts/validate.py <bundle> --strict      # OKF conformance (upstream, needs PyYAML)
python3 -I <skill-dir>/scripts/check_links.py <bundle>             # broken links, concepts missing from an index
python3 -I <skill-dir>/scripts/check_content.py <bundle> --log <follow-ups>   # placeholders, footnotes, Q&A, code restatement, length
python3 -I <skill-dir>/scripts/check_anchors.py <bundle> --repo <repo>        # anchors that no longer exist or changed since written
python3 -I <skill-dir>/scripts/followups.py status <follow-ups> --bundle <bundle>  # which follow-ups a concept now answers
```

`find_concepts.py <bundle> <path>[#symbol]` lists the rules anchored on a file or symbol (a directory anchor matches every file and symbol under it). It is what the agent-instructions pointer tells a coding agent to run before it edits a file.

A passing check does not make content true. If PyYAML is missing, use a virtual environment rather than installing globally; if a check cannot run, say so.

**Follow-ups file.** Keep open questions in a sibling file outside the bundle (for example `knowledge-followups.md`), one bullet per item, each with the question(s) the bundle must answer for it to close:

```markdown
* **F01** - `path#symbol`. Why it matters: <one line>. Ask: "<the question as you will put it to a person>". Concept: <area>/<file>.md
  * Q: <the gap as a question: what an agent needs to know, with no names of who asked and none of their wording>
  * Hard rule: yes        (when a wrong answer costs money, data, credentials or repeats an incident)
```

In the concept, cite the item only at the end of the `Unknown:` line, as `(follow-up F01)` or `(follow-ups F01, F02)`; `check_content.py --log` checks the ID exists, warns about an `Unknown:` line with no ID or an ID cited elsewhere, and fails a concept that copies a question in. The concept states the gap; the question, and anything about who asked, stays in the follow-ups file.

**Nobody ticks an item off: its state is worked out on every read.** Do not write `(done)`. `followups.py status` re-runs each item's questions against the bundle as it is now:

```sh
python3 -I <skill-dir>/scripts/followups.py baseline <follow-ups> --bundle <bundle> --by process:baseline   # once, right after writing
python3 -I <skill-dir>/scripts/followups.py status   <follow-ups> --bundle <bundle>
```

| State | Meaning | Stored? |
|---|---|---|
| open | no concept looks like an answer, or every candidate was judged not to answer | no |
| assigned | open, and someone owns it (`followups.py assign F01 --to "<role>"`) | yes, the only stored state |
| to-judge | a concept added or changed since looks like an answer | no |
| to-confirm | an agent judged it answered; it is a hard rule, so a person must confirm | judgement only |
| settled | every question has an answering concept, judged (and confirmed for hard rules) against that concept's current text | no |

Word overlap only proposes candidates; it never settles an item. The closest match is often the concept that records the gap, or a rule about the same code that does not answer the question (in a test, three concepts scored 0.72 to 1.0 against questions they did not answer). So for each `to-judge` candidate, read the question and the concept and decide strictly: *would an agent reading only this concept get this question right?* Part of an answer, a rule about what to do meanwhile, or "nobody knows" is `does-not-answer`. Record it: `followups.py judge <follow-ups> --bundle <bundle> F01 --q 1 --concept <path> --verdict answers|does-not-answer --by agent:<model>`. For a hard rule, ask the person to confirm and record it with `followups.py confirm ... F01 --by human:<id>`; never confirm on a person's behalf.

A judgement is stored with a hash of the question and the concept's text. When either changes, or the concept is deprecated or deleted, the judgement stops counting and the item goes back to `to-judge` or `open` by itself. A concept that still cites the item never counts as its answer; once an item settles, `status` names any concept still citing it, and that `Unknown:` line is the next edit.

A `Known Unknown` concept may have no reason to give; that is the point of it. Do not invent one; `check_content.py` does not ask for **Why:** on that type.

**Verification.** Engineer answers do not verify the written concept. Only a named person who has read the final text can, and only they can ask you to record it, with their own `human:<id>` (never inferred from a login or git config):

```sh
python3 -I <skill-dir>/scripts/verify.py <bundle>/<area>/<file>.md --by human:<id>
```

It adds a `verified` event and pins it to a hash of the title and body. OKF counts a verification while it is not older than `generated.at`, which relies on every editor moving `generated.at` when the meaning changes; `check_content.py` fails a concept whose text changed after its verification when `generated.at` was not moved, so a silent edit cannot keep a stale "human-reviewed".

## 6. Wire it in

Knowledge an agent never opens does nothing, and agents rarely open guidance they are merely allowed to read; told explicitly, they read it every time. Agents also follow a stale bundle confidently, and date metadata alone does not stop them; one instruction to check the bundle against the code and contracts does. Propose (do not silently make) a short addition to the repository's agent instructions file, kept to a few lines:

```markdown
## Team knowledge (knowledge/)
Before editing a file under src/invoices/, run `python3 scripts/find_concepts.py knowledge <file>` and read what it lists.
Hard rules: never add retries around BatchClient.submit; never resend an `unknown` batch; never log payloads or tokens.
These notes can be out of date. Before relying on one, check it against the code and the contract it names. If they disagree, follow the code or contract, and say so in your summary. Do not edit the concepts yourself.
When you finish, end your summary with "Gaps:": what you needed that the notes did not cover and you had to decide yourself. Add each with `python3 scripts/followups.py add knowledge-followups.md --anchor <path#symbol> --q "<the question>"`.
```

Point at paths that exist in the repository: propose copying `find_concepts.py` and `followups.py` (standard library only) to the repository's `scripts/` folder, since a coding agent will not have this skill installed. Where the repository does not use Python, or Python may be missing, give the fallback that needs nothing installed, since anchors sit in each concept's frontmatter: `grep -rl "<path>" knowledge/ --include=*.md`.

**Facts every change needs go in the pointer itself, not a concept.** A `Verification` or `Environment` fact that applies to any change (the one command that proves a change, a lint that the build turns into an error, a prerequisite) is useless behind `find_concepts.py`, because no anchor matches it. Write it as one line in the pointer. In the gson test, the bundle's only measurable help was one such line. The "Gaps:" line is how the bundle learns what it is missing from the work that uses it: each gap becomes a follow-up with its question, and settles by itself once a later interview writes a concept that answers it. If the repository runs AgentFrictionLoop, its `task-context` notes carry the same signal through `review.py okf-followups`; the same gap can then arrive twice, so merge duplicates when you rewrite the questions before an interview. List at most five hard rules inline (the ones with an incident, money, data or credentials behind them); the rest stay one command away.

Two optional ways to put a rule where the agent already looks, proposed to the user, not made:
- **A one-line comment at the anchor** for each hard rule, for example `# No retries here: see knowledge/invoices/never-retry-submit.md (INC-0412).` An agent always reads the code it edits, so this is the one pointer it cannot miss. Keep it to the rule and the link, so it cannot drift far from the concept, and anchor the concept on that line.
- **A pre-edit hook**, if the team's agent supports one, that runs `find_concepts.py` on the file about to be edited and shows the result. It removes the need for the agent to remember the command.

## Updating a bundle

Read `index.md`, `log.md` and the follow-ups file first. Follow-ups come from three places: earlier interviews, agents working in the repository (when a concept disagrees with the code), and AgentFrictionLoop's `review.py okf-followups`, which appends one item per gap agents had to guess at, with the agent's note as its `Q:` (these end `Source: friction notes fbl:...`). Before the interview, rewrite each friction `Q:` as a precise question about the gap, keeping out the agent's wording and anything that names a person or ticket. Then run `followups.py status`: judge every `to-judge` candidate first (a concept added since may already answer it), and start the interview from what is still `open` or `assigned`, hard rules first. After writing, run `status` again: what you answered should now settle, and anything still citing a settled item needs its `Unknown:` line updated. Run `check_anchors.py` to find concepts whose code moved, and ask the engineer about those next. Keep stable paths, unknown frontmatter keys, `verified` history and text a person wrote. Change `generated.at` only when the meaning changes, set it to the real time from `date -u +%Y-%m-%dT%H:%M:%SZ` (never a typed or rounded time: a later one hides code changes from `check_anchors.py`), and tell the user that earlier verifications no longer count. Retire a concept with `status: deprecated` (and `superseded_by` when replaced) rather than deleting it.

## Report

Tell the user: the areas covered; the concept paths with their one-line rules; the follow-ups by state from `followups.py status` (what settled this session, what is to-confirm and needs a person, what is still open), including rules worth turning into tests; any contradictions between the engineer and the code; the check results; and the proposed agent-instructions pointer. Never describe a simulated interview as evidence that the skill works.
