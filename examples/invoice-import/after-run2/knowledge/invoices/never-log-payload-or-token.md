---
type: Constraint
title: "Never log the batch payload or the token, nor put the token in errors or URLs"
description: "Read before adding logging, error messages or exceptions anywhere in the invoice client."
tags: [credentials, customer-data]
status: draft
x-okf-interview-anchors: ["src/invoices/client.py"]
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

Never log the batch payload or the Authorization header, and never put the token in an error message, an exception or a URL. Batch reference, submission_id, state and HTTP status may be logged.[^engineer]

**Why:** the payload contains partner customer data, and the header carries a live partner token. A logging change that wrote the whole payload had to be stopped; this is a team rule agreed after it.

**Applies to:** all logging, exception text and error reporting in `src/invoices/` and in callers that log what `submit` returns or raises, including `raise_for_status` errors passed upward.

**Unknown:** nothing enforces it; a test or lint should (follow-up F12).

[^engineer]: Engineer interview
