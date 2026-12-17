#!/bin/sh
# Deploy RealmProof packages and wait until the package approver enables them.
#   NET=onyx|mainnet scripts/deploy.sh <key> [package...]
# Packages (default: realmproof guard badvault): realmproof=realm/, guard=fixtures/guard, badvault=fixtures/badvault
# Storage costs 100 ugnot per byte on both networks; -max-deposit caps it per package.
set -eu
NS="gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms"
case "${NET:-onyx}" in
  onyx)    CHAIN=onyx-1;    REMOTE=https://rpc.onyx.testnets.gno.land:443; WEB=https://onyx.testnets.gno.land ;;
  mainnet) CHAIN=gnoland-1; REMOTE=https://rpc.gno.land:443;              WEB=https://gno.land ;;
  *) echo "NET must be onyx or mainnet" >&2; exit 1 ;;
esac
key=$1; shift
pkgs=${*:-realmproof guard badvault}
cd "$(dirname "$0")/.."
for name in $pkgs; do
  case $name in
    realmproof) dir=realm ;;
    guard)      dir=fixtures/guard ;;
    badvault)   dir=fixtures/badvault ;;
    counter)    dir=gate/counter ;;
    *) echo "unknown package $name" >&2; exit 1 ;;
  esac
  echo "== deploying $NS/$name from $dir to $CHAIN"
  printf '\n' | gnokey maketx addpkg -pkgpath "$NS/$name" -pkgdir "$dir" \
    -gas-fee 200000ugnot -gas-wanted 80000000 -max-deposit 15000000ugnot \
    -broadcast -chainid "$CHAIN" -remote "$REMOTE" -insecure-password-stdin "$key" \
    | grep -E "OK|GAS USED|HEIGHT|TX HASH|STORAGE|TOTAL" || { echo "deploy of $name failed" >&2; exit 1; }
done
echo "== waiting for approval (code_submission_policy=inert)"
for name in $pkgs; do
  i=0
  while :; do
    st=$(gnokey query vm/qpkgmeta_json -data "$NS/$name" -remote "$REMOTE" | grep -o '"status":"[a-z]*"' || true)
    echo "$(date +%T) $name $st"
    [ "$st" = '"status":"live"' ] && { echo "   $WEB/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms/$name"; break; }
    i=$((i+1)); [ $i -ge 30 ] && { echo "$name still not live after 10 min; ask in Discord" >&2; break; }
    sleep 20
  done
done
