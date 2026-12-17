#!/bin/sh
# Helper for calling RealmProof with gnokey.
#   NET=local|onyx|mainnet scripts/rp.sh attest <key> <target> <verdict> <evidence-sha256> [note]
#   NET=local|onyx|mainnet scripts/rp.sh revoke <key> <id>
# Keys are expected to have an empty password (testnet keys only).
set -eu
PKG="gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/realmproof"
case "${NET:-onyx}" in
  local) CHAIN=dev;    REMOTE=http://127.0.0.1:26657 ;;
  onyx)  CHAIN=onyx-1; REMOTE=https://rpc.onyx.testnets.gno.land:443 ;;
  mainnet) CHAIN=gnoland-1; REMOTE=https://rpc.gno.land:443 ;;
  *) echo "NET must be local, onyx or mainnet" >&2; exit 1 ;;
esac
cmd=$1; key=$2; shift 2
case "$cmd" in
  attest)
    printf '\n' | gnokey maketx call -pkgpath "$PKG" -func Attest \
      -args "$1" -args "$2" -args "$3" -args "${4:-}" \
      -send 1000000ugnot -gas-fee 100000ugnot -gas-wanted 30000000 \
      -broadcast -chainid "$CHAIN" -remote "$REMOTE" -insecure-password-stdin "$key" ;;
  revoke)
    printf '\n' | gnokey maketx call -pkgpath "$PKG" -func Revoke -args "$1" \
      -gas-fee 100000ugnot -gas-wanted 30000000 \
      -broadcast -chainid "$CHAIN" -remote "$REMOTE" -insecure-password-stdin "$key" ;;
  *) echo "unknown command $cmd" >&2; exit 1 ;;
esac
