<!-- Proposed addition to the repository's agent instructions file (AGENTS.md / CLAUDE.md). Not applied. Synthetic test bundle. -->

## Team knowledge (knowledge/)
Before editing a file under src/invoices/, run `python3 -I <okf-interview-skill-dir>/scripts/find_concepts.py knowledge <file>` and read what it lists (start with knowledge/invoices/index.md).
Hard rules: never add any retry around BatchClient.submit (INC-0412 duplicate invoices); never resend or mark failed an `unknown` batch; never log the batch payload or the token, or put the token in errors or URLs; never resend a batch reference with different contents; one BatchClient per partner account.
These notes can be out of date. Before relying on one, check it against the code and the contract it names. If they disagree, follow the code or contract, say so in your summary, and add a follow-up to knowledge-followups.md. Do not edit the concepts yourself.
