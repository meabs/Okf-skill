# Hard rules: breaking these has caused, or would cause, real damage

* [Never add retries of any kind around BatchClient.submit](no-retries-on-submit.md) - Read before adding or changing retry, backoff or error handling around invoice submission.
* [Never resend or mark failed a batch whose outcome is unknown](unknown-is-not-failed.md) - Read before handling the "unknown" submission state or writing anything that reacts to it.
* [Do not rely on the batch reference or the vendor's announced v2 to make a resend safe](no-dedup-guarantee-yet.md) - Read before using the application batch reference or vendor idempotency to justify resending a batch.
* [Never log the batch payload or the Authorization header](no-payload-or-token-in-logs.md) - Read before adding logging, tracing or error reporting to invoice submission.
* [Never follow a redirect from the gateway or send the token to it](redirect-is-not-a-migration.md) - Read before changing redirect handling, base_url, or what callers do with endpoint_changed.
* [Use one BatchClient per partner account; never share one across partners](one-client-per-partner-account.md) - Read before caching, pooling or reusing BatchClient instances.
* [Keep trust_env off and TLS verification on in the invoice client](keep-trust-env-off.md) - Read before touching proxy, CA, certificate or environment settings of the invoice client session.

# Agreements with other teams and systems

* ["accepted" means queued, not posted; tell finance-recon before changing its meaning](accepted-means-queued.md) - Read before changing the submit result states, the receipt, or anything about submission_id.
* [Do not add batch chunking to the invoice client](no-chunking-here.md) - Read before handling batch size or HTTP 413 in invoice submission.

# Unknowns and how to check a change

* [Change the (3, 20) submit timeouts only in a PR of their own](timeouts-have-no-known-reason.md) - Read before changing connect or read timeouts on invoice submission.
* [Leave the read-body ConnectionError path as it is until someone decides](read-timeout-escapes-unknown.md) - Read before changing exception handling in invoice submission.
* [A green sandbox submit does not test the timeout, 504 or redirect paths](sandbox-proves-nothing-about-errors.md) - Read before claiming a change to invoice submission error handling is tested.
