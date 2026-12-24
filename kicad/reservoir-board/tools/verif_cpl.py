# Check of the JLC placement positions (13/11/2026): each part of fabrication/cpl-jlc.csv is placed with
# the EasyEDA footprint of its LCSC part number, as JLC does (EasyEDA origin at the Mid X / Mid Y point, rotation Rotation),
# and each pad is compared with the same pad on the board. A part rotated wrongly or offset stands out by
# several mm; a gap of a few tenths is only a difference in pad size between the two footprints.
#   python3 outils/verif_cpl.py        (after fabrication.sh; downloads the footprints into travail/jlc, once)
# Fails (code 1) beyond SEUIL. EasyEDA pad numbers differ from KiCad: RENUM table, per LCSC part number.
import csv, json, math, os, subprocess, sys
import pcbnew
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEUIL = 0.5
U = 0.254                                   # EasyEDA unit (10 mil), in mm
RENUM = {"C2297": {"1": "2", "2": "1"}}     # LED: EasyEDA 1 = anode, 2 = cathode; KiCad 1 = cathode
mm = pcbnew.ToMM
b = pcbnew.LoadBoard(os.path.join(ICI, "reservoir-board.kicad_pcb"))
cache = os.path.join(ICI, "travail", "jlc")
os.makedirs(cache, exist_ok=True)
code = {r.strip(): l["LCSC Part #"] for l in csv.DictReader(open(os.path.join(ICI, "fabrication/bom-jlc.csv"), encoding="utf-8"))
        for r in l["Designator"].split(",")}


def empreinte(c):
    f = os.path.join(cache, c + ".json")
    if not os.path.exists(f) or os.path.getsize(f) < 100:
        subprocess.run(["curl", "-s", "-m", "20", "-o", f, f"https://easyeda.com/api/products/{c}/components?version=6.4.19.5"])
    d = json.load(open(f))["result"]["packageDetail"]
    h = d["dataStr"]["head"]
    ox, oy = float(h["x"]), float(h["y"])
    pads = {}
    for s in d["dataStr"]["shape"]:
        if s.startswith("PAD~"):
            p = s.split("~")
            n = RENUM.get(c, {}).get(p[8], p[8])
            pads.setdefault(n, []).append(((float(p[2]) - ox) * U, (float(p[3]) - oy) * U))
    return d["title"], pads


res = []
for l in csv.DictReader(open(os.path.join(ICI, "fabrication/cpl-jlc.csv"), encoding="utf-8")):
    ref = l["Designator"]
    xc, yc, t = float(l["Mid X"][:-2]), float(l["Mid Y"][:-2]), math.radians(float(l["Rotation"]))
    titre, ep = empreinte(code[ref])
    carte = {}
    for p in b.FindFootprintByReference(ref).Pads():
        if p.GetNumber():          # position file: y up
            carte.setdefault(p.GetNumber(), []).append((mm(p.GetPosition().x), -mm(p.GetPosition().y)))
    e = [(min(math.hypot(xc + dx * math.cos(t) + dy * math.sin(t) - qx, yc + dx * math.sin(t) - dy * math.cos(t) - qy)
              for qx, qy in carte[n]), n) for n, pts in ep.items() if n in carte for dx, dy in pts]
    res.append((max(e) if e else (99.0, "?"), ref, code[ref], titre))
mauvais = [r for r in res if r[0][0] > SEUIL]
for (e, n), ref, c, titre in sorted(res, reverse=True)[:8] + []:
    print(f"  {ref:5s} {c:10s} {e:5.2f} mm (pastille {n})  [{titre}]")
print(f"CPL contre EasyEDA : {len(res)} composants, {len(mauvais)} au-dela de {SEUIL} mm")
sys.exit(1 if mauvais else 0)
