#!/bin/sh
# vues.sh [dossier] : track views as PNG (top, bottom, both together), by vue_pistes.py then headless
# Chrome. By default in travail/vues. Red: top, blue: bottom, black dots: signal vias, grey: ground.
#   sh outils/vues.sh [dossier]
cd "$(dirname "$0")/.." || exit 1
D=${1:-travail/vues}; mkdir -p "$D" travail/vues
for m in dessus dessous tout; do
  python3 outils/vue_pistes.py reservoir-board.kicad_pcb travail/vues/$m.svg $m 2>&1 | grep -v -e Debug -e assert > /dev/null
  google-chrome --headless --no-sandbox --disable-gpu --hide-scrollbars --window-size=2120,1420 \
    --screenshot="$D/$m.png" "file://$(realpath travail/vues/$m.svg)" > /dev/null 2>&1
  ls "$D/$m.png"
done
