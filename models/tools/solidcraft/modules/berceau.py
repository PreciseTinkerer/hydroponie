# Snap-fit cradle for a PCB (OpenSCAD mini_berceau_local and plaque_berceau_local): rails under the two long edges,
# lipped walls (45 deg entry) along the long sides, in one or more segments, stops at the corners; short
# sides open (wires). Used for the MINI560 (mini560.py: pump v2, level v1 and valve boxes) and for the
# perfboard of the level box v1.
# Cradle frame (R): u along the PCB (long side), v across, w from the top of the bottom.
from sc import *

def berceau(pc, R, nom, t, rail_h, rails, jeu, paroi, levre, segments, butee, s=""):
    """t: PCB (u, v, thickness); rail_h: rail height (PCB underside); rails: (u0, u1, width);
    segments: [(u0, u1)] of the lipped walls, on each long side; butee: length of the stops along v."""
    w0 = rail_h + t[2]                                          # top of the seated PCB
    def V(v, m): return v if m == 0 else t[1] - v               # mirror([0, m, 0]) then translation by t[1]
    parois = [(u0, u1, V(-jeu - paroi, m), V(-jeu, m)) for m in (0, 1) for u0, u1 in segments]
    butees = [(u, u + paroi, V(-jeu - paroi, m), V(butee, m)) for m in (0, 1) for u in (-jeu - paroi, t[0] + jeu)]
    u0, u1, lr = rails
    lrails = [(u0, u1, v, v + lr) for v in (0, t[1] - lr)]
    for n, liste, h in (("Parois_" + nom, parois, w0 + levre + jeu + 0.8), ("Butees_" + nom, butees, w0),
                        ("Rails_" + nom, lrails, rail_h)):
        e = pc.esquisse(n + s, R.plan())
        for a0, a1, b0, b1 in liste: e.rect(min(a0, a1), min(b0, b1), max(a0, a1), max(b0, b1))
        pc.protrusion(e.finir(), h, nom=n + s)
    tri = [(-jeu, w0 + 0.05), (levre, w0 + 0.05), (-jeu, w0 + 0.05 + levre + jeu)]
    for k, (a0, a1) in enumerate(segments):
        n = "Levres_" + nom + ("" if len(segments) == 1 else "_%d" % (k + 1)) + s
        e = pc.esquisse(n, R.plan((a0, 0, 0), (0, 1, 0), (0, 0, 1)))   # (u, v) = (v, w), normal +u
        for m in (0, 1): e.polygone([(V(v, m), w) for v, w in tri])
        pc.protrusion(e.finir(), a1 - a0, nom=n)
