# What to capture, and how to ask for it

The test for every sentence: *would a capable agent with full read access to the repository and its git history get this wrong, or be unable to decide, without it?* The kinds below usually pass. Each has the questions that tend to draw it out. Pick the ones that fit; this is a menu, not a questionnaire.

## Kinds of knowledge that pass the test

| Kind (`type`) | What it is | Why the agent cannot infer it | Example |
| --- | --- | --- | --- |
| **Constraint** | A rule imposed from outside the code: a contract, a regulator, a customer, another team, a vendor limit, a cost. | The code only shows the current choice, not that it is forced, or by whom. | "The vendor rate-limits us to 10 requests/s per account; the batch size of 500 keeps a nightly run under that." |
| **Decision** | A choice between alternatives, with what was rejected and why. | The rejected option leaves no trace; an agent will often "improve" the code back into it. | "We tried an ORM here in 2023 and backed it out: N+1 queries on the report page." |
| **Gotcha** | Something that looks wrong but is deliberate, or looks safe but is not. | The code invites the obvious fix. | "The double read of `balance` is deliberate: the first read warms a replica that lags." |
| **Contract** | What a value, state or message *means* to people and systems outside: business meaning, guarantees, what downstream relies on. | Code shows shapes and names, not meaning or who depends on it. | "`accepted` means queued, not posted. Finance reconciles on the completion event." |
| **External Convention** | How an external system behaves: what its timeout or error means, duplicate handling, codes and names, schedules. The highest-value kind (see evidence.md). | It lives in the other system, a contract or a wiki; tests with fakes encode whatever the author assumed. | "The scheme answers `DUPL` to a reference it has seen in the last 30 days; a timeout may mean it was accepted. Truth: `contracts/scheme/openapi.yaml`." |
| **History** | An incident, outage, migration or customer case that explains current code. | Commit messages rarely carry the story or the lesson. | "The 3 s connect timeout dates from the 2024 DNS outage; longer timeouts piled up workers." |
| **In-flight change** | What is being migrated, deprecated or replaced, and which side to build on. | Both paths are live in the code and look equally valid. | "`client_v1` is frozen; new callers use `client_v2`. v1 is removed after the Q3 cut-over." |
| **Ownership** | Who must agree, review or be told; coordination with other teams. | CODEOWNERS (if any) says who reviews, not who decides or who breaks. | "Changing the payload shape needs the partner team; they deploy on Thursdays only." |
| **Release Constraint** | Deploy order, compatibility while old and new versions run together, migrations that must land first, rollback hazards. | Each change looks correct and passes CI on its own; the hazard is between services. | "Add the new field to the consumer and deploy it before the producer sends it; a rollback of the consumer must not drop rows it cannot read." |
| **Look-alike** | Two classes, modules, endpoints or repositories with similar names, where only one is current or right for a task. | Search finds both; nothing says which. | "`PersistableOrder` in `model/` is current; the one in `legacy/` is kept for the v1 export only." |
| **Exemplar** | Which existing file is the model to copy for a kind of change, and which pattern must not be copied. | Agents copy what exists; with three styles in the code, a sentence competes with two bad examples. | "New outbound clients follow `app/clients/catalogue.py`. Do not copy `legacy/http.py`: it swallows errors." |
| **Environment** | How production differs from the repo: config values, flags, data volume and shape, real traffic, infrastructure. | Production config and data are not in the repository. | "The flag defaults off in code but is on for every production tenant except two." |
| **Verification** | How to know a change is right: the one command that proves it and its prerequisites, which tests are trusted and which are not, what to check by hand. | Green tests look the same whether they test anything or not; prerequisites (services, data, `.env`) are rarely written down. | "The integration tests mock the vendor; nothing tests a real timeout. `make e2e` needs the local queue running first (`make queue`)." |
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
- Take the last two or three changes here. What did whoever made them need to know that the repository did not tell them?
- Which file should someone copy when adding a new one of these? Which should nobody copy?
- What one command proves a change here works, and what has to be running or set up first?
- What looks wrong, ugly or redundant here but is deliberate?
- What has gone wrong in production here, and what changed because of it?
- What is changing soon? What should nobody build on?
- Who has to agree before something here changes? Who gets hurt if it breaks?
- Is there anything in production (config, flags, data, traffic) that would surprise someone who has only read the code?
- Which tests here do you trust, and which would pass even if the code were wrong?

## External system checklist

Ask for each external system or other team's service the code talks to. These facts decided whether changes were right in the experiments, and the code's tests could not catch them.

- What does a timeout mean: not received, received, or unknown? What may be resent, under which identifier, and for how long is that identifier remembered?
- Which error, status or reason codes matter, and what must we do for each (including "already done" codes such as a duplicate)?
- Names and values defined by the other side: templates, enum values, event types, field meanings, units.
- Limits: rate, size, quotas; what happens over them.
- Schedules and cut-offs: batch windows, reconciliation times, settlement days.
- Who reads what we produce (reports, events, exports), and what breaks for them if it changes.
- Is there a versioned contract (OpenAPI, schema, template list)? Is it in the repository, pinned, and complete, with every success and error response? If so, point to it and capture only what it cannot carry. If not, log a follow-up to vendor or complete it.
- Where the truth lives: a contract file in the repo, vendor documentation, a dashboard. Record it, and the version of the other system the fact describes, so the agent can verify.

## Anchored rounds (from your scouting)

Cite the real path and symbol. Frame questions around consequences.

- "`X` is set to 20 (path#symbol). What would go wrong if someone changed it? Where did the value come from?"
- "A call to X can end in these ways: returns A, returns B, raises C (escapes the handler), raises D. What does each mean, and what should happen next?" List every outcome, including exceptions the library raises that the code does not catch.
- "There are two implementations of Y (`a.py`, `b.py`). Which is the future? Can either be deleted?"
- "This catch swallows Z (path#symbol). Is that deliberate? What should happen to the caller?"
- "Commit `abc123` reverted `def456` ('fix retry storm'). What happened, and what should nobody try again?"
- "This calls the billing service. What does billing rely on from us that is not in the API schema?"
- "This test is skipped / mocks the interesting part. How do you check this path really works?"

## Closing for coverage

- Read back your scouting list: "Which of these did I not ask about that matters?"
- "What did I not ask?"
- Lifecycle ends: "What happens when one of these is closed, deleted, refunded, migrated, or left half-done?"
- Variants: "Is anything different for a particular product type, tenant, region or large customer?"
- Time: "Are there cut-offs, month-end or time-zone rules?"
- Release: "Does a change here need anything deployed first elsewhere? What happens while old and new versions run together, and on rollback?"

## Follow-ups that turn an answer into a rule

- **No action:** "So when someone is changing this, what should they do?"
- **No reason:** "What breaks if they don't?" / "Where does that come from?"
- **No scope:** "Does that apply everywhere, or only for …?" / "When does it not apply?"
- **No signal:** "How would someone (or an agent) know they are in that situation?"
- **Vague source:** "Is that a team decision, a contract, or your view?"
- **"I don't know":** "Who would? Until we know, what would you do?"
- **Contradicts the code:** "The code at `path#symbol` does Y. Is X the intent, or is the code right?"
- **Your guess:** "I think X, because Y. Is that right?" (Engineers correct a stated guess faster than they answer an open question; never write the guess down unconfirmed.)

## When the knowledge is about failure (optional FMEA lens)

For a consequential failure: mode → trigger → effect → how it is detected → what prevents or limits it → what is still unprotected. Record what the engineer has actually seen. A suspected cause is a `Known Unknown` or a follow-up, not a fact. Do not invent likelihoods, scores or owners.
