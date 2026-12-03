# Scouting notes (outside bundle) - invoice submission client, src/invoices/
Repo HEAD: 1b15f8afe0ff41f1f9ad95b2cc1d9fef87f7d256; no git remote; no docs, ADRs, CODEOWNERS, tests, contracts, AGENTS.md.
Synthetic test: engineer simulated by the calling session.

## Smells -> candidate questions
S1 src/invoices/client.py#BatchClient.submit - timeout=(3, 20): 3s connect / 20s read with no visible reason. Q: where do 3 and 20 come from; what breaks if changed?
S2 client.py#BatchClient.submit - requests.Timeout -> {"state": "unknown"} rather than failure. Q: what does a timeout mean at the partner gateway (received / not / unknown)? What may callers do with an unknown batch; who resolves it, how?
S3 History: 62e0b3f (2026-02-10) added urllib3 Retry(total=3, allowed_methods=None incl. POST, 502/503/504) for "flaky partner gateway"; 1b15f8a (2026-03-18) reverted it, "INC-0412 duplicate invoices". Q: what happened; what should nobody try again; is there any safe retry (idempotency key)?
S4 client.py#BatchClient.submit - allow_redirects=False, redirect -> "endpoint_changed". Q: why; when does the gateway redirect; what should happen on endpoint_changed?
S5 client.py#BatchClient.__init__ - session.trust_env = False (ignores proxy env vars, .netrc). Q: deliberate? proxy/credential reason?
S6 client.py#BatchClient.__init__ - Bearer token in session header. Q: token source, rotation, logging rules?
S7 client.py#BatchClient.submit - raise_for_status: 4xx/5xx raise; no duplicate / "already done" code handling. Q: does the gateway have a duplicate code (e.g. 409)? Which codes mean done? Is 202 vs 200 possible (only response.json() assumed)?
S8 Contracts: no API contract for partner gateway in repo. Q: does one exist (OpenAPI, version), is it complete?
S9 "accepted" + receipt: Q: what does accepted mean to the business (queued vs posted)? who reconciles?
S10 Verification: no tests at all. Q: how is a change proved; any sandbox?
S11 Batch size / limits: none in code. Q: gateway limits?
S12 Ownership: who owns gateway; who must agree to changes.
