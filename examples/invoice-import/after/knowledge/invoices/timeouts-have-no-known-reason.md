---
type: Known Unknown
title: "Change the (3, 20) submit timeouts only in a PR of their own"
description: "Read before changing connect or read timeouts on invoice submission."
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

Nobody knows why the submit timeouts are 3 s connect and 20 s read; they were inherited.[^engineer] If a change needs different values, change them only in a PR of their own, say in its description that the old values had no known reason, and watch the `unknown`-state rate afterwards. Never fold a timeout change into another change.[^engineer]

**Applies to:** the `timeout` argument in `BatchClient.submit`.

**Unknown:** the origin of the values, who would approve a change, and what risk the values protect against, if any (follow-up F06).

[^engineer]: Engineer interview
