# Dripper ring (v2): on the last stage, 6 clips for the micro-tube at r 39 every 60 deg, 2 micro-tube
# passages, male bayonet below (the one under the stages), female on top (cover).
# Frame: Y axis, shoulder of the male bayonet at y = 0.
import math
from sc import *
import param as P
from param import sin, cos
from pieces.commun import revolution_y, baionnette_m, ergot_f, fonction, repeter_corps, radial

def clip(pc):
    """One clip at angle 0, separate body. tour.scad: convex hull of a dia. 10 cylinder cut by the flat
    face x = r - xp (y0 to y1) and of a foot, box x 60 to 64 (yb to y2). That hull, exactly: the prism of their
    common outline (seen from above) from y0 to y1, the foot, and below a wedge (the plane joining the flat face to the bottom of the
    foot, between the two vertical planes joining the edges of the flat face to the corners of the foot) flanked by two
    oblique cones (apex: a bottom corner of the foot; base: the arc of the cylinder between the flat face and z = +-5).
    Then the hole (micro-tube) and the opening towards the axis."""
    r = P.cr_clip[0]; R = P.cr_clip[2] / 2; y0 = P.cr_clip[4] - P.cr_clip[5] / 2; y1 = y0 + P.cr_clip[5]
    yb = y0 - (P.cr_pied - r + R); y2 = min(y1, P.cr_h + 0.1 - P.cover_ergots_m[5] + P.cover_ergots_m[2] - 1)
    zc = P.cr_clip[3] / 2 + 1; xp = math.sqrt(R * R - zc * zc); xf = r - xp; xa = P.cr_pied; xb = 64
    assert yb >= 0, "pied du clip sous l'epaulement de la couronne"
    assert abs(y2 - y1) < 1e-9, "dessus du pied plus bas que le clip : l'enveloppe n'est plus celle decrite ici"
    C = "Clip"
    def arc_haut(e, s):                               # arc of the cylinder from the flat face to z = s R (u = x, v = z)
        e.arc_par((xf, s * zc), (r, s * R), (r, 0), (r - R * cos(45), s * R * sin(45)))
    # prism of the common outline, from y0 to y1
    e = pc.esquisse("Clip_dessus", plan_xz(y1))
    e.seg((xf, -zc), (xf, zc)); arc_haut(e, 1); e.polyligne([(r, R), (xb, R), (xb, -R), (r, -R)])
    e.arc_par((r, -R), (xf, -zc), (r, 0), (r - R * cos(45), -R * sin(45)))
    fonction(pc, "solid.extrude", "new", "Clip_dessus", nouveau=C, sketch=e.finir(), distance=num(y1 - y0))
    # foot
    e = pc.esquisse("Clip_pied", plan_xz(y2)); e.rect(xa, -R, xb, R)
    fonction(pc, "solid.extrude", "join", "Clip_pied", C, sketch=e.finir(), distance=num(y2 - yb))
    # wedge: the triangle (side view) extended in z, bounded by the two vertical planes
    e = pc.esquisse("Clip_coin", plan_xy(-R)); e.polygone([(xf, y0), (xa, y0), (xa, yb)])
    fonction(pc, "solid.extrude", "new", "Clip_coin", nouveau="Clip_coin", sketch=e.finir(), distance=num(2 * R))
    e = pc.esquisse("Clip_coin_cotes", plan_xz(y0)); e.polygone([(xf, -zc), (xa, -R), (xa, R), (xf, zc)])
    fonction(pc, "solid.extrude", "intersect", "Clip_coin_cotes", "Clip_coin", sketch=e.finir(), distance=num(y0 - yb))
    pc.cmd("solid.combine", _controle="fonction", target=C, tools=["Clip_coin"], operation="join", name=pc._nom("Clip_coin_joint"))
    # oblique cones
    for s, n in ((1, "Clip_cone_pos"), (-1, "Clip_cone_neg")):
        e = pc.esquisse(n + "_base", plan_xz(y0))
        arc_haut(e, s); e.polyligne([(r, s * R), (xa, s * R), (xf, s * zc)])
        base = e.finir()
        e = pc.esquisse(n + "_sommet", plan_xz(yb)); e.point((xa, s * R), "sommet"); som = e.finir(profils=False)
        fonction(pc, "solid.loft", "new", n, nouveau=n, sections=[{"sketch": base}, {"sketch": som, "point": "sommet"}])
        pc.cmd("solid.combine", _controle="fonction", target=C, tools=[n], operation="join", name=pc._nom(n + "_joint"))
    # hole and opening, extended below
    e = pc.esquisse("Clip_percage", plan_xz(y1 + 1)); e.cercle((r, 0), P.cr_clip[1] / 2)
    fonction(pc, "solid.extrude", "cut", "Clip_percage", C, sketch=e.finir(), distance=num(y1 - y0 + 41))
    e = pc.esquisse("Clip_ouverture", plan_xz(y1 + 1)); e.rect(r - 2 * R, -P.cr_clip[3] / 2, r, P.cr_clip[3] / 2)
    fonction(pc, "solid.extrude", "cut", "Clip_ouverture", C, sketch=e.finir(), distance=num(y1 - y0 + 41))
    return C

def construire():
    pc = Piece("couronne", "Couronne", "#5f9ea0")
    revolution_y(pc, "Profil", P.cr_prof)
    C = clip(pc)
    assert P.cr_clip[6] == 0, "clips decales : tourner le clip avant de le repeter"
    repeter_corps(pc, C, 6, "Clips")
    for i, a in enumerate(P.cr_trous[2]):            # micro-tube passages, from r 70 towards the axis over 10
        u = [-sin(a), 0, cos(a)]
        e = pc.esquisse("Passage_%d" % (i + 1), plc(mul(radial(a), 70), u, (0, 1, 0)))     # normal towards the axis
        e.cercle((0, P.cr_trous[1]), P.cr_trous[0] / 2)
        pc.cavite(e.finir(), 10, inverse=True, nom="Passage_%d" % (i + 1))
    baionnette_m(pc, "Baionnette_m", P.cr_ergots_m, P.cr_ergots_bas)
    ergot_f(pc, "Baionnette_f", P.cr_ergots_f)
    return [pc]
