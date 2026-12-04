# Scouting notes (outside bundle) - scope src/invoices/
Repo HEAD 1b15f8a; no remote; no docs/ADRs/CODEOWNERS/tests/AGENTS.md; single file.

Smells -> candidate questions (anchor):
- S1 src/invoices/client.py#BatchClient.submit: requests.Timeout -> {"state":"unknown"}, not failed. Who handles unknown? Retry safe?
- S2 git 1b15f8a reverted urllib3 Retry(total=3, allowed_methods=None incl POST, 502/503/504) added in 62e0b3f "for flaky partner gateway"; INC-0412 duplicate invoices. What happened, what never try again, idempotency key?
- S3 timeout=(3, 20): source of 3s connect / 20s read?
- S4 allow_redirects=False + is_redirect -> "endpoint_changed": why? what to do when seen?
- S5 session.trust_env = False: why ignore env proxies/netrc?
- S6 "accepted" + receipt: meaning to downstream (queued vs posted)?
- S7 Partner gateway = outside party: owner, contract, deploy constraints.
- S8 No tests: how to verify?
