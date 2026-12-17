# Independent confirmation: badvault

- Reviewer key: rpdev3 (g1zsfl0gt2xjz4qt87z06xk69hdmtq2zdfgzkzdm)
- Target: gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/badvault
- Verdict: 3 (unsafe)

Re-read badvault.gno independently. Confirmed: SetOwner is an unauthenticated crossing function.
Reproduced with `gno test ./fixtures/badvault`: mallory calls SetOwner(mallory), then SetMessage succeeds.
