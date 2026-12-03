# Simulated interview, 2026-12-03 (synthetic test)

A fresh agent followed the rewritten skill as the interviewer. Another agent played the engineer, using the same fictional scenario as the `before/` run (the same facts about deduplication, receipts, `trust_env`, redirects and timeouts) and adding what an engineer would plausibly say when asked the new open questions. **Every answer is fictional.** This is one scenario, not evidence that the skill works in general.

The test repository is `repo/` plus two synthetic commits (see `git-history.txt`): retries added on 2026-02-10, reverted on 2026-03-18 citing INC-0412. The interviewer's scouting notes are in `scouting.md`.

## Round 1 (open questions, not led by the code)

1. If an agent were changing the invoice submission client tomorrow, what would you warn it about?
2. What has gone wrong in production around invoice submission, and what changed because of it?
3. What here looks wrong, ugly or unfinished but is deliberate? Which review comment do you keep writing?
4. Who outside this code depends on it or has to agree before it changes? Is anything about to change that nobody should build on?
5. What in production would surprise someone who has only read the code? Which checks do you trust, given there are no tests in the repo?

**Answers (fictional).**

1. Do not add retries around submit: not in the adapter, not with tenacity, not in the caller. People keep trying because the partner gateway is flaky, and every one of those PRs looks reasonable. Don't treat "unknown" as failure; elapsed time alone never makes resending safe.
2. INC-0412 in March. urllib3 retries on POST; the gateway returned 504s after it had accepted the batch, the retry sent it again, and one partner got about 40 duplicate invoices. Finance raised credit notes by hand. Retries were reverted the same day. Each payload carries our application batch reference, but I can't say whether the vendor deduplicates on it, so we don't lean on it.
3. The response isn't validated: "accepted" for any 2xx JSON, even without `submission_id`. The documented contract is 200/202 with a JSON object holding a non-empty `submission_id`; "accepted" means queued for async processing, not posted; completion is a separate event. Finance reconciliation (another team's repo) matches on `submission_id` next morning and flags batches without one. No decision on whether this client should reject a receipt without an id. `trust_env=False` is deliberate: dedicated production workers with direct access to the partner's public-CA endpoint; a worker image or developer netrc must not silently change proxy, CA or identity. TLS stays on; a proxy or private CA needs a designed change, not env vars or `verify=False`.
4. Finance-recon depends on what "accepted" and `submission_id` mean; tell them first. Endpoint changes need the partner integration owner's confirmation and a reviewed `base_url` change; a redirect is not a migration mechanism; never follow `Location` or send the token to it. No named contact. The vendor has announced a v2 API with idempotency keys "next quarter"; no date or spec; don't build on it.
5. The vendor sandbox always returns 202 instantly, so nothing before production exercises a timeout, 504 or redirect. No tests in the repo; the usual sandbox submit proves almost nothing about error paths. Batches are capped at 1,000 invoices (413 above); chunking is done upstream in the scheduler (another repo), so don't add it here. One `BatchClient` per partner account because the token is per account and lives on the session. The 3/20 timeouts were inherited; nobody knows why. A timeout while reading the body comes out as `ConnectionError` and escapes the unknown branch; I don't know whether it should be normalised.

## Round 2 (turning answers into rules)

1. What should happen to a batch that ends in "unknown"? Who decides whether to resend, and how do they confirm the partner did not receive it?
2. What should a caller do on `endpoint_changed`, and how does the owner learn about it today?
3. Is a retry before the gateway accepted anything (a connect failure) also forbidden, or only retries after sending?
4. Until the `ConnectionError` and missing-`submission_id` questions are decided, what should an agent do if its change touches those paths?
5. Anything else an agent should know?

**Answers (fictional).**

1. No established procedure; an unknown batch waits until a person looks. No lookup steps, no named authority to replay. Code must not resend it or mark it failed.
2. Stop and hold; don't resend anywhere. Today it is only noticed in logs; there is no alert and no migration runbook.
3. All retries are forbidden in this client, including connect failures: it catches every Timeout the same way and can't tell "never left" from "sent, no answer", and after INC-0412 the team decided to have no retry path here. A connect-only retry is a design change to discuss, not something to slip into a PR.
4. Leave the behaviour and say so in the PR; don't fix either as a side effect. Raise missing-`submission_id` changes with finance-recon. No owner for the `ConnectionError` question.
5. Never log the batch payload or the Authorization header (customer data; live credential). Log the batch reference and `submission_id` only.

## Read-back

The interviewer read back twelve one-line rules. The engineer confirmed all twelve with two corrections (v2 is the vendor's announcement and no spec has been given; "hold" means leave unsent and log the state with the batch reference, because there is no hold mechanism in code) and answered one more question: change the timeouts only in a PR of their own, say the old values had no known reason, and watch the unknown-state rate afterwards.
