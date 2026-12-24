#!/bin/sh
# controle.sh : places (carte.py), routes (router.py), then full DRC with parity and remaining faults, bends sharper than
# 45 degrees and ground islands. Result on screen; routing log in travail/main.log.
#   sh outils/controle.sh
cd "$(dirname "$0")/.." || exit 1
O=outils
python3 $O/carte.py 2>&1 | grep -v -e Debug -e assert -e swig | grep -v "^hors carte : U5" | grep -v "empreintes, .* nets"
python3 $O/router.py 2>&1 | grep -v -e Debug -e assert -e swig > travail/main.log
kicad-cli pcb drc --severity-all --schematic-parity --format json -o travail/drc-controle.json reservoir-board.kicad_pcb >/dev/null 2>&1
python3 - <<PY
import json
d = json.load(open("travail/drc-controle.json"))
v, u, p = d.get("violations", []), d.get("unconnected_items", []), d.get("schematic_parity", [])
print("DRC (violations, non connectes, parite) :", len(v), len(u), len(p))
for x in v + p:
    print("  V", x["type"], "|", " ; ".join(i["description"] + " @(%.2f,%.2f)" % (i["pos"]["x"] - 100, i["pos"]["y"] - 50) for i in x.get("items", []))[:210])
for x in u:
    print("  U", " ; ".join(i["description"] + " @(%.1f,%.1f)" % (i["pos"]["x"] - 100, i["pos"]["y"] - 50) for i in x.get("items", []))[:190])
PY
tail -n 5 travail/main.log
python3 $O/angles.py reservoir-board.kicad_pcb 2>&1 | grep -v -e Debug -e assert | tail -n 1
python3 $O/ilots.py reservoir-board.kicad_pcb 2>&1 | grep -v -e Debug -e assert
