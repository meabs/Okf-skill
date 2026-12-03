# What to capture, and how to ask for it

The test for every sentence: *would a capable agent with full read access to the repository and its git history get this wrong, or be unable to decide, without it?* The kinds below usually pass. Each has the questions that tend to draw it out. Pick the ones that fit; this is a menu, not a questionnaire.

## Kinds of knowledge that pass the test

| Kind (`type`) | What it is | Why the agent cannot infer it | Example |
| --- | --- | --- | --- |
| **Constraint** | A rule imposed from outside the code: a contract, a regulator, a customer, another team, a vendor limit, a cost. | The code only shows the current choice, not that it is forced, or by whom. | "The vendor rate-limits us to 10 requests/s per account; the batch size of 500 keeps a nightly run under that." |
| **Decision** | A choice between alternatives, with what was rejected and why. | The rejected option leaves no trace; an agent will often "improve" the code back into it. | "We tried an ORM here in 2023 and backed it out: N+1 queries on the report page." |
| **Gotcha** | Something that looks wrong but is deliberate, or looks safe but is not. | The code invites the obvious fix. | "The double read of `balance` is deliberate: the first read warms a replica that lags." |
| **Contract** | What a value, state or message *means* to people and systems outside: business meaning, guarantees, what downstream relies on. | Code shows shapes and names, not meaning or who depends on it. | "`accepted` means queued, not posted. Finance reconciles on the completion event." |
| **History** | An incident, outage, migration or customer case that explains current code. | Commit messages rarely carry the story or the lesson. | "The 3 s connect timeout dates from the 2024 DNS outage; longer timeouts piled up workers." |
| **In-flight change** | What is being migrated, deprecated or replaced, and which side to build on. | Both paths are live in the code and look equally valid. | "`client_v1` is frozen; new callers use `client_v2`. v1 is removed after the Q3 cut-over." |
| **Ownership** | Who must agree, review or be told; deploy order; coordination with other teams. | CODEOWNERS (if any) says who reviews, not who decides or who breaks. | "Changing the payload shape needs the partner team; they deploy on Thursdays only." |
| **Environment** | How production differs from the repo: config values, flags, data volume and shape, real traffic, infrastructure. | Production config and data are not in the repository. | "The flag defaults off in code but is on for every production tenant except two." |
| **Verification** | How to know a change is right: which tests are trusted, which are not, what to check by hand, what a reviewer looks for. | Green tests look the same whether they test anything or not. | "The integration tests mock the vendor; nothing tests a real timeout. Check staging logs." |
| **Procedure** | Steps an agent or person must follow (release, migration, recovery) that are not scripted. | The steps live in people's heads or a wiki. | "To rotate the token: …, then restart the workers in order …" |
| **Known Unknown** | Something nobody knows, and what to do meanwhile. | The agent cannot tell "unexplained" from "important and unexplained". | "Nobody knows why the limit is 20; it was inherited. Treat it as arbitrary but do not change it in the same PR as other changes." |

## What fails the test (do not write it)

- What a function, class or endpoint does; call flows; signatures; field lists that are in the code or schema. If a schema or API contract exists, link to it.
- Library or framework behaviour (how `requests` wraps a timeout, how Spring resolves beans). The agent can read the library.
- Configuration values that are in the repository, unless the concept is about *why* the value is what it is.
- Restatements of comments, docstrings, README or ADR text. Link to them.
- Generic best practice ("handle errors", "write tests").
- Commentary about the interview ("this was not established"). Use one `Unknown:` line instead.

## Opening round (open, not code-led)

Use these before showing any code. They surface knowledge the code gives no hint of.

- If an agent were making a change here tomorrow, what would you warn it about?
- What do new people get wrong here? Which review comment do you keep writing?
- What looks wrong, ugly or redundant here but is deliberate?
- What has gone wrong in production here, and what changed because of it?
- What is changing soon? What should nobody build on?
- Who has to agree before something here changes? Who gets hurt if it breaks?
- Is there anything in production (config, flags, data, traffic) that would surprise someone who has only read the code?
- Which tests here do you trust, and which would pass even if the code were wrong?

## Anchored rounds (from your scouting)

Cite the real path and symbol. Frame questions around consequences.

- "`X` is set to 20 (path#symbol). What would go wrong if someone changed it? Where did the value come from?"
- "There are two implementations of Y (`a.py`, `b.py`). Which is the future? Can either be deleted?"
- "This catch swallows Z (path#symbol). Is that deliberate? What should happen to the caller?"
- "Commit `abc123` reverted `def456` ('fix retry storm'). What happened, and what should nobody try again?"
- "This calls the billing service. What does billing rely on from us that is not in the API schema?"
- "This test is skipped / mocks the interesting part. How do you check this path really works?"

## Follow-ups that turn an answer into a rule

- **No action:** "So when someone is changing this, what should they do?"
- **No reason:** "What breaks if they don't?" / "Where does that come from?"
- **No scope:** "Does that apply everywhere, or only for …?" / "When does it not apply?"
- **No signal:** "How would someone (or an agent) know they are in that situation?"
- **Vague source:** "Is that a team decision, a contract, or your view?"
- **"I don't know":** "Who would? Until we know, what would you do?"

## When the knowledge is about failure (optional FMEA lens)

For a consequential failure: mode → trigger → effect → how it is detected → what prevents or limits it → what is still unprotected. Record what the engineer has actually seen. A suspected cause is a `Known Unknown` or a follow-up, not a fact. Do not invent likelihoods, scores or owners.
