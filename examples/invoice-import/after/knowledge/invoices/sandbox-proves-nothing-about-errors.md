---
type: Verification
title: "A green sandbox submit does not test the timeout, 504 or redirect paths"
description: "Read before claiming a change to invoice submission error handling is tested."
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

Do not treat a successful vendor-sandbox submit as evidence that error handling works.[^engineer]

**Why:** the vendor sandbox always returns 202 instantly, so nothing run before production exercises a timeout, a 504 or a redirect, and this repository has no tests. A sandbox submit is the only check people run today.[^engineer]

**Applies to:** any change to timeouts, exception handling, redirects or result states in `BatchClient.submit`.

**Instead / how to check:** say in the PR which error paths were not exercised.

**Unknown:** there is no trusted way to exercise these paths before production (follow-up F07).

[^engineer]: Engineer interview
