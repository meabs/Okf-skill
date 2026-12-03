---
type: History
title: "Never add any retry around BatchClient.submit, including on connect errors"
description: "Read before touching retries, adapters, timeouts or error handling in the invoice client or its callers."
tags: [duplicates, incident]
status: draft
x-okf-interview-anchors: ["src/invoices/client.py#BatchClient.__init__", "src/invoices/client.py#BatchClient.submit"]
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

Do not add a retry of any kind around `BatchClient.submit`: no urllib3 `Retry` or `HTTPAdapter` on the session, no retry loop in callers, and no connect-only retry either. The client cannot reliably tell "never sent" from "sent and no answer".[^engineer]

**Why:** Retries on the POST were added in 62e0b3f and reverted in 1b15f8a.[^code] In March 2026 the gateway returned 504 after it had accepted a batch, the retry sent it again, and one partner received about 40 duplicate invoices; finance raised credit notes by hand (INC-0412, recorded only in the incident channel).[^engineer]

**Applies to:** every path that can cause a second POST of the same batch, in this client or in its callers.

**Instead / how to check:** a failed or timed-out submit ends as a state for a person to resolve (see [never-resend-unknown-batch.md](never-resend-unknown-batch.md)). A connect-only retry would be a design change for the team, not a PR.

**Unknown:** no test fails if a retry is mounted again (follow-up F10).

[^engineer]: Engineer interview
[^code]: src/invoices/client.py history: 62e0b3f added the retries, 1b15f8a reverted them
