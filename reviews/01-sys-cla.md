# Review: gno.land/r/sys/cla

- Reviewer key: rpdev (g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms)
- Source: fetched from onyx-1 via `gnokey query vm/qfile` on 2026-12-17 (cla.gno, admin.gno)
- Verdict: 1 (safe)

## Scope
Signature registry for the Contributor License Agreement.

## Findings
- `Sign(cur, hash)` only records `cur.Previous().Address()`; a caller cannot sign for someone else.
- `Sign` rejects any hash other than `requiredHash`. With enforcement disabled (`requiredHash == ""`)
  `Sign("")` still records the caller, which is harmless.
- The only state-changing admin path, `ProposeNewCLA`, merely builds a GovDAO proposal; the hash and
  URL change only when the DAO executes it. Changing the hash resets all signatures (by design, emits an event).
- No coins are handled.

## Conclusion
No issues found. Safe.
