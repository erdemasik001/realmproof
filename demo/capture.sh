#!/usr/bin/env bash
# Captures the live gnoweb pages used by demo/build.py (headless Chrome, 1920px wide, dark).
set -euo pipefail
cd "$(dirname "$0")" && mkdir -p frames && cd frames
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
B=https://onyx.testnets.gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms
NS=gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms
shot(){ "$C" --headless=new --disable-gpu --hide-scrollbars --force-dark-mode --window-size=1920,$2 \
  --force-device-scale-factor=1 --virtual-time-budget=8000 --screenshot="$1.png" "$3" >/dev/null 2>&1; echo "$1"; }
shot p01_index 1080 "$B/realmproof"
shot p02_badvault 2000 "$B/realmproof:$NS/badvault"
shot p03_badvault_src 1400 "$B/badvault\$source&file=badvault.gno"
shot p04_counter 2000 "$B/realmproof:$NS/counter"
shot p05_attestform 1600 "$B/realmproof\$help&func=Attest&.send=1000000ugnot&target=gno.land%2Fr%2Fsys%2Fusers"
shot p06_guard_bad 1080 "$B/guard:$NS/badvault"
shot p07_guard_ok 1080 "$B/guard:gno.land/r/sys/cla"
shot p08_guard_src 1400 "$B/guard\$source&file=guard.gno"
