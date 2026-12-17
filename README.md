<p align="center"><img src="docs/logo/realmproof-wordmark.png" alt="RealmProof" width="600"></p>

# RealmProof

**Signed, on-chain security attestations for gno.land realms and packages.**

Anyone can review a realm's source, publish a verdict (✅ safe / ⚠️ warning / ⛔ unsafe) together with
the sha256 of their review notes, and back it with a small deposit. RealmProof keeps a score per realm
and renders a browsable directory directly in gnoweb, with no separate frontend.

- **Live on Onyx testnet:** https://onyx.testnets.gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/realmproof
- **Package path:** `gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/realmproof` (chain-id `onyx-1`)
- **Demo video (2:40):** https://youtu.be/MwyFmS88JK4
- **Submission:** Gnome Tavern Hackathon (gno.land × DoraHacks)

![index](docs/index.png)

## Why this makes sense on Gno

Gno gives a review registry three properties that are hard to get elsewhere:

1. **The reviewed code is the deployed code.** Every realm's source is on-chain and readable
   (`gnokey query vm/qfile`, or the *Source* tab in gnoweb). A reviewer audits exactly what runs, not a
   GitHub repo that may differ from the deployed bytecode.
2. **A path pins the code.** A package path cannot be redeployed: a second `addpkg` to the same path
   fails with `package already exists` (we checked this on Onyx). So an attestation about
   `gno.land/r/foo/bar` is an attestation about one specific, immutable piece of code. New versions
   live at new paths, so they need fresh attestations.
