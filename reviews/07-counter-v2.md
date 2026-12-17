# Review v2: gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/counter

- Reviewer key: rpdev2 (g133znj5r3nqv83udzd3k36f0yk9q8c7h73swypf)
- Supersedes: my previous "safe" attestation (revoked)
- Verdict: 2 (warning)

On a second look, "safe" was too strong for anything that reads the count as a signal:
`Increment` is an unauthenticated crossing function with no rate limit, so any account can inflate
the counter at will. Fine as a demo, but the value must not be trusted as a metric. No funds at risk.
