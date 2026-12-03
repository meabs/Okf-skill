---
type: Decision
title: "Keep trust_env off and TLS verification on"
description: "Read before changing session settings, proxies, certificates or environment handling in the invoice client."
tags: [credentials, network]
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

Keep `trust_env = False` on the session and never turn TLS verification off.[^engineer]

**Why:** production runs on dedicated workers that go directly to the partner's public-CA endpoint. This is deliberate so that a worker image's proxy variables or someone's netrc cannot change the proxy, CA bundle or identity used to send invoices.

**Applies to:** session settings in `BatchClient.__init__` and any new HTTP setup for the gateway. If a proxy or custom CA seems necessary, raise it with the team rather than enabling environment settings.

[^engineer]: Engineer interview
