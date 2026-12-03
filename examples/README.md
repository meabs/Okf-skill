# Worked example: before and after

Both runs use the same synthetic invoice-import client (`fixture/client.py`, a caller of the real Requests library) and the same fictional engineer. Nothing in either bundle is real testimony.

| | `invoice-import/before/` | `invoice-import/after/` |
| --- | --- | --- |
| Skill version | Code-first interview with a strict completeness gate | This version: open questions first, one test per sentence |
| Questions asked | 6, all derived from the code | 10 plus a read-back; round 1 open, round 2 follow-ups |
| Concepts in the bundle | 4 | 12 |
| Average words per concept | about 175 | about 120 |
| Rules an agent can act on | 4 | 12 |
| Open questions | 10 items (7 open) in a review log outside the bundle, which agents never read | 7 follow-ups; each gap also appears as one `Unknown:` line in the concept it affects |
| `check_content.py` (new) | 3 "looks like a description of code" warnings, 1 "no reason" | 0 warnings |

## What changed in the output

**Before**, about half of each concept described code the agent can read, including Requests internals:

> `BatchClient.__init__` sets `session.trust_env = False` and the Authorization bearer header. In the inspected Requests revision, that flag gates netrc lookup, environment proxy discovery and `REQUESTS_CA_BUNDLE`/`CURL_CA_BUNDLE` selection.

**After**, the concept is the rule, the reason only the engineer knew, and what to do instead:

> Do not add retries around `BatchClient.submit`: not in the session adapter, not with a retry library, not in the caller, and not for connect failures either.
>
> **Why:** Retries on this POST caused INC-0412 in March 2026. The partner gateway returned 504 after it had already accepted a batch, the retry sent it again, and one partner received about 40 duplicate invoices…

The most important rule in the after bundle (no retries, because of an incident) could not have come out of the before run: its questions were all about what the code shows, and the code shows nothing about the incident. The open first round and the scouting of git history (a revert commit) surfaced it.

Unknowns are now usable. Before, "nobody knows why the timeouts are 3 s and 20 s" was withheld from the bundle. After, it is a `Known Unknown` concept that tells the agent what to do meanwhile: change them only in a PR of their own and watch the unknown-state rate.

## Caveats

- The after run's engineer could say more because they were asked more. That is the point of the change, but it means the comparison is not like for like: the before engineer was never asked about incidents, logging, batch size or tests.
- One scenario, two agents role-playing. This shows what the output looks like, not that agents make better changes with it.
- Both bundles are `status: draft`, synthetic and unverified.

## Files

- `after/knowledge/`: the bundle. Start at [index.md](invoice-import/after/knowledge/index.md).
- `after/knowledge-followups.md`: open questions for the next session.
- `after/evidence/`: the interviewer's scouting notes, the questions and fictional answers, and the synthetic git history.
- `after/repo/`: the code the anchors point at (same file as `fixture/client.py`).
- `before/`: the earlier output, review log and evidence, kept for comparison.

## Run 2: the latest skill on the same scenario

`invoice-import/after-run2/` is a second simulated run with the final version of the skill (handover note first, anchored rounds, coverage close). The same fictional engineer this time wrote a handover note with one deliberate mistake (timeouts "5 s and 30 s") and answered the new coverage questions.

| | run 1 (`after/`) | run 2 (`after-run2/`) |
| --- | --- | --- |
| Rules | 12 | 13 |
| Found only in run 2 | | the vendor's 22:00 cut-off and a month-end deploy freeze; corrections need a new batch reference; vendor response codes and where the (incomplete) contract lives; token handling in errors and URLs |
| Found only in run 1 | the read-body `ConnectionError` gap | |
| Engineer's wrong claim | none planted | caught by checking against the code and git history, then corrected |
| Rules logged to become tests | 0 | 4 (F10 to F13) |
| Proposed AGENTS.md lines | 1 sentence | 4 lines: `find_concepts.py`, five hard rules, the verify-before-relying line |

One run each, both role-played, so this shows what the output looks like, not a measured improvement. Run 1's engineer volunteered the `ConnectionError` gap; in run 2 nobody raised it, which is the coverage risk of any interview.
