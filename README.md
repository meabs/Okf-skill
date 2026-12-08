# OKF Engineer Interview

An agent skill that interviews an engineer to capture what a coding agent needs but cannot work out from the code, and writes it as an [Open Knowledge Format (OKF)](https://github.com/open-knowledge-format/open-knowledge-format) v0.3 bundle that agents read before they change the code.

A coding agent can read every line of a repository. It cannot read the engineer's head. **Every sentence this skill writes has to pass one test: would a capable agent with full read access to the repository and its history get this wrong, or be unable to decide, without it?**

## Why that test

The rules are grounded in the author's agent experiments ([experiments](https://github.com/meabs/experiments), [OKFExperiment](https://github.com/meabs/OKFExperiment)) and the [Programming the Loop](https://programmingtheloop.com) guide; [references/evidence.md](skills/okf-interview/references/evidence.md) lists each finding and what the skill does about it.


The [OKF experiments](https://github.com/meabs/OKFExperiment) measured this. Knowledge about a repository the agent could already read did not improve accuracy, cost up to 1.3 times the tokens, and when it was out of date the agent repeated it confidently. Knowledge the agent could not get any other way (another team's service, facts outside the workspace) moved pass rates from 3 of 20 to 18 of 20. So the skill writes down the second kind and points at the code for the first.

## What it captures

- **Constraints** from outside the code: contracts, vendors, regulators, other teams, cost.
- **Decisions** and the alternatives that were rejected, so an agent does not "improve" the code back into them.
- **Gotchas**: what looks wrong but is deliberate, and what looks safe but is not.
- **Contracts**: what states and values mean to the people and systems downstream.
- **History**: incidents and migrations that explain the current code.
- **In-flight changes**: which of two live paths is the future.
- **Ownership, environment and verification**: who must agree, how production differs from the repo, which tests can be trusted.
- **Known unknowns**: what nobody knows, and what to do meanwhile.

It does not describe what functions do, list fields, or explain library behaviour.

## Install

The skill is one self-contained folder, [`skills/okf-interview/`](skills/okf-interview/), in the open [Agent Skills](https://agentskills.io) layout: a `SKILL.md` with `name` and `description` frontmatter, plus `references/` and `scripts/`. Any agent that reads that layout can use it, and any agent that can read a file can follow it by path. It uses the coding agent you already have: no upstream OKF plugin, model API key, database or hosted service.

**Requirements:** `git`, and Python 3.9 or later for the helper scripts. Only `validate.py` needs a third-party package (PyYAML); every other script uses the standard library.

### 1. Get the folder

Clone the repository once:

```sh
git clone https://github.com/meabs/Okf-skill.git
```

Or, if you have Node.js 22.20 or later, let the [`skills`](https://github.com/vercel-labs/skills) CLI copy it into the right place for your agent (it asks which agents to install for; add `-g` to install for your user rather than the current project):

```sh
npx skills add meabs/Okf-skill --skill okf-interview
```

### 2. Put it where your agent looks for skills

Copy the whole `skills/okf-interview/` folder, not only `SKILL.md`, into one of these directories. Use the project directory to share the skill with everyone who works on that repository (commit it), or the user directory to have it in every project on your machine.

| Agent | Project directory | User directory |
| --- | --- | --- |
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| OpenAI Codex | `.agents/skills/` | `~/.agents/skills/` |
| GitHub Copilot (VS Code, CLI, cloud agent) | `.github/skills/`, `.agents/skills/` or `.claude/skills/` | `~/.copilot/skills/` or `~/.agents/skills/` |
| Cursor | `.agents/skills/` | `~/.cursor/skills/` |
| Gemini CLI | `.agents/skills/` | `~/.gemini/skills/` |
| OpenCode | `.agents/skills/` | `~/.config/opencode/skills/` |

For example, for every project on your machine in Claude Code, or for one repository in any agent that reads `.agents/skills/`:

```sh
mkdir -p ~/.claude/skills && cp -R Okf-skill/skills/okf-interview ~/.claude/skills/
mkdir -p .agents/skills  && cp -R /path/to/Okf-skill/skills/okf-interview .agents/skills/
```

These paths come from each agent's documentation at the time of writing; if your agent does not list the skill, check its current docs for the skills directory and restart the agent after copying. Codex also reads [`agents/openai.yaml`](skills/okf-interview/agents/openai.yaml) for the skill's display name and default prompt.

**Any other agent**, or one without skill discovery: skip the copy and point the agent at the file:

> Use the skill at `/path/to/Okf-skill/skills/okf-interview/SKILL.md`.

### 3. Install the validator's dependency

From the repository (or from the copied folder's parent), once:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt   # PyYAML, for validate.py
```

The skill tells the agent to use a virtual environment rather than install PyYAML globally, and to say so if a check cannot run.

### 4. Check the install

Ask the agent "what skills do you have?" and look for `okf-interview`, or run the self-test from a clone:

```sh
python3 -I tests/selftest.py
```

## Quick start

With the skill installed, give your coding agent a project to inspect:

> Use the okf-interview skill. Scout `src/invoices/` and its git history, then interview me about what an agent could not work out from the code. Write the bundle to `knowledge/` and open questions to `knowledge-followups.md`.

The skill ends by proposing a few lines for the agent instructions file your agents read (`AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md` or the like), so later sessions in any harness find the bundle before they edit.

## Slides

[`docs/okf-and-friction-loop.pptx`](docs/okf-and-friction-loop.pptx) is an 18-slide technical walkthrough of how this skill and the [Agent Friction Loop](https://github.com/meabs/AgentFrictionLoop) work, separately and together, with diagrams and real artefacts from the test runs. Speaker notes carry the detail behind each slide.

## How it works

1. **Scout** the code and git history for places where hidden knowledge lives: unexplained values, defensive code, two live implementations, reverts and hotfixes, boundaries with other teams.
2. **Interview.** Start broad with a handover note or an open round ("what would you warn an agent about?", "what has broken?"), because an interview only covers what you think to ask. Then rounds anchored on what scouting found: propose an answer and let the engineer correct it, check what they say against the code, and run a checklist for each external system (what a timeout means, duplicates, codes, schedules, where the truth lives). Close with "what did I not ask?".
3. **Distil** each answer into a rule with its reason, its scope and what to do instead. Unknowns become `Unknown:` lines with a safe default, not silence.
4. **Cut** every sentence that restates the code.
5. **Read back** the rules to the engineer, then write the bundle and run four checks: OKF conformance, links, content (including a warning for sentences that describe code) and anchors (has the code under each concept moved?). Open questions go to a follow-ups file outside the bundle, each with the question the bundle must answer; `followups.py status` re-runs those questions on every read, so an item settles when a concept answers it (an agent judges each candidate, a person confirms hard rules) and reopens if that concept changes. Nobody ticks it off. Every concept must cite a source (a claim nobody can trace becomes a follow-up), `stale_after` is set only for facts with a known clock, only a named person's `human:<id>` verifies a concept (pinned to its text), and the agent-instructions pointer asks agents to end with the gaps they hit, which become follow-ups.
6. **Wire it in** by proposing a few lines for `AGENTS.md` or `CLAUDE.md`: run `find_concepts.py` on a file before editing it, the top hard rules inline, and an instruction to check a concept against the code and contracts before relying on it. Agents rarely open guidance they are not told to open, and they follow stale knowledge confidently unless told to verify.

## Reading a bundle afterwards

This skill writes bundles; it does not read them. To answer questions from one with trust tier, status and staleness reported for each concept, use the upstream [`okf-consume`](https://github.com/open-knowledge-format/open-knowledge-format/tree/527e81aff55992be21507e97004286789126f88c/skills/okf-consume) skill.

## Output

```text
your-project/
├── knowledge/                      # OKF bundle, organised by area of the code
│   ├── index.md                    # "Read before you change…" map
│   ├── log.md
│   └── invoices/
│       ├── index.md
│       ├── no-retries-on-submit.md
│       └── accepted-means-queued.md
└── knowledge-followups.md          # questions the bundle cannot answer yet; state derived by followups.py
```

Each concept is short and shaped for an agent in the middle of a task:

```markdown
Do not add retries around `BatchClient.submit`: not in the session adapter, not with a
retry library, not in the caller, and not for connect failures either.

**Why:** Retries on this POST caused INC-0412 in March 2026. The partner gateway returned
504 after it had already accepted a batch, the retry sent it again, and one partner
received about 40 duplicate invoices; finance raised credit notes by hand. …

**Applies to:** every call path that submits a batch, including callers of `BatchClient`.

**Instead / how to check:** if a narrower retry seems worth it, raise it as a design change.
```

Frontmatter carries `status: draft` until a named person reviews it, sources with per-claim footnotes, and `x-okf-interview-anchors` listing the code the concept is about.

See [examples/README.md](examples/README.md) for a before/after comparison on the same synthetic scenario.

## OKF compatibility and trust

The skill targets [OKF v0.3](https://github.com/open-knowledge-format/open-knowledge-format/blob/527e81aff55992be21507e97004286789126f88c/SPEC.md). It uses Markdown concepts with YAML frontmatter, source attribution, generation metadata, normal concept links, indexes, and a change log.

Concepts are `status: draft` (OKF: not yet reviewed, possibly incomplete) until reviewed. A draft may state a gap in one `Unknown:` line; it never carries a guess presented as fact.

Engineer replies do not automatically verify a generated document. Human verification is recorded only after a real reviewer confirms the final content, supplies their identity, and asks for that verification to be recorded. Synthetic examples remain clearly labelled and unverified.

## Validation

The bundled validator needs Python 3.9 or later and PyYAML. From this repository:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -I skills/okf-interview/scripts/validate.py \
  examples/invoice-import/knowledge --strict --json
```

Replace the example path with your own bundle. Then run `check_links.py <bundle>` (dangling links, concepts missing from their index), `check_content.py <bundle> --log <follow-ups>` (placeholders, footnote slips, raw dialogue, sentences that describe code, long concepts, rules without reasons) and `check_anchors.py <bundle> --repo <repo>` (anchored code that no longer exists or has changed since the concept was written; worth running in CI). Passing checks do not make content true.

## Testing and limitations

`python3 -I tests/selftest.py` checks the helper scripts against the example and seeded faults (it runs in CI).

The example in `examples/invoice-import/after/` was produced by a fresh agent following the skill while another agent played a fictional engineer. It is one scenario, not a benchmark, and it shows what the output looks like rather than proving that agents make better changes with it. The skill can only capture what the engineer knows; it does not invent owners, incidents, reasons or recovery steps.

## Repository contents

| Path | Purpose |
| --- | --- |
| [`skills/okf-interview/SKILL.md`](skills/okf-interview/SKILL.md) | Agent instructions and completeness policy |
| [`skills/okf-interview/references/`](skills/okf-interview/references/) | What to capture and how to ask for it, the experiments behind the rules, OKF authoring guidance, upstream license |
| [`skills/okf-interview/scripts/validate.py`](skills/okf-interview/scripts/validate.py) | Unmodified upstream OKF validator |
| [`skills/okf-interview/scripts/check_links.py`](skills/okf-interview/scripts/check_links.py) | Navigation check: broken links, orphan concepts, missing indexes (standard library only) |
| [`skills/okf-interview/scripts/check_content.py`](skills/okf-interview/scripts/check_content.py) | Content check: placeholders, footnote slips, raw dialogue, code restatement, length, missing reasons, unknown follow-up IDs (standard library only) |
| [`skills/okf-interview/scripts/find_concepts.py`](skills/okf-interview/scripts/find_concepts.py) | Lists the rules anchored on a file or symbol, for an agent to run before it edits (standard library only) |
| [`skills/okf-interview/scripts/followups.py`](skills/okf-interview/scripts/followups.py) | Follow-up state worked out on read: open, to-judge, to-confirm or settled, from the questions and the bundle as it is now; records judgements pinned to the concept's text (standard library only) |
| [`skills/okf-interview/scripts/verify.py`](skills/okf-interview/scripts/verify.py) | Records a named person's `human:<id>` verification, pinned to a hash of the text so a later silent edit fails `check_content.py` (standard library only) |
| [`skills/okf-interview/scripts/rule_tests.py`](skills/okf-interview/scripts/rule_tests.py) | Writes a skipped test stub (pytest, JUnit 5, Jest or Vitest, or a plain spec) for each rule flagged with `Test:`, so hard rules move from prose into tests; `--check` lists the stubs still unwritten (standard library only) |
| [`skills/okf-interview/scripts/check_anchors.py`](skills/okf-interview/scripts/check_anchors.py) | Drift check: anchored code that is gone or changed since the concept was written (standard library only) |
| [`skills/okf-interview/scripts/new_concept.py`](skills/okf-interview/scripts/new_concept.py) | Scaffold a concept with correct frontmatter and footnotes |
| [`examples/`](examples/) | Before/after output on one synthetic scenario, with interview evidence |
| [`docs/okf-and-friction-loop.pptx`](docs/okf-and-friction-loop.pptx) | Slide deck: how this skill and the Agent Friction Loop work, with diagrams and speaker notes |

## License and attribution

Licensed under [Apache-2.0](LICENSE). The validator is copied unchanged from the upstream OKF repository at commit `527e81aff55992be21507e97004286789126f88c` and retains its Google LLC copyright and license notice. See [NOTICE](NOTICE).

This is an independent skill built around the Open Knowledge Format specification; it is not an official upstream OKF project.
