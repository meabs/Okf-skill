---
type: Known Unknown
title: "Leave the read-body ConnectionError path as it is until someone decides"
description: "Read before changing exception handling in invoice submission."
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

A timeout while reading the response body surfaces as `ConnectionError`, not `Timeout`, so it does not end in the `unknown` state. Do not change that behaviour as a side effect; if your change touches this path, leave it and say so in the PR description.[^engineer]

**Why:** it is undecided whether it should be normalised to `unknown` or left as an error, and either choice changes what callers do with a batch that may have arrived.[^engineer]

**Applies to:** exception handling in `BatchClient.submit`.

**Unknown:** the decision, and who owns it (follow-up F04).

[^engineer]: Engineer interview
