---
type: External Convention
title: "Treat 200 and 202 as success; 413 means over 1,000 invoices and nothing was accepted"
description: "Read before changing status-code handling in submit or relying on any vendor response code."
tags: [vendor-contract]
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

Treat 200 and 202 as success; production normally returns 202 and occasionally 200, and the vendor spec says either comes with a JSON body holding a non-empty `submission_id`. A 413 means the batch is over the vendor cap of 1,000 invoices and nothing was accepted. A 429 means slow down.[^engineer]

**Why:** the sandbox only ever returns 202, so it never exercises a 200 or any error code.

**Applies to:** status handling in `BatchClient.submit`.

**Instead / how to check:** the truth is the vendor's PDF spec v1.4 on their partner portal. It is not in the repository and lists only 200, 202 and a generic 4xx/5xx error.

**Unknown:** whether a duplicate or "already received" code exists (none has been seen), and the actual 429 rate limit. Do not invent handling for either (follow-up F01, F02, F03, F13).

[^engineer]: Engineer interview
