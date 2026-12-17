# Review: gno.land/p/nt/ownable/v0

- Reviewer key: rpdev2 (g133znj5r3nqv83udzd3k36f0yk9q8c7h73swypf)
- Source: fetched from onyx-1 via `gnokey query vm/qfile` on 2026-12-17 (ownable.gno)
- Verdict: 1 (safe)

## Findings
- `TransferOwnership` and `DropOwnership` require `rlm.IsCurrent()` and compare
  `rlm.Previous().Address()` with the owner, so the principal cannot be forged by a foreign realm.
- `TransferOwnership` rejects invalid new owner addresses.
- Nil receivers are handled in `OwnedBy` / `Owner`.
- Note for integrators: `DropOwnership` is irreversible; owner-gated functions become unreachable.

## Conclusion
Correct access-control primitive. Safe.
