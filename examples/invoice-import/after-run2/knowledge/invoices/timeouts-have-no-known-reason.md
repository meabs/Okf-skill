---
type: Known Unknown
title: "Nobody knows why the timeouts are 3 s connect and 20 s read; change them only in their own PR"
description: "Read before changing the connect or read timeout in submit."
tags: [timeouts]
status: draft
x-okf-interview-anchors: ["src/invoices/client.py#BatchClient.submit"]
x-okf-interview-synthetic: true
sources:
  - id: engineer
    resource: "Simulated interview with the maintainer of the partner invoice integration about the invoice submission client (src/invoices/) on 2026-12-03; synthetic test, no recording retained"
    title: "Engineer interview"
  - id: code
    resource: "Local repository without a remote: src/invoices/client.py at commit 1b15f8a, and commits 62e0b3f (retries added) and 1b15f8a (retries reverted)"
    title: "Code evidence"
generated:
  by: "process:okf-interview-test-run"
  at: "2026-12-03T23:47:04+00:00"
---

**Synthetic: from a simulated engineer interview; fictional, unreviewed draft.**

Nobody knows why `submit` uses a 3 s connect and 20 s read timeout, or what would break if they changed. Treat the values as unexplained, not as protecting a known constraint.[^engineer]

**Why:** the values have been (3, 20) since the client was added in 62e0b3f, and there is no production override.[^code] The maintainer first remembered them as 5 s and 30 s; the code is right.

**Applies to:** the `timeout` argument in `BatchClient.submit`.

**Instead / how to check:** change them only in their own PR, state that the old values had no known reason, and watch the rate of `unknown` results after release.

**Unknown:** where the values came from (follow-up F04).

[^engineer]: Engineer interview
[^code]: src/invoices/client.py at 62e0b3f and 1b15f8a
