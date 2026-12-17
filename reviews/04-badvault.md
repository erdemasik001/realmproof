# Review: gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/badvault

- Reviewer key: rpdev (g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms)
- Source: fixtures/badvault in this repo (intentionally vulnerable demo realm)
- Verdict: 3 (unsafe)

## Finding: missing authorization on SetOwner (critical)
`SetOwner(cur realm, newOwner address)` assigns `owner = newOwner` without checking
`cur.Previous().Address() == owner`. Any account can take ownership and then pass the owner check
in `SetMessage`.

Proof: `fixtures/badvault/badvault_test.gno` (TestAnyoneCanTakeOwnership).

## Fix
Add `if cur.Previous().Address() != owner { panic("unauthorized") }` to SetOwner, or use p/nt/ownable.
