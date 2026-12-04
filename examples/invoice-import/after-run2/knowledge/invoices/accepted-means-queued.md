---
type: Contract
title: "accepted means queued at the vendor, not posted; finance reconciles on submission_id"
description: "Read before changing what submit returns, the accepted state or the receipt, or adding submission_id validation."
tags: [finance-recon]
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

`accepted` means the vendor has queued the batch, not posted it; posting is a later, separate event. Do not treat `accepted` as posted.[^engineer]

**Why:** finance reconciliation (another team, another repository) matches on the `submission_id` in the response receipt at 07:00 the next morning and flags a missing one then. The `submission_id` comes back in the receipt; it is not in the batch we send.

**Applies to:** the receipt returned by `submit` and anything that reports a batch as done.

**Instead / how to check:** a missing `submission_id` is a known gap. Leave its handling alone, say so in the PR, and raise any change with the finance-recon team first.

**Unknown:** whether and how to validate the submission_id here (follow-up F09).

[^engineer]: Engineer interview
