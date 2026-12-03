---
type: Release Constraint
title: "Do not deploy submission changes in the last two working days of the month"
description: "Read before scheduling a release of any change to invoice submission."
tags: [release, finance-recon]
status: draft
x-okf-interview-anchors: ["src/invoices"]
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

Do not deploy changes to invoice submission in the last two working days of the month.[^engineer]

**Why:** finance closes the month on the last working day; this is a team rule.

**Applies to:** releases of anything under `src/invoices/`.

**Instead / how to check:** timing also matters outside month end. The vendor processes batches received before 22:00 UK time on the same day and later ones the next day (a vendor rule), and finance reconciliation runs at 07:00. A change that delays submission can move invoices to the next day's processing.

[^engineer]: Engineer interview
