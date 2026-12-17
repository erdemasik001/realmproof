# DoraHacks submission text (copy field by field)

## Name of your Build
RealmProof

## Brief description
Signed, on-chain security attestations for gno.land realms, with per-realm scores rendered in gnoweb and readable by other realms.

## Tags
Gno.land, Security, Smart Contracts, Registry, Developer Tools

## Links
- GitHub Repo: https://github.com/erdemasik001/realmproof
- Website: https://onyx.testnets.gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/realmproof
- Video: https://youtu.be/MwyFmS88JK4

## Description (paste into the editor)

Testnet deployment link: https://onyx.testnets.gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/realmproof
Testnet realm path: gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/realmproof
Demo video: https://youtu.be/MwyFmS88JK4

### The problem
On gno.land every realm's source code is public, but a user about to call a realm, or a realm about to integrate another one, has no shared place to find out whether someone has reviewed that code and what they found.

### What RealmProof does
RealmProof is a single realm that works as a public registry of security reviews:

- **Attest**: anyone reviews a realm or package, then publishes a verdict (✅ safe, ⚠️ warning, ⛔ unsafe), the sha256 of their written review, and a short note. A 1 GNOT deposit is required as a spam guard.
- **Score**: each realm gets a score. Active safe verdicts count +1, unsafe ones count −1, and warnings and revoked verdicts count for neither.
- **Revoke**: attesters can change their minds. Revoked attestations stay visible, so the history is auditable, and the attester can then publish a new verdict.
- **Browse in gnoweb**: `Render()` builds the whole UI with no separate frontend. It provides an index of realms sorted by attestation count, a detail page per realm, and an "Attest in the browser" button that opens gnoweb's transaction form with the target and deposit prefilled.

### Why it fits Gno
1. **Reviewers audit exactly what runs.** Deployed source is on-chain and readable, so there is no gap between a GitHub repo and the deployed bytecode.
2. **A path pins the code.** A package path can't be redeployed (`package already exists`), so an attestation about a path covers one specific, immutable piece of code.
3. **Realms compose.** Other realms can import RealmProof and call `Score()` on-chain, with no oracle and no indexer. Our `guard` realm, also live, does this: it refuses a realm flagged unsafe and allows one with a clean score.

### Live on testnet: real transactions
- 7 attestations by 3 attesters across 5 targets (`r/sys/cla`, `p/nt/ownable/v0`, `p/nt/avl/v0`, our demo realms), covering all three verdicts and including one revoke followed by a re-attestation.
- Every evidence hash is the sha256 of a review file in the repo's `reviews/` folder, so anyone can verify it with `shasum -a 256`.
- The unsafe verdicts target `badvault`, a deliberately vulnerable demo realm we deployed ourselves, so the demo can show a real "unsafe" case without inventing a flaw in someone else's code.
- Full tx list: https://github.com/erdemasik001/realmproof/blob/main/docs/onyx-deployment.md

### Tech
Gno (crossing functions with `cur realm`), `gno.land/p/nt/avl/v0` indexes, `chain/runtime/unsafe.OriginSend` for deposits guarded by `IsUserCall`, `p/moul/txlink` for in-browser tx links, and `p/nt/markdown/sanitize` against markdown injection in notes. 19 tests (`gno test`) cover every validation rule, revoke permissions, scoring, rendering and the cross-realm guard.

### Honest limits
RealmProof records claims, not proofs. The target's code isn't analysed on-chain, evidence hashes are produced off-chain, and attesters are not identity-checked. The README covers this in detail, along with a continuation plan mapped to the Builder Retention criteria.
