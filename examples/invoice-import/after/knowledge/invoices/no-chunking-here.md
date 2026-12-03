---
type: Constraint
title: "Do not add batch chunking to the invoice client"
description: "Read before handling batch size or HTTP 413 in invoice submission."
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

Do not split batches in this client.[^engineer]

**Why:** the vendor caps a batch at 1,000 invoices and answers 413 above that; chunking already happens upstream in the scheduler, which lives in a different repository.[^engineer]

**Instead / how to check:** a 413 points at the upstream scheduler, not at this client.

[^engineer]: Engineer interview
