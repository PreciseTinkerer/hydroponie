# Schematic view of a board: footprint outlines, pads, top (red) and bottom (blue) tracks, vias.
#   python3 outils/vue_pistes.py <carte.kicad_pcb> <sortie.svg> [dessus|dessous|tout] [chevelu] [net=NOM,NOM2]
# "chevelu": also draws, in green, the minimum spanning tree of the pads of each net except grounds (unrouted board).
# "net=...": these nets in bright colour, the rest in light grey.
# Hatched keepout zones: red = antenna (no copper, no part), orange = top, blue = bottom.
# "masses": tinted ground planes, GND in blue, GNDPWR in yellow. "orange=U5:+3V3": pads of a net in orange;
# "bleu=U5:5,6", "vert=", "jaune=", "violet=": chosen pads in this colour;
# "numeros=U5": pad numbers.
import sys, math
import pcbnew

PCB, SORTIE = sys.argv[1:3]
MODE = next((a for a in sys.argv[3:] if a in ("dessus", "dessous", "tout")), "tout")
CHEVELU = "chevelu" in sys.argv
SEL = next((a[4:].split(",") for a in sys.argv[3:] if a.startswith("net=")), None)
# "orange=REF:NET,NET2": pads of these nets in bright orange (REF optional: only on this part)
ORANGE = [(None, x) if ":" not in x else tuple(x.split(":", 1)) for a in sys.argv[3:] if a.startswith("orange=") for x in a[7:].split(",")]
# "bleu=REF:1,2,3" (or vert=, jaune=, violet=, rouge=): these pads (numbers) of this part in this colour
TEINTES = {"bleu": "#1e6fff", "vert": "#1fa64a", "jaune": "#f5d000", "violet": "#9b3fd1", "rouge": "#ff1a1a"}
CHOIX = {(a.split("=")[1].split(":")[0], n): TEINTES[a.split("=")[0]] for a in sys.argv[3:] if a.split("=")[0] in TEINTES
         for n in a.split("=")[1].split(":")[1].split(",")}
b = pcbnew.LoadBoard(PCB)
bb = b.GetBoardEdgesBoundingBox()
OX, OY = pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop())
L, H = pcbnew.ToMM(bb.GetWidth()), pcbnew.ToMM(bb.GetHeight())
E = 20                                                     # pixels per mm
mm = pcbnew.ToMM


def X(v): return (mm(v) - OX + 3) * E
def Y(v): return (mm(v) - OY + 3) * E


def choisi(n): return SEL is None or any(n == k or n == "/" + k for k in SEL)


s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{(L + 6) * E:.0f}" height="{(H + 6) * E:.0f}" '
     f'font-family="sans-serif"><rect width="100%" height="100%" fill="white"/>',
     f'<rect x="{3 * E}" y="{3 * E}" width="{L * E}" height="{H * E}" fill="#f4f1e4" stroke="black" stroke-width="2"/>']
for k in range(0, int(L) + 1, 10):
    s.append(f'<text x="{(k + 3) * E}" y="{2.2 * E}" font-size="22" text-anchor="middle">{k}</text>')
    s.append(f'<line x1="{(k + 3) * E}" y1="{3 * E}" x2="{(k + 3) * E}" y2="{(H + 3) * E}" stroke="#ddd"/>')
for k in range(0, int(H) + 1, 10):
    s.append(f'<text x="{1.5 * E}" y="{(k + 3) * E + 8}" font-size="22" text-anchor="middle">{k}</text>')
    s.append(f'<line x1="{3 * E}" y1="{(k + 3) * E}" x2="{(L + 3) * E}" y2="{(k + 3) * E}" stroke="#ddd"/>')

COUL = {pcbnew.F_Cu: "#d0342c", pcbnew.B_Cu: "#2456c9", pcbnew.In1_Cu: "#2e9d4f", pcbnew.In2_Cu: "#b08a1c"}
VOIR = {"dessus": [pcbnew.F_Cu], "dessous": [pcbnew.B_Cu], "tout": [pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.F_Cu]}[MODE]
MASSES = ("GND", "GNDPWR")

if SEL:                                                    # copper zones of the chosen nets (outline)
    for z in b.Zones():
        if z.GetIsRuleArea() or not choisi(z.GetNetname()) or z.GetLayer() not in VOIR:
            continue
        o = z.Outline()
        pts = " ".join(f"{X(o.CVertex(i).x):.1f},{Y(o.CVertex(i).y):.1f}" for i in range(o.TotalVertices()))
        s.append(f'<polygon points="{pts}" fill="{COUL[z.GetLayer()]}" opacity="0.25" stroke="{COUL[z.GetLayer()]}"/>')

