# Gardena 13302 dripper (purchased, reference part not printed, taken from the Gardena data sheet: TO BE MEASURED) and its piece of micro-tube,
# on the axis of its clip, like goutteur_ref of tour.scad: bevel tip at y = gt_sortie, turned by gt_pointe
# around the axis (towards +x, the outside). Two bodies: the dripper, the micro-tube.
import math
from sc import *
import param as P
from param import sin, cos, atan2
from pieces.commun import revolution_y, fonction, AXE_Y

def construire():
    pc = Piece("goutteur", "Goutteur", "#303030")
    revolution_y(pc, "Profil", [(0, P.gt_long)] + [tuple(p) for p in P.gt_prof] + [(0, 0)])
    n, ep, prof = P.gt_nerv
    e = pc.esquisse("Nervure", plan_xy(-ep / 2)); e.polygone([tuple(p) for p in prof])
    f = pc.protrusion(e.finir(), ep, nom="Nervure")
    pc.polaire([f], n, axe=AXE_Y, nom="Nervures")
    d, h = P.gt_prof[8], P.gt_prof[7][1] - P.gt_prof[8][1]
    e = pc.esquisse("Pattes", plan_xz(d[1] + h)); e.rect(-P.gt_pattes[1] / 2, -P.gt_pattes[0], P.gt_pattes[1] / 2, P.gt_pattes[0])
    pc.protrusion(e.finir(), h, nom="Pattes")
    # thread simplified as rings at the thread pitch, revolve without helix (gt_anneaux of tour.scad, which param.py does not
    # translate: same profile)
    y0, L, pas, rf, rs = P.gt_filet; n = int(math.floor(L / pas))
    revolution_y(pc, "Filet", [(2, y0), (rf, y0)] + [q for i in range(n) for q in ((rs, y0 + (i + 0.5) * pas), (rf, y0 + (i + 1) * pas))]
                 + [(rf, y0 + L), (2, y0 + L)], op="join")
    # bevel of the nozzle: plane through the tip (z = +r, y = 0) and through (z = -r, y = gt_bec[1]); material removed below
    r, hb = P.gt_bec; a = atan2(hb, 2 * r)
    e = pc.esquisse("Biseau", plc((0, 0, r), (1, 0, 0), (0, -sin(a), cos(a))))     # normal (0, -cos a, -sin a)
    e.rect(-10, -20, 10, 20)
    pc.cavite(e.finir(), 20, inverse=True, nom="Biseau")
    e = pc.esquisse("Entree", plan_xz(P.gt_long + 1)); e.cercle((0, 0), P.gt_entree[0])
    pc.cavite(e.finir(), P.gt_entree[1] + 1, inverse=True, nom="Entree")
    e = pc.esquisse("Sortie", plan_xz(3)); e.cercle((0, 0), 0.4)
    pc.cavite(e.finir(), 4, inverse=True, nom="Sortie")
    pc.cmd("solid.move", _controle="fonction", bodies=[pc.titre], axis=[0, 1, 0], origin=[0, 0, 0], angle="%s deg" % num(P.gt_pointe),
           translate=[0, num(P.gt_sortie()), 0], name=pc._nom("Pose"))
    t = P.gt_tube; yb = P.gt_tube_bas()
    revolution_y(pc, "Micro_tube", [(t[1] / 2, yb), (t[0] / 2, yb), (t[0] / 2, yb + t[2] + P.cr_clip[5] + t[3]), (t[1] / 2, yb + t[2] + P.cr_clip[5] + t[3])],
                 op="new", nouveau="Micro-tube")
    pc.autres_corps = ["Micro-tube"]
    return [pc]
