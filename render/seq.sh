#!/usr/bin/env bash
# Renders the scroll sequences. PYTHON: a Python 3.13 with `pip install bpy==5.3.1`.
# usage: seq.sh bed|potato <out dir>
# Crates: crates.py -- 9 <out dir> 1440 24 all. Close-up: macro.py -- 2.75 <out.png> 1800 40 0
set -u; here="$(cd "$(dirname "$0")" && pwd)"; out="$2"; mkdir -p "$out"
case "$1" in
  bed) n=64; f='print(round(3*t**.95,4),round(-24+44*t,2))'; s=block.py;;
  potato) n=36; f='print(round(3*t**.9,4),round(24-34*t,2))'; s=potato.py;;
esac
for i in $(seq 0 $((n-1))); do
  read -r g r <<<"$(python3 -c "t=$i/($n-1);$f")"
  p="$out/$(printf %02d "$i").png"
  [ -s "$p" ] || "${PYTHON:-python3}" -I "$here/$s" -- "$g" "$p" 1120 24 "$r" >/dev/null 2>&1
done; echo "$1 done"
