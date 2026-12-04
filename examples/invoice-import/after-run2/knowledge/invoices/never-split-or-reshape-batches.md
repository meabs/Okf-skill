---
type: Release Constraint
title: "Never split, chunk or reshape a batch in this client; invoice-scheduler owns the payload"
description: "Read before adding chunking, batch-size handling or payload changes to the invoice client."
tags: [cross-repo]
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

This client must never split, chunk or reshape a batch; it passes the payload through as given.[^engineer]

**Why:** the invoice-scheduler repository (same team) builds the payload and already chunks to the vendor cap of 1,000 invoices per batch. Chunking here was once attempted and stopped.

**Applies to:** batch size handling and payload shape in `submit`.

**Instead / how to check:** a payload field change goes into invoice-scheduler first; this client follows. A 413 points at the scheduler, not at this client.

[^engineer]: Engineer interview