if "masses" in sys.argv:                                   # ground planes (In2): GND in blue, GNDPWR in yellow
    TEINTE = {"GND": "#3fa7d6", "GNDPWR": "#f2b233"}
    for z in b.Zones():
        if z.GetIsRuleArea() or z.GetNetname() not in TEINTE or z.GetLayer() != pcbnew.In2_Cu:
            continue
        o = z.Outline()
        pts = " ".join(f"{X(o.CVertex(i).x):.1f},{Y(o.CVertex(i).y):.1f}" for i in range(o.TotalVertices()))
        s.append(f'<polygon points="{pts}" fill="{TEINTE[z.GetNetname()]}" opacity="0.22" '
                 f'stroke="{TEINTE[z.GetNetname()]}" stroke-width="2"/>')
    s.append(f'<text x="{4 * E}" y="{(H + 5.2) * E}" font-size="22" fill="#1f7fb0">bleu : GND (commande)</text>'
             f'<text x="{40 * E}" y="{(H + 5.2) * E}" font-size="22" fill="#c98a10">jaune : GNDPWR (puissance)</text>')

# Keepout zones (rules): hatched. Red: no copper or part (ESP32 antenna), on all layers;
# orange: keepout on top (screw heads, fiducials, under L1); blue: keepout on the bottom (whole planes).
s.append('<defs>'
         '<pattern id="h_rouge" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
         '<rect width="14" height="14" fill="#e53935" opacity="0.18"/><line x1="0" y1="0" x2="0" y2="14" stroke="#e53935" stroke-width="5" opacity="0.5"/></pattern>'
         '<pattern id="h_orange" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
         '<line x1="0" y1="0" x2="0" y2="12" stroke="#ef8a17" stroke-width="3" opacity="0.6"/></pattern>'
         '<pattern id="h_bleu" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">'
         '<line x1="0" y1="0" x2="0" y2="12" stroke="#2456c9" stroke-width="2" opacity="0.45"/></pattern></defs>')
for z in [z for fp in b.GetFootprints() for z in fp.Zones()] + list(b.Zones()):
    if not z.GetIsRuleArea():
        continue
    o = z.Outline()
    pts = " ".join(f"{X(o.CVertex(i).x):.1f},{Y(o.CVertex(i).y):.1f}" for i in range(o.TotalVertices()))
    couches = z.GetLayerSet()
    if couches.Contains(pcbnew.F_Cu) and couches.Contains(pcbnew.B_Cu):
        motif, trait = "h_rouge", "#e53935"
    elif couches.Contains(pcbnew.B_Cu):
        motif, trait = "h_bleu", "#2456c9"
    else:
        motif, trait = "h_orange", "#ef8a17"
    if MODE == "dessus" and motif == "h_bleu" or MODE == "dessous" and motif == "h_orange":
        continue
    s.append(f'<polygon points="{pts}" fill="url(#{motif})" stroke="{trait}" stroke-width="2" stroke-dasharray="8,5"/>')

for fp in b.GetFootprints():
    fp.BuildCourtyardCaches()
    c = fp.GetCourtyard(pcbnew.F_CrtYd if not fp.IsFlipped() else pcbnew.B_CrtYd).BBox()
    if c.GetWidth() <= 0:
        c = fp.GetBoundingBox(False, False)
    s.append(f'<rect x="{X(c.GetLeft()):.1f}" y="{Y(c.GetTop()):.1f}" width="{mm(c.GetWidth()) * E:.1f}" '
             f'height="{mm(c.GetHeight()) * E:.1f}" fill="none" stroke="{"#2456c9" if fp.IsFlipped() else "#777"}" stroke-width="1.5"/>')
    for p in fp.Pads():
        pb = p.GetBoundingBox()
        masse = p.GetNetname() in MASSES
        traversant = p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH
        coul = "#9c9c9c" if masse else ("#c08a2a" if traversant else "#e39a93")
        if SEL:
            coul = "#d0342c" if choisi(p.GetNetname()) else "#d8d8d8"
        orange = any(p.GetNetname().lstrip("/") == n and (r is None or fp.GetReference() == r) for r, n in ORANGE)
        if orange:
            coul = "#ff8c00"
        if (fp.GetReference(), p.GetNumber()) in CHOIX:
            coul, orange = CHOIX[(fp.GetReference(), p.GetNumber())], True
        s.append(f'<rect x="{X(pb.GetLeft()):.1f}" y="{Y(pb.GetTop()):.1f}" width="{mm(pb.GetWidth()) * E:.1f}" '
                 f'height="{mm(pb.GetHeight()) * E:.1f}" fill="{coul}" opacity="{1 if orange else 0.8}"'
                 + (' stroke="#b35a00" stroke-width="2"' if orange else '') + '/>')

