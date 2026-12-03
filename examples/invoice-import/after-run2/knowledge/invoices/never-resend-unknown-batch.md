---
type: External Convention
title: "Never resend or mark failed a batch whose state is unknown"
description: "Read before writing code that handles the unknown state returned by submit."
tags: [duplicates, finance-recon]
status: draft
x-okf-interview-anchors: ["src/invoices/client.py#BatchClient.submit"]
x-okf-interview-synthetic: true
sources:
  - id: engineer
    resource: "Simulated interview with the maintainer of the partner invoice integration about the invoice submission client (src/invoices/) on 2026-12-03; synthetic test, no recording retained"
    title: "Engineer interview"
generated:
  by: "process:okf-interview-test-run"
  at: "2026-12-03T23:47:04+00:00"
---

**Synthetic: from a simulated engineer interview; fictional, unreviewed draft.**

Treat an `unknown` result from `submit` as unresolved: leave the batch unsent, log it with its batch reference, and stop. Do not resend it automatically and do not mark it failed: the vendor may already have it.[^engineer]

**Why:** a timeout can follow an accepted batch, and a resend creates duplicate invoices for the partner (see [never-retry-submit.md](never-retry-submit.md)).

**Applies to:** any handling of the `unknown` state, in this client or its callers.

**Instead / how to check:** a person waits for the next 07:00 finance reconciliation; if the vendor has the batch, it appears there with a submission_id. This is a hard rule until the vendor's dedup behaviour is known or a v2 API with idempotency keys exists (the vendor mentioned v2 for "next quarter"; nothing concrete).

**Unknown:** whether the vendor dedupes on our batch reference, and whether it has a status endpoint; nobody uses one (follow-up F01). No test holds this rule (follow-up F11).

[^engineer]: Engineer interview
