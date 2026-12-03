---
type: External Convention
title: "Never resend a batch reference with different contents; correct with credit notes in a new batch"
description: "Read before writing anything that corrects, amends or resubmits an invoice batch."
tags: [duplicates, finance-recon]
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

Never resend an existing batch reference with different contents. Once a batch is accepted it cannot be resubmitted corrected; a correction goes as credit notes in a new batch with a new batch reference.[^engineer]

**Why:** an accepted batch cannot be corrected by resubmitting it; only credit notes in a new batch reverse it.

**Applies to:** any code that amends, corrects or replays a batch, for any partner or region (there are no per-partner differences).

[^engineer]: Engineer interview
