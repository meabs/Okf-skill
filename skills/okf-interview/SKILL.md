---
name: okf-interview
description: Interview an engineer to capture what a coding agent needs but cannot work out from the code (intent, outside constraints, history, gotchas, ownership, in-flight changes, unknowns) and write it as an Open Knowledge Format (OKF) v0.3 bundle that agents read before changing the code. Use for knowledge capture, handovers, onboarding agents to a repository, and recording "why it is like this".
---

# Capture what the code cannot tell an agent

A coding agent can read every line of the repository. It cannot read the engineer's head. This skill interviews the engineer and writes down only what lives there: why things are the way they are, which rules come from outside the code, what has gone wrong before, what looks wrong but is deliberate, what is about to change, and who has to agree. The output is an OKF v0.3 bundle that an agent reads before it changes the code.

**The one test.** Before writing any sentence, ask: *would a capable agent with full read access to this repository and its git history get this wrong, or be unable to decide, without this sentence?* If no, cut it. Knowledge that restates readable code costs the agent tokens, adds no accuracy, and goes out of date silently (this was measured: see the README). Point at code with a path and symbol; never describe what it does.

Read [references/what-to-capture.md](references/what-to-capture.md) for the kinds of knowledge that pass the test and the questions that draw them out, and [references/okf-authoring.md](references/okf-authoring.md) before writing files.

## Workflow

1. **Scout** the code and history for places where hidden knowledge lives (bounded; do not write anything yet).
2. **Interview** in short rounds: open questions first, then questions anchored on what you found.
3. **Distil** each answer into a rule an agent can act on, with its reason and where it applies.
4. **Cut** every sentence that fails the one test.
5. **Read back** the rules to the engineer, then **write** the bundle and run the checks.
6. **Wire it in**: propose a one-line pointer from the agent instructions file (`AGENTS.md`, `CLAUDE.md`) to the bundle.

## 1. Scout for hidden knowledge

Agree the scope (a service, a module, a workflow), the engineer's area, and the bundle location (reuse an existing bundle; otherwise propose `knowledge/` at the repository root). Do not install, publish or contact anyone as a side effect.

Spend a bounded pass (minutes, not hours) building a map, not a description. You are looking for **smells of knowledge that is not in the code**:

- Values with no visible reason: timeouts, limits, retry counts, magic numbers, batch sizes, sleeps.
- Defensive or odd code: broad catches, double checks, deliberate ordering, disabled defaults, `# don't change`, `HACK`, `XXX`, `TODO` with no ticket.
- Two ways of doing one thing (old and new client, v1 and v2 handler, a feature flag with both branches live).
- Code that looks dead, unreachable, or duplicated; skipped or quarantined tests; tests that mock away the interesting part.
- Boundaries: calls to other teams' services, vendors, queues, databases owned elsewhere, generated code, vendored code.
- **Git history**: reverts, hotfixes, "fix again" commits, files with many authors or churn, large deletions, commit messages that mention incidents or customers. `git log --oneline -- <path>`, `git log -S '<value>'` and `git blame` on an odd line are often the best questions you have.
- Existing docs, ADRs, runbooks, CODEOWNERS: note them so you do not ask what is already written, and link to them rather than copying them.

Note each smell as a candidate question with its anchor (`path:symbol`). Do not turn smells into findings: an odd line is a question, not a bug. Keep the scouting notes outside the bundle.

## 2. Interview

Ask three to five questions per round and wait. Follow the engineer's answer before moving on; the best knowledge usually comes from the follow-up.

**Round 1 is open, not code-led.** The code can only prompt questions about what the code shows; the most valuable knowledge is often about things the code never hints at. Start with questions such as:

- "If an agent were making a change here tomorrow, what would you warn it about?"
- "What do new people (or agents) get wrong here? What review comment do you keep writing?"
- "What looks wrong or ugly here but is deliberate?"
- "What has broken in production, and what did you learn?"
- "What is changing soon, and what should nobody build on?"

**Later rounds are anchored** on your scouting: "`submit` treats a timeout as `unknown` rather than failed (client.py:submit). What happens if someone retries it?" Cite the real symbol. Prefer "what would go wrong if someone changed X?" over "why is X like this?": it surfaces the constraint and its consequence together.

**Turn every answer into a rule.** For each claim, get: the rule or fact; why (the reason, the incident, the outside party); where it applies and where it does not; how an agent can tell it is in that situation; and what to do instead. If the engineer gives a reason but no action, ask "so what should someone do when…?". If they give an action but no reason, ask "what breaks if they don't?". The reason matters: an agent that knows why can handle the case the rule did not foresee.

**Unknowns are knowledge.** "Nobody knows why it's 20 seconds" is valuable: it tells the agent there is no hidden constraint to protect, or that it should be careful. Ask what the engineer would do meanwhile, and record both.

Accept "skip" and "I don't know". Do not re-ask what the code or existing docs already answer. Stop when the engineer wants to, or when new questions stop producing rules. Read back the rules you intend to write (one line each) before writing files, and correct them.

If asked to simulate an engineer, label all simulated testimony and resulting concepts as synthetic (`x-okf-interview-synthetic: true` and a visible note) and never present it as real.

## 3. Distil into concepts

