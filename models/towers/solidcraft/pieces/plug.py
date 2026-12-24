# Plug ("tower plug"): closes an unused net pot seat. Cup dia. 56 / 59, flat-sided 65 x 65 head (dia. 69
# cut at +-32.5, 0.3 chamfer on top), 4 bayonet tenons with one stop each.
# Frame: underside of the head at y = 0, cup towards -Y (bottom at y -4.962), top at y 5.
from sc import *
import param as P
from pieces.commun import revolution_y, fonction, joindre, repeter_corps

def prolonge(p, q, t): return (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]))

def prisme(pc, nom, pts, y0, y1, op, corps=None, nouveau=None):
    """Prism along Y, from y0 to y1 (y1 > y0), section (x, z): ext_y of tour.scad."""
    e = pc.esquisse(nom, plan_xz(y1)); e.polygone(pts)     # normal -Y: extrusion downwards from y1
    return fonction(pc, "solid.extrude", op, nom, corps, nouveau, sketch=e.finir(), distance=num(y1 - y0))

def construire():
    pc = Piece("plug", "Bouchon", "#ffa500")
    r, c, h, ch = P.plug_tete
    revolution_y(pc, "Tete", [(0, 0), (r, 0), (r, h - ch), (r - ch, h), (0, h)])
    # flats: square prism of 65, 0.3 chamfer on top (hull of the two squares of tour.scad), intersected with the head
    prisme(pc, "Pans", [(-c, -c), (c, -c), (c, c), (-c, c)], 0, h - ch, "new", nouveau="Pans")
    secs = []
    for nom, y, a in (("Pans_chanfrein_bas", h - ch, c), ("Pans_chanfrein_haut", h, c - ch)):
        e = pc.esquisse(nom, plan_xz(y)); e.polygone([(-a, -a), (a, -a), (a, a), (-a, a)]); secs.append(e.finir())
    fonction(pc, "solid.loft", "join", "Pans_chanfrein", "Pans", sections=[{"sketch": s} for s in secs])
    pc.cmd("solid.combine", _controle="fonction", target=pc.titre, tools=["Pans"], operation="intersect", name=pc._nom("Tete_a_pans"))
    revolution_y(pc, "Coupelle", [(P.plug_r[0], P.plug_fond), (P.plug_r[1], P.plug_fond), (P.plug_r[1], 0), (P.plug_r[0], 0)])
    # tenon (separate body): bead chamfered at 45 deg, plus the full-height stop beyond its face, all
    # between the two flanks
    f, b, r1, rt = P.plug_flanc, P.plug_butee, P.plug_r[1], P.plug_tenon_r
    T = "Tenon"
    revolution_y(pc, "Tenon", [(r1 - 0.1, P.plug_fond), (rt, P.plug_fond), (rt, P.plug_tenon_h), (r1, P.plug_tenon_y45),
                                (r1 - 0.1, P.plug_tenon_y45)], op="new", nouveau=T)
    revolution_y(pc, "Butee", [(r1 - 0.1, P.plug_fond), (rt, P.plug_fond), (rt, 0), (r1 - 0.1, 0)], op="new", nouveau="Butee")
    prisme(pc, "Butee_face", [prolonge(b[0], b[1], -2), prolonge(b[0], b[1], 3), (40, -40), (15, -40)], P.plug_fond, 0,
           "intersect", corps="Butee")
    pc.cmd("solid.combine", _controle="fonction", target=T, tools=["Butee"], operation="join", name=pc._nom("Tenon_et_butee"))
    p0, p1 = prolonge(f[0], f[1], -3), prolonge(f[0], f[1], 3)
    prisme(pc, "Flancs", [p0, p1, (p1[0], -p1[1]), (p0[0], -p0[1])], P.plug_fond, 0, "intersect", corps=T)
    repeter_corps(pc, T, 4, "Tenons")
    revolution_y(pc, "Alesage", [(0, P.plug_fond - 1), (P.plug_r[0], P.plug_fond - 1), (P.plug_r[0], P.plug_plafond), (0, P.plug_plafond)], op="cut")
    return [pc]
