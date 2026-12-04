---
type: Decision
title: "Never follow redirects from the gateway; an endpoint move is a reviewed base_url change"
description: "Read before changing redirect handling, the endpoint_changed state or base_url."
tags: [network]
status: draft
x-okf-interview-anchors: ["src/invoices/client.py#BatchClient.submit", "src/invoices/client.py#BatchClient.__init__"]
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

Never follow a redirect from the gateway and never update `base_url` from one. A redirect is not how the endpoint moves.[^engineer]

**Why:** an endpoint move is confirmed by the partner integration owner (a role on our partner-management team, not the vendor) and then made as a reviewed `base_url` change, never discovered at run time.

**Applies to:** redirect handling and the `endpoint_changed` state in `submit`, and `base_url` configuration.

**Unknown:** there is no named owner for the role (follow-up F06), and `endpoint_changed` is only visible in logs; nothing alerts on it (follow-up F07).

[^engineer]: Engineer interview