3. **Realms can reference each other.** Realms import and call other realms directly. Any realm can
   read RealmProof's verdicts on-chain and act on them, with no oracle and no indexer. The
   [`guard`](fixtures/guard) realm in this repo does exactly that and is **live on Onyx**:

   ```go
   import "gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/realmproof"

   func IsFlagged(target string) bool {
       _, negative := realmproof.Score(target)
       return negative > 0
   }
   ```

   - [guard:…/badvault](https://onyx.testnets.gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/guard:gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/badvault) → ⛔ refused (score +0 / −2)
   - [guard:gno.land/r/sys/cla](https://onyx.testnets.gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/guard:gno.land/r/sys/cla) → ✅ allowed (score +1 / −0)

Finally, `Render()` turns the registry into a website: the index, the per-realm pages and a
"➕ Attest in the browser" button (a gnoweb transaction link with the target prefilled) are all
produced by the realm itself.

## How it works

| Step | What happens |
|---|---|
| 1. Review | Read the target's on-chain source. Write your findings to a file. |
| 2. Hash | `shasum -a 256 review.md` → 64 hex chars. Keep or publish the file. |
| 3. Attest | Call `Attest(target, verdict, evidenceHash, note)` sending **1 GNOT** (`1000000ugnot`). |
| 4. Score | Active ✅ safe = +1, active ⛔ unsafe = −1. ⚠️ warning and revoked attestations count for neither. |
| 5. Change your mind | `Revoke(id)`, then attest again. The old attestation stays visible, marked revoked. |

Anyone can verify an attestation by hashing the published review and comparing it with the
`evidenceHash` stored on-chain.

### Rules (all enforced on-chain and covered by tests)

| Rule | Error |
|---|---|
| `target` starts with `gno.land/r/` or `gno.land/p/`, has a non-empty remainder, ≤ 256 chars, only `a-z A-Z 0-9 / _ - .` | `target must start with gno.land/r/ or gno.land/p/` |
| `verdict` is 1 (safe), 2 (warning) or 3 (unsafe) | `verdict must be 1 (safe), 2 (warning) or 3 (unsafe)` |
| `evidenceHash` is exactly 64 chars of `[0-9a-f]` | `evidenceHash must be 64 lowercase hex characters` |
| `note` ≤ 280 chars | `note must be at most 280 characters` |
| Deposit ≥ `MinDeposit` = **1,000,000 ugnot (1 GNOT)** | `deposit below minimum of 1000000ugnot` |
| `Attest` must be called directly by a user (not via another realm), because the deposit is read from `OriginSend` | `attest must be called directly by a user` |
| One active attestation per (attester, target); revoke before replacing it | `attester already has an active attestation for this target; revoke it first` |
| Only the attester can revoke | `only the attester can revoke this attestation` |
| An attestation can be revoked once | `attestation already revoked` |

Design choices:
- **Deposits are not refunded** on revoke. They stay in the realm as a spam cost.
- **Revoked attestations are kept and shown**, so changes of opinion stay auditable.
- The target charset is stricter than "starts with gno.land/r/ or /p/" so that targets are always safe
  to embed in markdown links and index keys.

## API

| Function | Kind | Description |
|---|---|---|
| `Attest(cur realm, target string, verdict uint8, evidenceHash string, note string) uint64` | crossing, state-changing, payable | Publish an attestation and return its ID. Send ≥ `1000000ugnot`. |
| `Revoke(cur realm, id uint64)` | crossing, state-changing | Mark your attestation as revoked. |
| `GetAttestations(target string) []Attestation` | read-only | All attestations for `target` (including revoked), oldest first. Returns copies. |
| `Score(target string) (positive int, negative int)` | read-only | Count of active safe and unsafe attestations. |
| `Render(path string) string` | read-only | gnoweb UI: `""` = index, `"gno.land/r/..."` = detail page. |

```go
type Attestation struct {
    ID           uint64
    Target       string  // e.g. "gno.land/r/demo/foo"
    Attester     address
    Verdict      uint8   // 1=safe, 2=warning, 3=unsafe
    EvidenceHash string  // sha256 hex of the off-chain review
    Note         string  // ≤ 280 chars
    Deposit      int64   // ugnot
    CreatedAt    int64   // unix seconds (block time)
    Revoked      bool
}
```

> **Note on the original spec:** it listed `Attest(target, ...)` and `Revoke(id)` without a realm
> parameter. Current Gno requires state-changing exported realm functions to be *crossing
> functions* whose first parameter is `cur realm`. Callers don't pass it explicitly from gnokey or
> gnoweb; from Gno code they call `Attest(cross(cur), ...)`. Likewise `std.Address` is now the builtin
> `address` type, and the `std` package has been replaced by `chain/...` packages.

Storage uses three `avl.Tree` indexes (`gno.land/p/nt/avl/v0`): attestations by zero-padded ID,
target → list of IDs, and target+attester → active ID.

## Live deployment and real transactions

Full record with every tx hash: [docs/onyx-deployment.md](docs/onyx-deployment.md).

| ID | Attester | Target | Verdict | Evidence | Tx hash |
|---|---|---|---|---|---|
| 1 | g1e3r6…d5ms | gno.land/r/sys/cla | ✅ safe | [01-sys-cla.md](reviews/01-sys-cla.md) | `oEG0hK1x0CBPm169Jp3s10Sgp1zipJyOZw65uZNCOQA=` |
| 2 | g133zn…ypf | gno.land/p/nt/ownable/v0 | ✅ safe | [02-ownable.md](reviews/02-ownable.md) | `el5nUNXqR5JnblxWALW2TpGAQhoGN8L2l2rYKTtOVN0=` |
| 3 | g1zsfl…zdm | gno.land/p/nt/avl/v0 | ✅ safe | [03-avl.md](reviews/03-avl.md) | `yahxRCC4vfYuOYH5SvrJ9ufTG22JmAlmvyQGhVxD+Ls=` |
| 4 | g1e3r6…d5ms | …/badvault | ⛔ unsafe | [04-badvault.md](reviews/04-badvault.md) | `T1ZcxN6RG1HrKh2e/uiWxX1F2RXJDPBIPdrMBImAlXo=` |
| 5 | g1zsfl…zdm | …/badvault | ⛔ unsafe | [05-badvault-confirm.md](reviews/05-badvault-confirm.md) | `zwkNzHz2OTquM/AWQnDGJnBD2eiGjWQJBBDAsq3Mpmo=` |
| 6 | g133zn…ypf | …/counter | ✅ safe → **revoked** | [06-counter.md](reviews/06-counter.md) | `JDA798g7ceL1upCis+ykr1ChV/KStywOFdhhGB/UEDs=` / revoke `Cx83GvhZDR2Oq6xnOAn7qhJ8cavlxL/ggDhHR/lVT3g=` |
| 7 | g133zn…ypf | …/counter | ⚠️ warning | [07-counter-v2.md](reviews/07-counter-v2.md) | `7tXOdW7ojH/svE5MSdSXKHZ8lkc0/7JWjI9nuymOvio=` |

`…/badvault` is `gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/badvault`, an **intentionally
vulnerable demo realm** we deployed ourselves (see [fixtures/badvault](fixtures/badvault)) so the
demo can show an honest "unsafe" verdict without inventing a flaw in someone else's realm.

Verify an evidence hash yourself:

```bash
shasum -a 256 reviews/07-counter-v2.md
# 6fb096eb7297139d906bd69f0e638d0d344f6c7e07e2a0b5f37c0a7bdba5fbce, the same value shown on the counter page
```

## Install

Requirements: macOS or Linux (amd64/arm64). Go is not needed when using the prebuilt binaries.

```bash
curl -fsSL https://raw.githubusercontent.com/gnolang/gno/master/misc/install.sh | sh   # gno, gnokey, gnodev, gnoweb → ~/.gno/bin
export PATH="$HOME/.gno/bin:$PATH"
# The prebuilt `gno` binary needs the stdlib sources (GNOROOT). Clone the matching tag once:
git clone --depth 1 --branch v1.9.0 https://github.com/gnolang/gno.git ~/.gno/src
export GNOROOT="$HOME/.gno/src"
```

Tested with gno **v1.9.0** (December 2026).

## Run the tests

```bash
# from the repo root (gnowork.toml links the local packages together)
gno test -v ./realm/              # RealmProof: 16 tests (validation rules, revoke, score, render)
gno test -v ./fixtures/guard/     # another realm importing RealmProof and reading Score
gno test -v ./fixtures/badvault/  # proves the badvault vulnerability
gno test -v ./gate/counter/       # deploy-flow gate realm
```

## Run locally

```bash
cd realm
gnodev local -add-account <your-g1-address>=100000000000ugnot .
# gnoweb: http://127.0.0.1:8888/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/realmproof
```

Then attest from another terminal (`scripts/rp.sh` wraps gnokey; it expects a key with an empty password,
which is fine for local or testnet keys only):

```bash
NET=local scripts/rp.sh attest <key-name> gno.land/r/sys/users 1 "$(shasum -a 256 review.md | cut -d' ' -f1)" "my note"
NET=local scripts/rp.sh revoke <key-name> 1
```

## Use it on Onyx

In the browser: open the [live registry](https://onyx.testnets.gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/realmproof),
pick a realm (or open `…/realmproof:gno.land/r/<any/path>`), click **➕ Attest in the browser**, fill
in the verdict and hash, and sign with your wallet. The 1 GNOT deposit is prefilled.

With gnokey:

```bash
gnokey maketx call -pkgpath gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/realmproof -func Attest \
  -args "gno.land/r/sys/users" -args 1 -args <sha256-of-your-review> -args "short note" \
  -send 1000000ugnot -gas-fee 1000000ugnot -gas-wanted 30000000 \
  -broadcast -chainid onyx-1 -remote https://rpc.onyx.testnets.gno.land:443 <your-key>

# read-only queries
gnokey query vm/qeval -remote https://rpc.onyx.testnets.gno.land:443 \
  -data 'gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/realmproof.Score("gno.land/r/sys/cla")'
```

An `Attest` call uses about 6.5M gas, so `-gas-wanted 30000000` leaves room.

### Deploying your own copy

```bash
gnokey maketx addpkg -pkgpath gno.land/r/<your-g1-address>/realmproof -pkgdir ./realm \
  -gas-fee 10000000ugnot -gas-wanted 80000000 -max-deposit 20000000ugnot \
  -broadcast -chainid onyx-1 -remote https://rpc.onyx.testnets.gno.land:443 <your-key>
```

Edit `realm/gnomod.toml` to match the path. Onyx uses the `inert` code-submission policy: the package
is parked until the package approver enables it (about a minute in our deploys). Check with
`gnokey query vm/qpkgmeta_json -data <pkgpath> -remote …`. Storage locks 100 ugnot per byte, so the
realmproof deploy used ~36M gas.

## Repository layout

```
realm/              RealmProof realm: realmproof.gno (API, storage), render.gno (gnoweb UI), *_test.gno
fixtures/guard/     example realm that imports RealmProof and refuses flagged targets (live on Onyx)
fixtures/badvault/  intentionally vulnerable demo target + test proving the bug
gate/counter/       minimal counter used to prove the deploy flow on Onyx first
gnowork.toml        empty workspace marker so `gno test` resolves the local packages
reviews/            review notes whose sha256 are the on-chain evidence hashes
scripts/rp.sh       gnokey wrapper for attest/revoke (local or Onyx)
docs/               deployment record, demo script, screenshots
```

## Honest limits

RealmProof records **claims**, not proofs. Specifically:

- **The target's code is not verified on-chain.** RealmProof does not read, analyse or execute the
  target realm. A verdict is the attester's opinion. The realm only checks that the target string is
  well-formed; it does not even check that the path exists.
- **`evidenceHash` is produced off-chain.** The chain stores 64 hex characters and nothing else. It
  can't tell whether a review file exists, whether it is any good, or whether the hash matches anything
  until someone publishes the file and others re-hash it. Where the review lives (git, IPFS, a gist)
  is up to the attester.
- **Attesters are not identified or ranked.** An address is just an address. Nothing stops one person
  from using several addresses (Sybil), except the 1 GNOT deposit per attestation. The score is a
  raw count, not a reputation-weighted one.
- **The deposit is a spam fee, not a stake.** It is never slashed for a wrong verdict, and it is never
  refunded.
- **Scores are about a path, and state can still change.** The code at a path is immutable, but a realm
  with admin functions can change its behaviour through its own state after it was reviewed.
- **Testnet only.** Everything here runs on Onyx. Our own demo attestations come from three keys
  controlled by the submitter; they show the mechanics, they are not independent audits.

## Continuation plan

The Gnome Tavern Builder Retention Prize is reviewed at **month 3** and **month 6**. Its criteria are
public, so the plan is written against them directly. Every number below can be read from the chain
(or from our channels), and team-funded wallets are excluded, as the rules require.

| Criterion | Month 3 target | Month 6 target | How we get there |
|---|---|---|---|
| Still live on mainnet | ✅ | ✅ | Registry and `guard` stay deployed. New versions go to new paths; old ones keep working. |
| Active development (≥ 1 release or mainnet deployment per month) | 3 releases | 6 releases | Monthly release train (list below), changelog in `CHANGELOG.md`. |
| Unique users | 50 addresses | 100 addresses | Reviewer onboarding: review template, "how to review a realm" guide, seeded review requests for popular realms. |
| Transactions calling the realm | 500 | 1,500 | Attest / Revoke from reviewers, plus cheap "endorse an attestation" calls (planned v1 feature). |
| Monthly active addresses | 20 | 50 | Monthly "review sprint": a list of new mainnet realms awaiting review, posted each month. |
| Adoption (another project imports or uses it) | ≥ 1 | ≥ 2 | Offer `IsFlagged` / `Score` integration (as in `fixtures/guard`) to launchpads, DEX listings and wallets; open PRs for them. |
| Community size (X / Telegram / Discord) | 200 | 500 | Project account plus the gno.land Discord. Each published review is a shareable post. |
| Community activity | ≥ 2 public updates / month | ≥ 2 public updates / month | One release note and one "realms reviewed this month" digest per month. |

**Release train**
- **Month 1:** mainnet registry and badge. `RenderBadge(target)` returns a one-line markdown badge
  (`RealmProof: +3 / -0`) that realm authors can paste into their own `Render()`. Publish the review
  template and guide, and personally review the most-used `p/nt` packages and `r/sys` realms.
- **Month 2:** v1 at a new path (code is immutable, so it can't be patched in place). Adds paginated
  index rendering, per-attester pages, and filters by verdict.
- **Month 3:** integration month. Land `Score` checks in at least one other project. Submit the
  checkpoint form with deployment link, demo and usage numbers.
- **Months 4–5:** endorsements (others can co-sign an attestation, which adds transactions and
  signal), and optional links from attesters to `r/sys/users` names.
- **Month 6:** reputation-weighted score shown next to the raw count (never replacing it), based on
  how often an attester's verdicts are confirmed by others. Checkpoint form.

Features such as refundable deposits or challenge windows are added only if usage data shows they
are needed. If the month-3 numbers show little outside usage, we will say so in the checkpoint update
and narrow the scope to what reviewers actually used.

## License

[Apache-2.0](LICENSE) for the code in this repository.

RealmProof imports on-chain packages published by [gnolang/gno](https://github.com/gnolang/gno)
(`gno.land/p/nt/avl/v0`, `gno.land/p/nt/markdown/sanitize/v0`, `gno.land/p/moul/txlink/v0`, and test
helpers `p/nt/uassert`, `p/nt/urequire`, `p/nt/testutils`). Those are licensed under the
[GNO Network General Public License](https://gno.land/license); none of their code is copied into this
repository.
