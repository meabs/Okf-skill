---
type: Constraint
title: "Use one BatchClient per partner account; never share one across partners"
description: "Read before caching, pooling or reusing BatchClient instances."
tags: [invoices]
status: draft
x-okf-interview-anchors: ["src/invoices/client.py#BatchClient.__init__"]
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

Create one `BatchClient` per partner account and never share an instance across partners.[^engineer]

**Why:** the token is per partner account and lives on the session, so a shared client would submit one partner's invoices under another partner's identity.[^engineer]

**Applies to:** any caching, pooling or dependency-injection of `BatchClient`.

[^engineer]: Engineer interview
