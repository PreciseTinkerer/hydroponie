# Checks of the level box v2, SolidCraft rework: clearances and interferences between placed parts, without OpenSCAD
# (shared module ../tools/jeux.py). Same pairs as the former outils/controles.sh (OpenSCAD CGAL intersections, removed
# on 19/11/2026), plus magnets / body (crush ribs).
#   borne python3 -I solidcraft/controles.py      from boite-niveau-v2/  -> travail/controles_solidcraft.txt
# Meshes: body and lid exported here from solidcraft/sc/<part>.sc in fine quality (chord ~0.005 mm; finest:
# 4 times more triangles, because of the engraved names, and hours of computing), in travail/controles_sc/; screen and
# magnets (blocks): travail/solidcraft/<part>.3mf from construire.py. The board and the sweeps are made here, as
# convex pieces (jeux.groupe), with the dimensions of ref/carte.py:
#   carte      PCB (holes filled), one block per component above the PCB, through-hole leads below
#              (full pad: solder included), screw heads
#   passage    the board offset by `pose`, each piece swept from its own height to above the joint
#              (PCB from its underside, component from the bottom of its block above the PCB)
#   glisse     the board slid from `pose` into place, a little to the right then diagonally (90 x 50 board): convex
#              hull of each piece between its two positions, segment by segment (PCB, block above the
#              PCB, through-hole leads below)
#   ecran_pose the screen laid flat offset by `ep_pose`, then pushed to the stop (solid PCB, glass panel, connector)
# An intended contact (board on its standoffs, lid on the joint) gives a clearance of 0 without interference.
import os, sys, time, subprocess
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [ICI, os.path.join(ICI, "..", "..", "tools")]
import jeux as J
import param as P

def contour(dx=0, dy=0):
    """PCB outline offset by (dx, dy)."""
    return J.poly_arrondi(dx, -P.carte_h + dy, P.carte_l + dx, dy, P.carte_r)

def enveloppe(pts):
    """Convex hull of (x, y) points, counterclockwise (monotone chain)."""
    pts = sorted(set((round(x, 9), round(y, 9)) for x, y in pts))
    def demi(seq):
        h = []
        for q in seq:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(q)
        return h
    return demi(pts)[:-1] + demi(pts[::-1])[:-1]

def balaye(poly, a, b):
    """Exact sweep of a convex polygon translated from a to b in the plane: hull of its two positions."""
    return enveloppe([(x + d[0], y + d[1]) for d in (a, b) for x, y in poly])

def pattes():
    """Through-hole leads under the PCB: (reference, center, radius, z0), up to the PCB underside."""
    for p in P.carte_pattes:
        prof = -P.carte_boite(p[0])[3]
        if prof > P.carte_t: yield p[0], (p[1], p[2]), p[3]/2, P.z_carte - prof

def haut(c):
    """Block of a component above the PCB: (x0, y0, z0, x1, y1, z1), None if it has no height."""
    z0, z1 = P.z_carte + max(c[3], 0), P.z_carte + c[6]
    return (c[1], c[2], z0, c[4], c[5], z1) if z1 > z0 else None

def carte():
    G = [J.prisme("circuit", contour(), P.z_dessous, P.z_carte)]
    for c in P.carte_composants:
        h = haut(c)
        if h: G.append(J.pave(c[0], h[:3], h[3:]))
    for i, (r, c, ra, z0) in enumerate(pattes()):            # under the PCB, the real leads, not the component block
        G.append(J.prisme("patte_%s_%d" % (r, i), J.poly_oblong(c, c, ra), z0, P.z_dessous))
    for i, t in enumerate(P.carte_trous):
        G.append(J.prisme("vis%d" % (i + 1), J.poly_oblong(t, t, P.vis_tete[0]/2), P.z_carte, P.z_carte + P.vis_tete[1]))
    return G

def passage():
    dx, dy = P.pose; z0, z1 = P.z_dessous, P.hz + 5
    G = [J.prisme("circuit", contour(dx, dy), z0, z1)]
    G += [J.pave(c[0], (c[1] + dx, c[2] + dy, P.z_carte + max(c[3], 0)), (c[4] + dx, c[5] + dy, z1)) for c in P.carte_composants]
    return G

