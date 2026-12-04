---
type: Verification
title: "Nothing here proves error-path behaviour; report it as unverified, not passed"
description: "Read before claiming a change to the invoice client is tested."
tags: [testing]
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

No command in this repository proves a change to the error paths. When you change timeout, redirect or status handling, report that behaviour as unverified rather than tested.[^engineer]

**Why:** there are no tests. The sandbox answers 202 instantly and cannot produce timeouts, 504s or other errors, and a sandbox submit needs credentials an agent will not have. Engineers check error paths by hand against a local stub server that is not committed.

**Applies to:** all of `src/invoices/`. There is no exemplar to copy: this is the only outbound client in the repository.

**Unknown:** a committed stub or test harness would make this checkable (follow-up F08).

[^engineer]: Engineer interview
