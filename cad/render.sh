#!/usr/bin/env bash
# Render every PD panel part to STL + PNG preview, in parallel, and fail if
# OpenSCAD reports a warning, an error, or a non-manifold mesh.
# Usage: cad/render.sh                         (outputs land in cad/out/)
#        OPENSCAD=/path/to/OpenSCAD.AppImage cad/render.sh
set -euo pipefail

cd "$(dirname "$0")"
OPENSCAD="${OPENSCAD:-$(command -v openscad || ls "$HOME"/AppImages/OpenSCAD*.AppImage 2>/dev/null | head -1)}"
[[ -x "$OPENSCAD" ]] || { echo "OpenSCAD not found; set OPENSCAD=/path/to/openscad" >&2; exit 1; }

# Clean environment: a parent AppImage can leak LD_LIBRARY_PATH/APPDIR into this shell.
run() { env -i HOME="$HOME" PATH=/usr/local/bin:/usr/bin:/bin DISPLAY="${DISPLAY:-}" "$OPENSCAD" "$@"; }

part() {  # printable part: STL (checked) + PNG
  local f=$1 log
  log=$(run -o "out/$f.stl" "$f.scad" 2>&1) || true
  if grep -qE "WARNING|ERROR" <<<"$log" || ! grep -qE "Simple:\s+yes" <<<"$log"; then
    echo "FAIL $f"; grep -E "WARNING|ERROR|Simple:" <<<"$log"; return 1
  fi
  run -o "out/$f.png" --render --imgsize=1400,900 --camera=127,60,10,55,0,215,520 \
    --colorscheme=Tomorrow "$f.scad" >/dev/null 2>&1
  echo "ok   $f -> out/$f.stl"
}

view() {  # wired-up preview (stand-in parts, no STL)
  local png=$1 log; shift
  log=$(run -o "out/$png" "$@" --colorscheme=Tomorrow pd-assembly.scad 2>&1) || { echo "FAIL $png"; return 1; }
  if grep -qE "WARNING|ERROR" <<<"$log"; then
    echo "FAIL $png"; grep -E "WARNING|ERROR" <<<"$log"; return 1
  fi
  echo "ok   out/$png"
}

mkdir -p out
pids=()
for f in pd-panel pd-clamps pd-test; do part "$f" & pids+=($!); done
view pd-assembly.png       --imgsize=1600,1000 --camera=127,50,5,50,0,200,330 & pids+=($!)
view pd-assembly-top.png   --imgsize=1600,800 --projection=o --camera=127,48,0,0,0,0,300 & pids+=($!)
view pd-assembly-front.png --imgsize=1600,900 --camera=127,30,15,65,0,20,330 & pids+=($!)

status=0
for p in "${pids[@]}"; do wait "$p" || status=1; done
exit $status
