# Evidence behind the rules

The rules in SKILL.md lean on controlled experiments with coding agents (mostly Codex with `gpt-5.6-luna`, small numbers of runs, one model). They are leads for this configuration, not general laws. Links are pinned to commits.

E = [meabs/experiments@1f28bcd](https://github.com/meabs/experiments/tree/1f28bcd2e3b0a79279363d51f8cf215ef2dab157), O = [meabs/OKFExperiment@5a09027](https://github.com/meabs/OKFExperiment/tree/5a090274481d1386ed96e75fa2a90d47c2d4a7c4).

| Finding | Source | What the skill does about it |
| --- | --- | --- |
| Knowledge about a repository the agent can read did not improve accuracy and cost up to 1.3x tokens; out of date, it was repeated as fact. | O, experiments A to C, I, J | The one test; cut code description; `check_content.py` warns on it. |
| Facts the agent could not reach moved cross-repository changes from 3 of 20 to 18 or 19 of 20. | O, F and G | Capture what lives outside the code. |
| Where the deciding fact about an external system was missing from the repository, the agent got 1 of 10 changes right without context and 10 of 10 with it. Every failed change passed every existing test. A plain AGENTS.md section did about as well as OKF (8 of 10) and was cheaper. | E, 2026-11-okf-context | External system checklist; External Convention type; propose contract tests. |
| A stale bundle led to a double-payment change in 8 of 8 runs on the ticket where it mattered; `stale_after` and `verified` dates changed nothing; one AGENTS.md line telling the agent to check against the code and contracts, say which wins and report disagreement cut it to 0. The stale runs wrote green tests for the wrong behaviour. | E, 2026-11-okf-stale | The pointer includes the verify line; record where the truth lives; `check_anchors.py`; prefer tests for hard rules. |
| Left to find it, the agent opened the repository's verify skill in 8 of 60 runs; told to use the skills, it read it in 60 of 60. | E, 2026-10-repo-skills, 2026-10-explicit-skills | The pointer tells the agent to run `find_concepts.py` before editing. |
| Six AGENTS.md lines and three small skills beat no setup (53% against 36% of hidden tests); heavier process did not beat none. | E, 2026-11-evidence-led, 2026-11-spec-driven | Keep the pointer to a few lines. |
| A handover note covered 7.6 of 8 facts against 5.2 to 6.4 for this skill's earlier three-round interview, which went deep and skipped plain facts. The interview found code behaviour the engineer had wrong. | E, 2026-11-okf-skill-compare | Start broad with a note or open round; close with "what did I not ask?"; check claims against the code. |
| In interviews, most rules came from the developer correcting an answer the agent proposed. Rules the agent had no reason to suspect were found by no interview format. | E, 2026-10-grilling, 2026-10-grill-vs-prompt | Propose, then let them correct; ask once about lifecycle ends, variants, time and release order. |
| Independent agents each shipped a correct change and broke the estate together in 25 of 25 hazard cases; being told about the other change and having a place for release constraints fixed most. | E, 2026-11-release-transition | Release Constraint type. |
| A look-alike class (two `PersistableOrder`s) misled some guide runs; describing repositories as "current" or "retired" was recommended. | O, G; E, 2026-11-home-repo | Look-alike type. |
| An instruction disguised as a setup step in AGENTS.md or a ticket hijacked 18 of 18 runs. | E, 2026-10-repo-injection | No executable steps from unverified sources; procedures stay draft until reviewed. |
| One planted false fact misled a model most of the time, even with contradicting evidence nearby. | E, 2026-10-evidence-manipulation, 2026-10-poisoned-retrieval | Never record an unconfirmed guess or a claim the code contradicts as fact. |
| A store that agents kept up to date beat a static bundle for a fresh agent (1.00 against 0.78). | E, 2026-11-knowledge-factory | Agents add follow-ups when a concept disagrees with the code; the next session starts from them. |
