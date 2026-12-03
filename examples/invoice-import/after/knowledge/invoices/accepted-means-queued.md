---
type: Contract
title: "\"accepted\" means queued, not posted; tell finance-recon before changing its meaning"
description: "Read before changing the submit result states, the receipt, or anything about submission_id."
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

`accepted` means the vendor queued the batch for asynchronous processing, not that invoices were posted; completion arrives later as a separate event. Tell the finance-recon team before changing what `accepted` or `submission_id` means.[^engineer]

**Why:** the finance reconciliation job (another team's repository) matches on `submission_id` the next morning and flags any batch without one.[^engineer]

**Applies to:** the `accepted` result and its receipt. The documented contract is HTTP 200 or 202 with a JSON object holding a non-empty `submission_id`. This client does not enforce that today: any 2xx JSON is reported as `accepted`, and the reconciliation job is what catches a missing id.[^engineer] It looks unfinished but is the current, known behaviour.

**Instead / how to check:** do not change the missing-id handling as a side effect of another change; leave it and say so in the PR description. Raise any change to it with the finance-recon team.[^engineer]

**Unknown:** whether this client should reject a receipt without `submission_id` is undecided (follow-up F03).

[^engineer]: Engineer interview
