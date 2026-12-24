#!/bin/sh
# JLCPCB order files for the reservoir board v2: Gerber + drill files (zip), BOM, positions (CPL).
#   sh outils/fabrication.sh
# Refuses to produce anything if the check (DRC, consistency with the schematic) finds an error, a warning or a
# missing connection.
# Writes fabrication/ (versioned: these are the files uploaded to JLC).
set -e
cd "$(dirname "$0")/.."
T=travail; F=fabrication; mkdir -p "$T"
# Is the .kicad_dru read? KiCad 9 ignores it ENTIRELY, silently, on the slightest syntax error (seen on
# 04/11/2026). Copy of the project + a witness rule impossible to meet: it must raise errors.
E="$T/temoin-dru"; rm -rf "$E"; mkdir -p "$E"
cp reservoir-board.kicad_pcb reservoir-board.kicad_pro "$E/"
{ cat reservoir-board.kicad_dru; echo '(rule "temoin" (constraint track_width (min 3mm)))'; } > "$E/reservoir-board.kicad_dru"
kicad-cli pcb drc --format json --severity-error -o "$E/drc.json" "$E/reservoir-board.kicad_pcb" > /dev/null
python3 -c "
import json, sys
n = sum(v['type'] == 'track_width' for v in json.load(open('$E/drc.json'))['violations'])
sys.exit(0 if n else 'reservoir-board.kicad_dru NON LU par KiCad (erreur de syntaxe) : regles JLC non appliquees')"
# All severities (review 3, 13/11/2026): the project classes some JLC rules as warnings (hole to hole, text
# size, silkscreen on copper...); with --severity-error, they passed without blocking
kicad-cli pcb drc --format json --severity-all --schematic-parity -o "$T/drc-fab.json" reservoir-board.kicad_pcb > /dev/null
python3 - "$T/drc-fab.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
n = {k: len(d.get(k, [])) for k in ("violations", "unconnected_items", "schematic_parity")}
print("DRC :", n["violations"], "defaut(s) (erreurs et avertissements),", n["unconnected_items"], "liaison(s) manquante(s),", n["schematic_parity"], "ecart(s) avec le schema")
sys.exit(1 if any(n.values()) else 0)
PY
rm -rf "$F"; mkdir -p "$F/gerber"
kicad-cli pcb export gerbers -o "$F/gerber/" --subtract-soldermask \
  -l F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts reservoir-board.kicad_pcb > /dev/null
kicad-cli pcb export drill -o "$F/gerber/" --format excellon --excellon-units mm --excellon-separate-th reservoir-board.kicad_pcb > /dev/null
(cd "$F/gerber" && zip -q -X ../carte-reservoir-gerber.zip ./*)
# BOM: the one from the schematic, one line per LCSC part number
kicad-cli sch export bom -o "$F/bom-jlc.csv" --fields 'Value,Reference,Footprint,LCSC,${QUANTITY}' \
  --labels 'Comment,Designator,Footprint,LCSC Part #,Qty' --group-by LCSC --ref-range-delimiter '' \
  reservoir-board.kicad_sch > /dev/null
# Positions: parts placed by JLC only (those in the BOM), columns in JLC format
kicad-cli pcb export pos --format csv --units mm --side front -o "$T/pos.csv" reservoir-board.kicad_pcb > /dev/null
python3 - "$T/pos.csv" "$F/bom-jlc.csv" "$F/cpl-jlc.csv" <<'PY'
import csv, math, sys
pos, bom, sortie = sys.argv[1:4]
code = {r.strip(): l["LCSC Part #"] for l in csv.DictReader(open(bom, encoding="utf-8")) for r in l["Designator"].split(",")}
poses = set(code)
lignes = [l for l in csv.DictReader(open(pos, encoding="utf-8")) if l["Ref"] in poses]
# JLC corrections per LCSC part number (review of 04/11/2026): the JLC footprint does not have the KiCad pin 1 or origin.
# Surveyed pad by pad on the EasyEDA footprint of each part number; without them, 7 ICs and 8 connectors placed wrongly.
# part number: (added rotation, (x, y) offset in the KiCad footprint frame, y down, rotated with it)
JLC = {
    "C87080": (180, (0, 0)), "C7484": (180, (0, 0)),                       # SOT-23-6 / -5 "-BR": U1 (C7484: no longer on the board)
    "C130104": (0, (-1.6, 0)), "C99124": (0, (-1.6, 0)),                  # TO-252: Q1 (origin toward the tab; C99124: no longer on the board)
    "C160355": (180, (1.98, 0)), "C157925": (180, (3.75, 0)),             # JST VH 2P / XH 4P right-angle
    "C157928": (180, (2.5, 0)), "C157931": (180, (1.25, 0)),             # XH 3P / 2P right-angle (06/11/2026): centre at mid-row, like the 4P
    "C157972": (180, (8.75, 0)),                                           # JST XH 8P straight: J7
    "C165948": (0, (0, -1.40)),                                            # USB-C HRO: J2
    "C534868": (270, (0, 0)),                                              # PG-TDSO-14 "-BL": U7, U8 (13/11/2026, verif_cpl.py)
    "C68434": (180, (0, 0)),                                               # SWPA5040S: L1, pad numbers (no polarity)
}
with open(sortie, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    for l in sorted(lignes, key=lambda l: l["Ref"]):
        rot = float(l["Rot"])
        dr, (dx, dy) = JLC.get(code[l["Ref"]], (0, (0, 0)))
        t = math.radians(rot)                      # KiCad: board frame y down; position file: y up
        ex, ey = dx * math.cos(t) + dy * math.sin(t), -dx * math.sin(t) + dy * math.cos(t)
        x, y = float(l["PosX"]) + ex, float(l["PosY"]) - ey
        w.writerow([l["Ref"], f"{x:.4f}mm", f"{y:.4f}mm", "Top" if l["Side"] == "top" else "Bottom", f"{(rot + dr) % 360:g}"])
manque = sorted(poses - {l["Ref"] for l in lignes})
print(f"CPL : {len(lignes)} composants" + (f" ; absents de la carte : {manque}" if manque else ""))
sys.exit(1 if manque else 0)
PY
ls -l "$F" | tail -n +2
