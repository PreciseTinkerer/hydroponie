# angles.py <carte.kicad_pcb> : track bends sharper than 45 degrees (two segments of the same net, same layer, the only
# ones meeting at a point that is neither a pad nor a via)
import sys, math, collections
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
bb = b.GetBoardEdgesBoundingBox(); OX, OY = mm(bb.GetLeft()), mm(bb.GetTop())
bouts = collections.defaultdict(list)
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_VIA_T or t.GetLength() == 0:
        continue
    for a, o in ((t.GetStart(), t.GetEnd()), (t.GetEnd(), t.GetStart())):
        bouts[(t.GetLayer(), a.x, a.y)].append((t, o))
vias = {(v.GetPosition().x, v.GetPosition().y) for v in b.GetTracks() if v.Type() == pcbnew.PCB_VIA_T}
pads = [p for f in b.GetFootprints() for p in f.Pads()]
n = collections.Counter()
for (c, x, y), l in bouts.items():
    if len(l) != 2 or (x, y) in vias:
        continue
    q = pcbnew.VECTOR2I(x, y)
    if any(p.IsOnLayer(c) and p.HitTest(q) for p in pads):
        continue
    (t1, o1), (t2, o2) = l
    u = (o1.x - x, o1.y - y); w = (o2.x - x, o2.y - y)
    ang = math.degrees(math.acos(max(-1, min(1, (u[0] * w[0] + u[1] * w[1]) / math.hypot(*u) / math.hypot(*w)))))
    virage = 180 - ang
    if virage > 45.5:
        n[round(virage)] += 1
        print(f"{virage:5.1f} deg  {t1.GetNetname():18} {b.GetLayerName(c):5} l={mm(t1.GetWidth()):.2f} @({mm(x)-OX:.2f},{mm(y)-OY:.2f})")
print("total", sum(n.values()), dict(n))
