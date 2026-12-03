---
type: Constraint
title: "Never follow a redirect from the gateway or send the token to it"
description: "Read before changing redirect handling, base_url, or what callers do with endpoint_changed."
tags: [invoices]
status: draft
x-okf-interview-anchors: ["src/invoices/client.py#BatchClient.submit"]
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

Never follow a gateway redirect or send the Authorization token to a `Location`. When `submit` reports `endpoint_changed`, the caller leaves the batch unsent and logs the state with the application batch reference; do not resend it anywhere.[^engineer]

**Why:** a redirect is not how the partner migrates endpoints. Endpoint changes need the partner integration owner to confirm them, plus a reviewed `base_url` configuration change.[^engineer]

**Applies to:** `endpoint_changed` and `base_url`. There is no queue or hold mechanism in code; "held" means the batch is simply not sent.[^engineer]

**Unknown:** nothing alerts on `endpoint_changed` (it is noticed only in logs), there is no named contact for the partner integration owner, and there is no endpoint-migration runbook (follow-up F05).

[^engineer]: Engineer interview