# "numeros=U5": number of each pad of the part, small, on the outside (grounds and centre pad excluded)
for ref in [x for a in sys.argv[3:] if a.startswith("numeros=") for x in a[8:].split(",")]:
    fp = b.FindFootprintByReference(ref)
    cx, cy = mm(fp.GetPosition().x), mm(fp.GetPosition().y)
    vus = set()
    for p in fp.Pads():
        n = p.GetNumber()
        if not n or n in vus:
            continue
        px, py = mm(p.GetPosition().x), mm(p.GetPosition().y)
        if abs(px - cx) < 3.5 and abs(py - cy) < 3.5 or p.GetNetname() in MASSES:
            continue
        vus.add(n)
        dx, dy = px - cx, py - cy          # toward the outside of the part
        if abs(dx) > abs(dy):
            tx, ty, ancre = px + (0.9 if dx > 0 else -0.9), py, "start" if dx > 0 else "end"
        else:
            tx, ty, ancre = px, py + (1.1 if dy > 0 else -1.1), "middle"
        lg = 0.42 * len(n) + 0.15
        x0 = tx - (0 if ancre == "start" else lg if ancre == "end" else lg / 2)
        s.append(f'<rect x="{(x0 - OX + 3) * E:.1f}" y="{(ty - OY + 3) * E - 6:.1f}" width="{lg * E:.1f}" height="12" '
                 f'fill="white" opacity="0.85" rx="2"/>')
        s.append(f'<text x="{(tx - OX + 3) * E:.1f}" y="{(ty - OY + 3) * E + 4:.1f}" font-size="11" fill="#111" '
                 f'text-anchor="{ancre}" font-weight="bold">{n}</text>')

for couche in VOIR:
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T or t.GetLayer() != couche:
            continue
        masse = t.GetNetname() in MASSES
        coul = "#555" if masse else COUL[couche]
        if SEL and not choisi(t.GetNetname()):
            coul = "#cfcfcf"
        s.append(f'<line x1="{X(t.GetStart().x):.1f}" y1="{Y(t.GetStart().y):.1f}" x2="{X(t.GetEnd().x):.1f}" '
                 f'y2="{Y(t.GetEnd().y):.1f}" stroke="{coul}" '
                 f'stroke-width="{mm(t.GetWidth()) * E:.1f}" stroke-linecap="round" opacity="0.75"/>')
    for g in b.GetDrawings():          # teardrops: copper polygons carrying a net (router.py)
        if g.GetClass() != "PCB_SHAPE" or g.GetLayer() != couche or g.GetShape() != pcbnew.SHAPE_T_POLY:
            continue
        o = g.GetPolyShape().Outline(0)
        pts = " ".join(f"{X(o.CPoint(i).x):.1f},{Y(o.CPoint(i).y):.1f}" for i in range(o.PointCount()))
        coul = "#cfcfcf" if SEL and not choisi(g.GetNetname()) else COUL[couche]
        s.append(f'<polygon points="{pts}" fill="{coul}" opacity="0.75"/>')
for t in b.GetTracks():
    if t.Type() != pcbnew.PCB_VIA_T:
        continue
    masse = t.GetNetname() in MASSES
    coul = "#bbb" if masse else "#111"
    if SEL and not choisi(t.GetNetname()):
        coul = "#e6e6e6"
    s.append(f'<circle cx="{X(t.GetPosition().x):.1f}" cy="{Y(t.GetPosition().y):.1f}" '
             f'r="{mm(t.GetWidth(pcbnew.F_Cu)) * E / 2:.1f}" fill="{coul}" stroke="black" stroke-width="1"/>')

if CHEVELU:
    nets = {}
    for fp in b.GetFootprints():
        for p in fp.Pads():
            n = p.GetNetname()
            if n and n not in MASSES:
                nets.setdefault(n, []).append((X(p.GetPosition().x), Y(p.GetPosition().y)))
    for n, pts in nets.items():
        fait, reste = [pts[0]], pts[1:]
        while reste:
            d, a, q = min((math.dist(a, q), a, q) for a in fait for q in reste)
            s.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="#1a7a3a" stroke-width="1.6" opacity="0.7"/>')
            fait.append(q)
            reste.remove(q)

for fp in b.GetFootprints():
    p = fp.GetPosition()
    ref = fp.GetReference()
    if ref.startswith(("H", "FID")):
        continue
    s.append(f'<text x="{X(p.x):.1f}" y="{Y(p.y) + 6:.1f}" font-size="17" text-anchor="middle" fill="black" '
             f'stroke="white" stroke-width="3" paint-order="stroke">{ref}</text>')
s.append("</svg>")
ZONE = next((a[5:].split(",") for a in sys.argv[3:] if a.startswith("zone=")), None)
if ZONE:                                                   # zone=x0,y0,x1,y1 (mm, board): zoomed view
    zx0, zy0, zx1, zy1 = [float(v) for v in ZONE]
    k = min(2000 / ((zx1 - zx0) * E), 1300 / ((zy1 - zy0) * E))
    s[0] = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{(zx1 - zx0) * E * k:.0f}" height="{(zy1 - zy0) * E * k:.0f}" '
            f'viewBox="{(zx0 + 3) * E} {(zy0 + 3) * E} {(zx1 - zx0) * E} {(zy1 - zy0) * E}" font-family="sans-serif">'
            f'<rect x="-9999" y="-9999" width="99999" height="99999" fill="white"/>')
open(SORTIE, "w").write("\n".join(s))
print(SORTIE, f"{(L + 6) * E:.0f} x {(H + 6) * E:.0f}")
