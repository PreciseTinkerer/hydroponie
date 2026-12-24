# Bottom stage ("tower down"): perforated floor that carries the filter, male bayonet below, female on top; v2: solid
# hub, outer collar with a 45 deg conical underside seated in the ring of the bottom bracket.
# Frame: Y axis, that of the original part (floor from -34.7 to -33.2).
import math
from sc import *
import param as P
from param import sin, cos
from pieces.commun import revolution_y, baionnette_m, ergot_f, AXE_Y

def fenetre(e):
    """Floor window centred on angle 0 (u = x, v = z): ring sector r 18 to 55 between the radii at +-30 deg,
    3 away from their axis, rounded corners R3 (offset(r) offset(delta) of tour.scad)."""
    r0, r1, demi, rc = P.down_fen
    pts = {}
    for s in (1, -1):                                  # side of the radius at +30 (s = 1) or -30 deg
        d = (cos(30), s * sin(30)); n = (sin(30), -s * cos(30))      # n: towards the window
        for nom, R, k in (("ext", r1 - rc, r1), ("int", r0 + rc, r0)):
            t = math.sqrt(R * R - (demi + rc) ** 2)
            c = (n[0] * (demi + rc) + t * d[0], n[1] * (demi + rc) + t * d[1])
            pts[(s, nom)] = (c, (n[0] * demi + t * d[0], n[1] * demi + t * d[1]), (c[0] * k / R, c[1] * k / R))
    def coin(p, q, c):                                 # short arc from p to q around c
        u, v = unit(sub(p, c)), unit(sub(q, c))
        e.arc_par(p, q, c, add(c, add(u, v)))
    (c1, l1, a1), (c2, l2, a2) = pts[(1, "ext")], pts[(-1, "ext")]
    (c3, l3, a3), (c4, l4, a4) = pts[(-1, "int")], pts[(1, "int")]
    e.arc_par(a1, a2, (0, 0), (r1, 0))                 # outer edge R55
    coin(a2, l2, c2)
    e.seg(l2, l3)
    coin(l3, a3, c3)
    e.arc_par(a3, a4, (0, 0), (r0, 0))                 # inner edge R18
    coin(a4, l4, c4)
    e.seg(l4, l1)
    coin(l1, a1, c1)

def construire():
    pc = Piece("down", "Pot du bas", "#d3d3d3")
    revolution_y(pc, "Profil", P.down_prof)
    e = pc.esquisse("Fenetre", plan_xz(-36)); fenetre(e)
    f = pc.cavite(e.finir(), 3, nom="Fenetre")         # towards +Y (against the -Y normal of the XZ plane), y -36 to -33
    pc.polaire([f], 6, axe=AXE_Y, nom="Fenetres")
    c = P.down_col; yb = P.dc_y(c[1])
    revolution_y(pc, "Collerette", [(c[0] - 1, c[2] - 1), (c[1], yb), (c[1], yb + c[3]), (c[0] - 1, yb + c[3])])
    baionnette_m(pc, "Baionnette_m", P.down_ergots_m)
    ergot_f(pc, "Baionnette_f", P.down_ergots)
    return [pc]
