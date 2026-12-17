# Onyx (onyx-1) deployment record

Live registry: https://onyx.testnets.gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/realmproof

RPC: https://rpc.onyx.testnets.gno.land:443 · Deployer: g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms

## Packages

| Package | Height | Tx hash |
|---|---|---|
| gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/counter (deploy-flow gate) | 1922500 | `kq+tLyAP5UqgHkFgv9kddyxaR+hJ5ZGXK4LfLJHLGUk=` |
| gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/realmproof | 1923411 | `NHnV63dpmZkbccpi1x4kG+9tBxXidGB19Z93JaxzzLw=` |
| gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/badvault (intentionally vulnerable fixture) | 1923413 | `nEfLQa7YywQUG0upbyiviCCVi9KewNP53uto8OSb4g4=` |
| gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/guard (imports realmproof, reads Score) | 1923524 | `RL5P4jEV+DLrtWCByjvMibtP+cqk7w1gjRbf9A+bdG0=` |

Onyx uses the `inert` code-submission policy: each package was parked as `inert` and enabled by the
package approver about a minute after `addpkg`.

## Attestation transactions

Attesters: rpdev `g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms`, rpdev2 `g133znj5r3nqv83udzd3k36f0yk9q8c7h73swypf`,
rpdev3 `g1zsfl0gt2xjz4qt87z06xk69hdmtq2zdfgzkzdm`. Each `evidenceHash` is `shasum -a 256` of the file in `reviews/`.

| ID | Action | Attester | Target | Verdict | Evidence file | Height | Tx hash |
|---|---|---|---|---|---|---|---|
| 1 | Attest | rpdev | gno.land/r/sys/cla | 1 safe | reviews/01-sys-cla.md | 1923438 | `oEG0hK1x0CBPm169Jp3s10Sgp1zipJyOZw65uZNCOQA=` |
| 2 | Attest | rpdev2 | gno.land/p/nt/ownable/v0 | 1 safe | reviews/02-ownable.md | 1923440 | `el5nUNXqR5JnblxWALW2TpGAQhoGN8L2l2rYKTtOVN0=` |
| 3 | Attest | rpdev3 | gno.land/p/nt/avl/v0 | 1 safe | reviews/03-avl.md | 1923442 | `yahxRCC4vfYuOYH5SvrJ9ufTG22JmAlmvyQGhVxD+Ls=` |
| 4 | Attest | rpdev | …/badvault | 3 unsafe | reviews/04-badvault.md | 1923444 | `T1ZcxN6RG1HrKh2e/uiWxX1F2RXJDPBIPdrMBImAlXo=` |
| 5 | Attest | rpdev3 | …/badvault | 3 unsafe | reviews/05-badvault-confirm.md | 1923445 | `zwkNzHz2OTquM/AWQnDGJnBD2eiGjWQJBBDAsq3Mpmo=` |
| 6 | Attest | rpdev2 | …/counter | 1 safe | reviews/06-counter.md | 1923447 | `JDA798g7ceL1upCis+ykr1ChV/KStywOFdhhGB/UEDs=` |
| 6 | **Revoke** | rpdev2 | …/counter | – | – | 1923452 | `Cx83GvhZDR2Oq6xnOAn7qhJ8cavlxL/ggDhHR/lVT3g=` |
| 7 | Attest | rpdev2 | …/counter | 2 warning | reviews/07-counter-v2.md | 1923454 | `7tXOdW7ojH/svE5MSdSXKHZ8lkc0/7JWjI9nuymOvio=` |

Rules also verified live (rejected during simulation, so no tx was broadcast and no fee was charged):
- rpdev2 attesting `counter` a second time while #6 was active → `attester already has an active attestation for this target; revoke it first`
- rpdev trying to revoke #6 (owned by rpdev2) → `only the attester can revoke this attestation`

Resulting scores: r/sys/cla +1, p/nt/ownable/v0 +1, p/nt/avl/v0 +1, badvault −2, counter 0 (1 warning, 1 revoked).
