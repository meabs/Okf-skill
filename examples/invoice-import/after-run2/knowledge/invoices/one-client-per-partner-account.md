---
type: Constraint
title: "Use one BatchClient per partner account; never share a client across partners"
description: "Read before changing how BatchClient is constructed, pooled or cached, or how its token is supplied."
tags: [credentials]
status: draft
x-okf-interview-anchors: ["src/invoices/client.py#BatchClient.__init__"]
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

Create one `BatchClient` per partner account and never share a client across partners.[^engineer]

**Why:** the token is per partner account (issued by the vendor) and is held on the session, so a shared or pooled client would send one partner's batches with another account's token.

**Applies to:** construction, caching or pooling of `BatchClient`. The token comes from the secrets manager and is injected into the worker at start; ops rotate it quarterly.

**Unknown:** the rotation procedure (follow-up F05).

[^engineer]: Engineer interview
