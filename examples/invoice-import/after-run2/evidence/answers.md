# Engineer answers (SIMULATED, synthetic test). Raw; outside bundle.
## Handover note (round 0)
- Role: maintainer of partner invoice integration; owns this client. Scope/location confirmed.
- No retries around submit: urllib3 Retry on POST; March: gateway 504 after accepting a batch, retry, one partner ~40 duplicate invoices, finance raised credit notes by hand (INC-0412). Retries pulled.
- unknown != failed. Timeout -> unknown; no automatic resend; a person looks. Unknown whether vendor dedupes on our batch reference.
- accepted = queued at vendor, not posted; posting later as separate event. Finance reconciliation (other team, other repo) matches on submission_id next morning. submission_id presence not validated; known gap.
- trust_env off deliberately: dedicated prod workers direct to partner public-CA endpoint; don't let worker image/netrc change proxy/CA/identity. Don't turn TLS verify off.
- Redirects never followed; endpoint moves = partner integration owner confirms + reviewed base_url change.
- CLAIM: timeouts 5s connect / 30s read, inherited, nobody knows why. CONTRADICTS CODE: timeout=(3, 20).
- Vendor v2 API with idempotency keys "next quarter"; nothing concrete.
- Sandbox always 202 instantly; tells nothing about error paths. No tests.
- Real changes: retry revert needed INC-0412 (only in incident channel); chunking attempt: vendor caps at 1,000 (unit?), scheduler (other repo) already chunks; logging change stopped: logged whole payload containing partner customer data.
## Round 1 (simulated)
1. Engineer corrected self: code right, 3s/20s, no prod override. No scheduler deadline known. Nobody knows why 3/20; unknown what breaks. If changing: own PR, say old values had no known reason, watch unknown-state rate after. -> contradiction resolved in favour of code.
2. Unknown resolution: wait for next-morning finance reconciliation; if vendor has it, appears there with submission_id. No status endpoint used; unknown if vendor has one. Code: leave unsent, log with batch reference, stop. Never resend unknown = hard rule until dedup known or v2 exists. Don't mark failed.
3. Prod normally 202, occasionally 200; vendor spec: 200 or 202 + JSON body with non-empty submission_id. Duplicate code unknown, never seen. 413 = size cap. 429 rare = slow down; rate limit unknown. Contract: vendor PDF spec v1.4 on partner portal, not in repo, lists only 200/202 and generic 4xx/5xx.
4. 1,000 invoices/batch; above -> 413, accepts nothing. Chunking in invoice-scheduler repo (same team). Client never splits.
5. Never log batch payload (partner customer data) or Authorization header (live token). Batch reference, submission_id, state, HTTP status fine. TEAM rule after stopped logging change. submission_id in response receipt, not sent batch. Finance recon matches on it, flags missing next morning. Leave missing-id handling alone, say so in PR; changes raised with finance-recon team first.
## Round 2 (simulated)
1. Token per partner account, vendor-issued, secrets manager, injected at worker start; ops rotate quarterly, procedure unknown. One BatchClient per partner account; never share across partners. Never put token in error message, exception or URL. "Partner integration owner" = role on our partner-management team, not vendor; no named person. endpoint_changed only noticed in logs; no alert.
2. No per-partner/region differences. Accepted batch can't be resubmitted corrected; correction = credit notes in new batch with new batch reference. Never resend existing batch reference with different contents.
3. Vendor: batches received before 22:00 UK processed same day, later next day. Finance recon 07:00. Month end: finance closes last working day; TEAM RULE no deploys of submission changes in last two working days of month. Scheduler builds payload; client passes through; payload field change goes into invoice-scheduler first; client shouldn't reshape payload.
4. No command. Error paths checked by hand against uncommitted local stub server. No sandbox reproduces timeouts/504. Sandbox submit needs creds agent won't have. No exemplar: only outbound client.
5. Nothing more.
