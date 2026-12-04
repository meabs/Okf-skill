---
type: Decision
title: "Keep trust_env off and TLS verification on in the invoice client"
description: "Read before touching proxy, CA, certificate or environment settings of the invoice client session."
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

Keep `trust_env = False` and keep TLS verification on. Supporting a proxy or a private CA needs a designed change, never environment variables or `verify=False`.[^engineer]

**Why:** the clients run on dedicated production workers with direct access to the partner's public-CA endpoint. Honouring the environment would let a worker image or a developer's netrc silently change the proxy, the CA or the account identity used to submit invoices.[^engineer]

**Applies to:** the session set up in `BatchClient.__init__`.

[^engineer]: Engineer interview