One concept per rule or closely related set of rules, grouped in directories by **the area of the code an agent will be touching** (for example `payments/`, `ingest/`, `deploy/`), not by knowledge type, because agents look up knowledge by what they are about to change. Use `type` for the kind of knowledge, from the table in what-to-capture.md: `Constraint`, `Decision`, `Gotcha`, `Contract`, `History`, `In-flight Change`, `Ownership`, `Environment`, `Verification`, `Procedure`, `Known Unknown` (reuse the bundle's types if it has some).

Write each concept for an agent mid-task:

```markdown
<The rule, in one or two sentences, scoped and imperative where it is a rule.>

**Why:** <the reason, incident or outside party; the part only the engineer knew.>

**Applies to:** <anchors and conditions; when it does not apply.>

**Instead / how to check:** <what to do, or how to tell you are in this situation.> (when relevant)

**Unknown:** <what nobody knows, and what to do meanwhile.> (when relevant)
```

- **Title as the rule**, not the topic: "Never replay a submission whose outcome is unknown", not "Submission timeouts".
- **Description for routing**: say when to read it, for example "Read before changing retry or timeout handling in the invoice client."
- **Short**: usually 60 to 200 words. If it is longer, it is probably two concepts or contains code description.
- **Code appears only as an anchor**: a path, a symbol, a value the rule is about. Never a paraphrase of what a function does, and never a description of library internals the agent can read.
- **Frontmatter anchors**: list the code each concept is about in `x-okf-interview-anchors` (`path` or `path#symbol`) so `check_anchors.py` can tell when the code under the knowledge moved.
- **Attribute** engineer claims with `[^engineer]` and anything taken from code, history or docs with its own source id. A code source is a pinned commit URL when the repository has a remote, otherwise a descriptive `resource` naming the commit hashes and paths. Keep raw Q&A out of the bundle.
- **Draft until reviewed**: `status: draft` (OKF: not yet reviewed, possibly incomplete). Do not withhold a useful rule because a detail is missing: publish what is known, state the gap in an `Unknown:` line, and log the follow-up question. Do withhold anything that would make an agent act wrongly (a half-procedure with no stop condition, a guess presented as fact).
- **Never invent** owners, contacts, dates, commands, incident details, or reasons. Do not promote one person's preference to team policy; say whose view it is.

## 4. Cut

Re-read every sentence of every concept against the one test. Delete:

- Descriptions of what the code does ("`submit` posts JSON to `/batches` and returns…").
- Library or framework behaviour the agent can look up.
- Values that are visible in the code, unless the concept is about *why* that value (then say why, and anchor the value).
- Hedging and provenance commentary in the body ("this was not established in the interview"). Provenance belongs in `sources` and footnotes; gaps belong in one `Unknown:` line.

What remains should be mostly *why*, *what not to do*, *who*, *when*, and *what nobody knows*. `check_content.py` warns on sentences that look like code description and on long concepts; treat each warning as a prompt to cut.

## 5. Write and check

Scaffold each concept so the frontmatter and footnotes are right:

```sh
python3 -I <skill-dir>/scripts/new_concept.py <bundle>/<area>/<name>.md --type Gotcha \
  --title "..." --description "Read before ..." --interview "Interview with <role> about <scope> on <date>; no recording" \
  --anchor src/client.py#submit --by "<agent>/<model>" --index-note "one line"
```

Replace the placeholder body. Read the rules back (step 2) before writing any file. Write the root `index.md` with `okf_version: "0.3"`, a title, and a one-sentence routing `description`; its body should start with a short **"Read before you change…"** list mapping areas of the code to concepts, followed by links to each directory index. Directory indexes have no frontmatter and list entries as `* [Title](file.md) - description` under a heading. Add a dated entry to `log.md`.

Then run all four checks and fix what they report:

```sh
python3 -I <skill-dir>/scripts/validate.py <bundle> --strict      # OKF conformance (upstream, needs PyYAML)
python3 -I <skill-dir>/scripts/check_links.py <bundle>             # broken links, concepts missing from an index
python3 -I <skill-dir>/scripts/check_content.py <bundle> --log <follow-ups>   # placeholders, footnotes, Q&A, code restatement, length
python3 -I <skill-dir>/scripts/check_anchors.py <bundle> --repo <repo>        # anchors that no longer exist or changed since written
```

A passing check does not make content true. If PyYAML is missing, use a virtual environment rather than installing globally; if a check cannot run, say so.

**Follow-ups file.** Keep open questions in a sibling file outside the bundle (for example `knowledge-followups.md`), one bullet per question:

```markdown
* **F01** (open) - `path#symbol`. Why it matters: <one line>. Ask: "<the exact question>". Concept: <area>/<file>.md
```

In the concept, cite it at the end of the `Unknown:` line as `(follow-up F01)`; `check_content.py --log` checks the ID exists. When a later session answers it, update the concept and change `(open)` to `(done YYYY-MM-DD)`.

A `Known Unknown` concept may have no reason to give; that is the point of it. Do not invent one; `check_content.py` does not ask for **Why:** on that type.

**Verification.** Engineer answers do not verify the written concept; record a `verified` event only when a named person has reviewed the final text and asks you to record it with their `human:<id>`.

## 6. Wire it in

Knowledge an agent never opens does nothing. Propose (do not silently make) a short addition to the repository's agent instructions file, for example:

> Before changing code under `src/invoices/`, read `knowledge/index.md` and the concepts it lists for that area. They record constraints and history that the code does not show. Check the code before relying on a concept that `check_anchors.py` reports as moved.

## Updating a bundle

Read `index.md`, `log.md` and the follow-ups file first. Run `check_anchors.py` to find concepts whose code moved, and ask the engineer about those first. Keep stable paths, unknown frontmatter keys, `verified` history and text a person wrote. Change `generated.at` only when the meaning changes, and tell the user that earlier verifications no longer count. Retire a concept with `status: deprecated` (and `superseded_by` when replaced) rather than deleting it.

## Report

Tell the user: the areas covered; the concept paths with their one-line rules; the open follow-up IDs; the check results; and the proposed agent-instructions pointer. Never describe a simulated interview as evidence that the skill works.