GLISSE = (((P.pose[0], P.pose[1]), (-P.pose[1], P.pose[1])), ((-P.pose[1], P.pose[1]), (0, 0)))   # a little to the right, then diagonally

def glisse():
    G = []
    for k, (a, b) in enumerate(GLISSE):
        G.append(J.prisme("circuit_%d" % (k + 1), balaye(contour(), a, b), P.z_dessous, P.z_carte))
        for c in P.carte_composants:
            h = haut(c)
            if h: G.append(J.prisme("%s_%d" % (c[0], k + 1), balaye([(h[0], h[1]), (h[3], h[1]), (h[3], h[4]), (h[0], h[4])], a, b),
                                    h[2], h[5]))
        for i, (r, c, ra, z0) in enumerate(pattes()):
            G.append(J.prisme("patte_%s_%d_%d" % (r, i, k + 1), J.poly_oblong((c[0] + a[0], c[1] + a[1]), (c[0] + b[0], c[1] + b[1]), ra),
                              z0, P.z_dessous))
    return G

def ecran_pose():
    morceaux = [("circuit", [0, P.ep_b[0]], [0, P.ep_b[1]], [-P.ep_pcb_t, 0]),
                ("dalle", P.ep_verre_x, [0.4, P.ep_b[1] - 0.4], [0, P.ep_verre_t]),
                ("connecteur", [P.ep_conn[0], P.ep_conn[2]], [P.ep_conn[1], P.ep_conn[3]], [-P.ep_pcb_t - P.ep_conn[4], -P.ep_pcb_t])]
    G = []
    for k, (a, b) in enumerate((((0, P.ep_pose, -15), (0, P.ep_pose, 0)), ((0, P.ep_pose, 0), (0, 0, 0)))):
        lo, hi = np.minimum(a, b), np.maximum(a, b)
        o = np.array([P.ep_x0, P.ep_y0, P.ep_z1])
        for nom, xr, yr, zr in morceaux:
            m0, m1 = np.array([xr[0], yr[0], zr[0]]), np.array([xr[1], yr[1], zr[1]])
            G.append(J.pave("%s_%d" % (nom, k + 1), o + m0 + lo, o + m1 + hi))
    return G

t0 = time.time()
J.journal("travail/controles_solidcraft.txt")
def fine(n):
    """Fine-quality 3MF of part n, remade if its .sc design is newer."""
    sc, m = "solidcraft/sc/%s.sc" % n, "travail/controles_sc/%s_fine.3mf" % n
    os.makedirs(os.path.dirname(m), exist_ok=True)
    if not os.path.exists(m) or os.path.getmtime(sc) > os.path.getmtime(m):
        subprocess.run(["solidcraft-cli", "run", "--in", sc, "--out", m, "--quality", "fine", "--quiet"], check=True, capture_output=True)
    return m
pieces = {n: J.charge(n, fine(n)) for n in ("corps", "couvercle")}
pieces.update({n: J.charge(n, "travail/solidcraft/%s.3mf" % n) for n in ("ecran", "aimants")})
G = {"carte": carte(), "passage": passage(), "glisse": glisse(), "ecran_pose": ecran_pose()}
J.log("Controles de la boite de niveau v2 (maillages SolidCraft, corps et couvercle en qualite fine ; cotes : param.py et "
      "ref/carte.py), jeux cherches jusqu'a %g mm" % J.CAP)
for M in pieces.values(): J.log(J.resume(M))
for n, g in G.items(): J.log("%-10s %d morceaux convexes" % (n, len(g)))
J.log("--- pieces / pieces ---")
for a, b in (("couvercle", "corps"), ("corps", "ecran"), ("couvercle", "ecran"), ("aimants", "corps")):
    J.log("%-10s / %-10s : %s" % (a, b, J.couple(pieces[a], pieces[b])))
J.log("--- pieces / carte et balayages (morceaux) ---")
for a, b in (("corps", "carte"), ("couvercle", "carte"), ("ecran", "carte"), ("aimants", "carte"), ("corps", "passage"),
             ("corps", "glisse"), ("couvercle", "ecran_pose")):
    J.log("%-10s / %-10s : %s" % (a, b, J.groupe(pieces[a], G[b])))
J.log("total %.0f s" % (time.time() - t0))
