---
type: In-flight Change
title: "Do not rely on the batch reference or the vendor's announced v2 to make a resend safe"
description: "Read before using the application batch reference or vendor idempotency to justify resending a batch."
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

Do not treat the application batch reference in the payload, or the vendor's announced v2 API with idempotency keys, as making a resend safe. Do not build on v2 yet.[^engineer]

**Why:** nobody knows whether the vendor deduplicates on the batch reference, or for how long. The v2 API was announced by the vendor for "next quarter"; we have been given no date and no spec.[^engineer]

**Applies to:** any design that would replay a submission and any code written against v2.

**Instead / how to check:** keep the no-resend rules ([no retries](no-retries-on-submit.md), [unknown is not failed](unknown-is-not-failed.md)) until v2 has a spec and the team revisits them; when it lands the replay rules are expected to change.

**Unknown:** whether and how long the vendor deduplicates on the batch reference (follow-up F02).

[^engineer]: Engineer interview
