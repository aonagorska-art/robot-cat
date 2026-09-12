#!/usr/bin/env bash
# Render every leg part to STL and a preview PNG.
#
#   ./cad/build.sh
#
# Needs OpenSCAD:  brew install --cask openscad
#                  apt install openscad
set -euo pipefail
cd "$(dirname "$0")"

PARTS=(coupon adapter thigh calf hip)
mkdir -p stl preview

for p in "${PARTS[@]}"; do
    printf '%-8s ' "$p"
    openscad -D "part=\"$p\"" -o "stl/$p.stl" leg.scad 2>/dev/null
    openscad -D "part=\"$p\"" --viewall --autocenter \
             --imgsize=1000,700 --camera=0,0,0,62,0,210,0 \
             --colorscheme=Tomorrow -o "preview/$p.png" leg.scad 2>/dev/null
    printf 'stl %7s B   png %6s B\n' \
        "$(wc -c < "stl/$p.stl" | tr -d ' ')" \
        "$(wc -c < "preview/$p.png" | tr -d ' ')"
done
