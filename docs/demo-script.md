# RealmProof: demo video script (≤ 3:00)

Target length **2:45**, leaving 15 s of slack. Record at 1920×1080, browser zoom 110–125 % so tables are
readable. Narration is in English (judges); keep sentences short.

## Before recording

- Browser tab 1: https://onyx.testnets.gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/realmproof
- Browser tab 2: https://onyx.testnets.gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/realmproof:gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/badvault
- Browser tab 3: https://onyx.testnets.gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/realmproof:gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/counter
- Browser tab 4: https://onyx.testnets.gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/guard:gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/badvault
- Terminal in the repo root with `export PATH="$HOME/.gno/bin:$PATH" GNOROOT="$HOME/.gno/src"`,
  font size large, history cleared.
- Editor with `realm/realmproof.gno` open at `func Attest`.
- Optional live tx: have a review file ready, e.g. `reviews/08-users.md`, for `gno.land/r/sys/users`
  (write a real one) and a funded key. If you skip the live tx, use the pre-recorded fallback in scene 5.

## Shot list

| Time | Screen | Show | Narration |
|---|---|---|---|
| 0:00–0:15 | Tab 1 (index) | Hold on the RealmProof index table. | "On gno.land, every realm's code is public, but nobody can tell you whether a realm is safe to use. RealmProof is an on-chain registry where reviewers publish signed security verdicts about realms." |
| 0:15–0:35 | Tab 1, scroll slowly | Point at the columns: attestations, safe, unsafe, score. Point at badvault −2 and avl +1. | "Each row is a realm or package. Reviewers attest safe, warning or unsafe, with a hash of their review notes and a 1 GNOT deposit against spam. The score counts active safe minus unsafe verdicts." |
| 0:35–1:00 | Tab 2 (badvault detail) | Score −2, two unsafe cards, the note text, the evidence hash. Click "Open …/badvault", show its Source tab, point at `SetOwner` with no check. | "Here's an unsafe example: a demo realm we deployed with a deliberate bug. SetOwner has no authorization check. Two independent attesters flagged it, and the evidence hash links to the written review." |
| 1:00–1:20 | Terminal | `shasum -a 256 reviews/04-badvault.md`, then show the same hash on the page (split screen or cut back). | "Anyone can verify the evidence: hash the published review and compare it with what's stored on-chain." |
| 1:20–1:45 | Tab 3 (counter detail) | The revoked ~~#6 safe~~ card and the newer #7 warning. | "Opinions can change. This reviewer first said safe, then revoked it and published a warning instead. The revoked attestation stays visible but no longer counts. One attester holds one active verdict per realm." |
| 1:45–2:15 | Tab 3 → click **➕ Attest in the browser** | gnoweb's Attest form with target prefilled and 1 GNOT send. *Live option:* fill in verdict and hash, sign, refresh the page and show the new card. *Fallback:* show the gnokey command from the README and the tx list in `docs/onyx-deployment.md`. | "There's no separate frontend: the realm's Render function builds these pages, including this attest button, which opens gnoweb's transaction form with the target and deposit prefilled." |
| 2:15–2:35 | Editor: `fixtures/guard/guard.gno` (`IsFlagged`), then browser: `…/guard:…/badvault` → "⛔ refused" and `…/guard:gno.land/r/sys/cla` → "✅ allowed" | Show the 4-line `IsFlagged`, then the two live guard pages. | "And because realms call each other directly, other realms can use it. This guard realm, live on Onyx, reads RealmProof's score on-chain and refuses the flagged realm. No oracle, no indexer." |
| 2:35–2:45 | Terminal | `gno test ./realm/` with `ok` at the end. Then the README "Honest limits" heading. | "Sixteen tests cover every validation rule. The README is explicit about the limits: verdicts are opinions and the evidence lives off-chain. RealmProof: live on Onyx today." |

## Tips

- Don't read hashes aloud. Highlight them with the cursor instead.
- If a tx is slow to appear, cut to the fallback rather than waiting on camera.
- Keep the gnoweb "Community realm" banner visible once; it reinforces that this is real on-chain content.
- Final frame: the live URL as text for 2–3 s.
