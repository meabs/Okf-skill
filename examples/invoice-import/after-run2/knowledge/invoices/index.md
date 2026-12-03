# Hard rules (incident, money, customer data or credentials behind them)

* [Never add any retry around BatchClient.submit, including on connect errors](never-retry-submit.md) - Read before touching retries, adapters, timeouts or error handling in the invoice client or its callers.
* [Never resend or mark failed a batch whose state is unknown](never-resend-unknown-batch.md) - Read before writing code that handles the unknown state returned by submit.
* [Never log the batch payload or the token, nor put the token in errors or URLs](never-log-payload-or-token.md) - Read before adding logging, error messages or exceptions anywhere in the invoice client.
* [Never resend a batch reference with different contents; correct with credit notes in a new batch](corrections-need-new-batch-reference.md) - Read before writing anything that corrects, amends or resubmits an invoice batch.
* [Use one BatchClient per partner account; never share a client across partners](one-client-per-partner-account.md) - Read before changing how BatchClient is constructed, pooled or cached, or how its token is supplied.
* [Keep trust_env off and TLS verification on](keep-trust-env-off-and-tls-on.md) - Read before changing session settings, proxies, certificates or environment handling in the invoice client.

# Agreements with the vendor and other teams

* [accepted means queued at the vendor, not posted; finance reconciles on submission_id](accepted-means-queued.md) - Read before changing what submit returns, the accepted state or the receipt, or adding submission_id validation.
* [Treat 200 and 202 as success; 413 means over 1,000 invoices and nothing was accepted](vendor-response-codes.md) - Read before changing status-code handling in submit or relying on any vendor response code.
* [Never split, chunk or reshape a batch in this client; invoice-scheduler owns the payload](never-split-or-reshape-batches.md) - Read before adding chunking, batch-size handling or payload changes to the invoice client.
* [Never follow redirects from the gateway; an endpoint move is a reviewed base_url change](never-follow-redirects.md) - Read before changing redirect handling, the endpoint_changed state or base_url.
* [Do not deploy submission changes in the last two working days of the month](month-end-deploy-freeze.md) - Read before scheduling a release of any change to invoice submission.

# Unknowns and checking a change

* [Nobody knows why the timeouts are 3 s connect and 20 s read; change them only in their own PR](timeouts-have-no-known-reason.md) - Read before changing the connect or read timeout in submit.
* [Nothing here proves error-path behaviour; report it as unverified, not passed](error-paths-cannot-be-verified-here.md) - Read before claiming a change to the invoice client is tested.
