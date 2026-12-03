---
okf_version: "0.3"
title: "Invoice submission client knowledge (synthetic test)"
description: "Synthetic, unreviewed rules, history and unknowns for the invoice submission client in src/invoices/; read before changing how invoice batches are submitted, retried, logged or verified."
---

**Synthetic test bundle: every concept comes from a simulated engineer interview and is fictional. Do not treat it as real.**

# Read before you change…

* Retries, timeouts or exception handling in `src/invoices/client.py` (`BatchClient.submit`): [no retries](invoices/no-retries-on-submit.md), [unknown is not failed](invoices/unknown-is-not-failed.md), [no dedup guarantee yet](invoices/no-dedup-guarantee-yet.md), [read-body ConnectionError](invoices/read-timeout-escapes-unknown.md), [timeouts](invoices/timeouts-have-no-known-reason.md)
* Result states, receipts or `submission_id`: [accepted means queued](invoices/accepted-means-queued.md)
* Redirects, `base_url` or `endpoint_changed`: [redirect is not a migration](invoices/redirect-is-not-a-migration.md)
* Session setup in `BatchClient.__init__` (proxy, CA, token, reuse): [trust_env off](invoices/keep-trust-env-off.md), [one client per partner account](invoices/one-client-per-partner-account.md)
* Batch size or 413 handling: [no chunking here](invoices/no-chunking-here.md)
* Logging or error reporting: [no payload or token in logs](invoices/no-payload-or-token-in-logs.md)
* How you test a change: [sandbox proves nothing about errors](invoices/sandbox-proves-nothing-about-errors.md)

# Areas

* [Invoices](invoices/index.md) - Invoice submission client in src/invoices/.

Open questions are tracked outside the bundle in `knowledge-followups.md` at the repository root.
