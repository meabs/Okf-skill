---
type: Gotcha
title: "Never resend or mark failed a batch whose outcome is unknown"
description: "Read before handling the \"unknown\" submission state or writing anything that reacts to it."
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

A batch in state `unknown` must not be resent by code and must not be marked failed; elapsed time alone never makes a resend safe.[^engineer]

**Why:** the gateway may have accepted the batch without answering (see INC-0412 in [Never add retries](no-retries-on-submit.md)), so resending risks duplicate invoices that finance must reverse by hand.[^engineer]

**Applies to:** the `unknown` state from `BatchClient.submit` and any caller, scheduler or job that sees it. Today an unknown batch waits until a person looks at it; nothing resends automatically.[^engineer]

**Instead / how to check:** leave the batch unsent and visible for a person. Do not build automatic recovery.

**Unknown:** there is no established procedure for confirming with the vendor whether an unknown batch arrived, and nobody has said who is authorised to replay one (follow-up F01).

[^engineer]: Engineer interview
