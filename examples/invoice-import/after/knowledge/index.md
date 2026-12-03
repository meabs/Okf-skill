---
okf_version: "0.3"
title: "Invoice submission client knowledge (synthetic test)"
description: "Synthetic, unreviewed rules, history and unknowns for the invoice submission client in src/invoices/; read before changing how invoice batches are submitted, retried, logged or verified."
---

**Synthetic test bundle: every concept comes from a simulated engineer interview and is fictional. Do not treat it as real.**

# Areas

* [Invoices](invoices/index.md) - Read before changing anything under `src/invoices/` (BatchClient: retries, timeouts, result states, receipts, redirects, session setup, logging, testing). 12 rules, hard rules first.

To list only the rules for the file or symbol you are about to change, run `find_concepts.py knowledge <path>[#symbol]` from the okf-interview skill. Open questions are tracked outside the bundle in `knowledge-followups.md` at the repository root.
