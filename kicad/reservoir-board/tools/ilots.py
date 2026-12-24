# ilots.py <carte.kicad_pcb> : pieces of the ground zones with no via or through-hole pad of their net (islands)
import sys
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
bb = b.GetBoardEdgesBoundingBox(); OX, OY = mm(bb.GetLeft()), mm(bb.GetTop())
pts = {}
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_VIA_T:
        pts.setdefault(t.GetNetname(), []).append(t.GetPosition())
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
            pts.setdefault(p.GetNetname(), []).append(p.GetPosition())
for z in b.Zones():
    if z.GetIsRuleArea() or z.GetNetname() not in ("GND", "GNDPWR"):
        continue
    for layer in z.GetLayerSet().Seq():
        ps = z.GetFilledPolysList(layer)
        for k in range(ps.OutlineCount()):
            o = ps.Outline(k)
            box = o.BBox()
            n = sum(1 for q in pts.get(z.GetNetname(), []) if ps.Contains(q, k, pcbnew.FromMM(0.05)))
            pads = [f"{f.GetReference()}.{p.GetNumber()}" for f in b.GetFootprints() for p in f.Pads()
                    if p.GetNetname() == z.GetNetname() and p.IsOnLayer(layer) and ps.Contains(p.GetPosition(), k, pcbnew.FromMM(0.05))]
            if n == 0:
                print(f"{z.GetNetname()} {b.GetLayerName(layer)} ilot x {mm(box.GetLeft())-OX:.1f}..{mm(box.GetRight())-OX:.1f} "
                      f"y {mm(box.GetTop())-OY:.1f}..{mm(box.GetBottom())-OY:.1f} aire {o.Area()/1e12:.1f} mm2 pastilles {pads}")
