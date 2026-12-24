# bilan_pistes.py <carte.kicad_pcb> [detail] : lengths per layer, vias, nets fully on top, and per net with "detail"
import sys, collections
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
MASSES = ("GND", "GNDPWR")
lon = collections.defaultdict(float); seg = collections.Counter()
par = collections.defaultdict(lambda: [0.0, 0.0]); vias = collections.Counter()
for t in b.GetTracks():
    n = t.GetNetname()
    if t.Type() == pcbnew.PCB_VIA_T:
        vias[n] += 1
        continue
    c = b.GetLayerName(t.GetLayer()); l = pcbnew.ToMM(t.GetLength())
    lon[c] += l; seg[c] += 1
    par[n][0 if c == "F.Cu" else 1] += l
vm = sum(v for n, v in vias.items() if n in MASSES); vs = sum(vias.values()) - vm
sig = [n for n in par if n not in MASSES]
print(f"couches {b.GetCopperLayerCount()} ; segments " + " / ".join(f"{c} {seg[c]}" for c in sorted(seg)))
print("longueur " + " / ".join(f"{c} {lon[c]:.0f} mm" for c in sorted(lon)))
print(f"vias {vm + vs} (masse {vm}, signal {vs}) ; nets entierement sur F.Cu : {sum(1 for n in sig if par[n][1] < 0.01)} / {len(sig)}")
bs = sum(par[n][1] for n in sig)
print(f"B.Cu hors masses : {bs:.0f} mm")
if "detail" in sys.argv:
    for n in sorted(sig, key=lambda n: -par[n][1]):
        if par[n][1] > 0.01 or vias[n]:
            print(f"  {n:24} F {par[n][0]:6.1f}  B {par[n][1]:6.1f}  vias {vias[n]}")
