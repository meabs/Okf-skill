---
type: Constraint
title: "Never log the batch payload or the Authorization header"
description: "Read before adding logging, tracing or error reporting to invoice submission."
tags: [invoices]
status: draft
x-okf-interview-anchors: ["src/invoices/client.py#BatchClient.submit", "src/invoices/client.py#BatchClient.__init__"]
x-okf-interview-synthetic: true
sources:
  - id: engineer
    resource: "Simulated interview with a synthetic invoice-integration engineer about the invoice submission client (src/invoices/) on 2026-12-03; synthetic test, fictional answers, no recording retained"
    title: "Engineer interview"
generated:
  by: "process:okf-interview-test-run"
  at: "2026-12-03T23:21:17+00:00"
---

**Synthetic scenario knowledge from a simulated engineer interview; fictional, unreviewed draft. Do not treat as real.**

Never log the batch payload or the Authorization header. Log only the application batch reference and `submission_id`.[^engineer]

**Why:** invoices contain partner customer data, and the token is a live credential.[^engineer]

**Applies to:** logs, traces, exception messages and error reports from the invoice client and its callers.

[^engineer]: Engineer interview
