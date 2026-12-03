---
type: Decision
title: "Never add retries of any kind around BatchClient.submit"
description: "Read before adding or changing retry, backoff or error handling around invoice submission."
tags: [invoices]
status: draft
x-okf-interview-anchors: ["src/invoices/client.py#BatchClient.submit", "src/invoices/client.py#BatchClient.__init__"]
x-okf-interview-synthetic: true
sources:
  - id: engineer
    resource: "Simulated interview with a synthetic invoice-integration engineer about the invoice submission client (src/invoices/) on 2026-12-03; synthetic test, fictional answers, no recording retained"
    title: "Engineer interview"
  - id: code
    resource: "Git history of the test repository: commits 62e0b3f (added urllib3 Retry on submit) and 1b15f8a (revert, INC-0412), src/invoices/client.py"
    title: "Code evidence"
generated:
  by: "process:okf-interview-test-run"
  at: "2026-12-03T23:21:17+00:00"
---

**Synthetic scenario knowledge from a simulated engineer interview; fictional, unreviewed draft. Do not treat as real.**

Do not add retries around `BatchClient.submit`: not in the session adapter, not with a retry library, not in the caller, and not for connect failures either.[^engineer]

**Why:** Retries on this POST caused INC-0412 in March 2026. The partner gateway returned 504 after it had already accepted a batch, the retry sent it again, and one partner received about 40 duplicate invoices; finance raised credit notes by hand.[^engineer] The retry was added in 62e0b3f and removed in 1b15f8a.[^code] It was reverted the same day as the incident.[^engineer] After that the team decided this client has no retry path at all, because it cannot reliably tell "never left" from "sent, no answer".[^engineer]

**Applies to:** every call path that submits a batch, including callers of `BatchClient`. The gateway is flaky, so retry PRs keep appearing and each looks reasonable.

**Instead / how to check:** if a narrower retry (for example connect-only) seems worth it, raise it as a design change with the team rather than adding it in a PR. See [Never resend a batch whose outcome is unknown](unknown-is-not-failed.md).

[^engineer]: Engineer interview
[^code]: Code evidence
