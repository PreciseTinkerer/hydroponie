# Purchased and reference parts, one part per reference.
#   panier, substrat: exact shapes from the original STEP of v1 (../tour-hydroponique/ref/Tower_v0.3.STEP), each
#     in its own frame (that of its part in the STEP, like ref/*.3mf); the net pot has three bodies
#   latte: Douglas fir 45 x 70, assembly frame (latte_ref of tour.scad)
#   tuyau: socket pipe dia. 50 x 1.8, pushed onto the outlet base, assembly frame (tube_ref)
#   vis: wood screw dia. 5 x 40 with 90 deg countersunk head (dia. 10), schematic; Z axis, top of the head at z = 0, shank towards -Z
import os
from sc import *
import param as P
from param import sin, cos, tan
from pieces.commun import revolution_y

STEP = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))),
                    "tour-hydroponique", "ref", "Tower_v0.3.STEP")
# STEP components: name -> (bodies, first occurrence), read by component.list after file.insert_step
# (neutral body names here: that STEP is not in this repository)
COMPOSANTS = {
    "tower stage v2.4": (["Body 1"], 4),
    "panier": (["Body 2", "Body 3", "Body 4"], 11),
    "tower top v1.1": (["Body 5", "Body 6"], 30),
    "tower cover v1.0": (["Body 7"], 32),
    "tower bac cover v1.2": (["Body 8"], 34),
    "tower bac v1.2": (["Body 9"], 44),
    "substrat": (["Body 10"], 46),
    "tower down v1.1": (["Body 11"], 71),
    "mesh": (["Body 12"], 73),
    "Pump EB-304": (None, 75),
    "tower foot v1.0": (["Body 13"], 77),
    "tower plug": (["Body 14"], 79),
    "pump pipe": (["Body 15"], 81),
    "Vanne flotteur": (["Body 16", "Body 17"], 83),
    "tower bac down v1.1": (["Body 18"], 85),
    "tower leg v1.0": (["Body 19"], 87),
    "tower foot type 2 v1.1": (["Body 20"], 91),
    "air pump petit": (["Body 21", "Body 22"], 95),
}

def du_step(comp, nom, titre, couleur):
    """The whole STEP imported (file.insert_step), the other components deleted, the kept occurrence brought back to
    identity, its bodies moved into the part itself (component.move_bodies: they keep their place, hence the part's own
    frame) then renamed: titre, titre 2, titre 3... The import component, empty, remains."""
    pc = Piece(nom, titre, couleur)
    corps, occ = COMPOSANTS[comp]
    pc.cmd("file.insert_step", path=STEP, name="Import")
    pc.cmd("component.unlock", component="Import")
    for c in COMPOSANTS:
        if c != comp: pc.cmd("component.delete", component=c)
    pc.cmd("occurrence.move", occurrence=occ, to_matrix=[1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0])
    pc.cmd("component.move_bodies", component=0, bodies=list(corps), from_path=[2, occ])
    for k, b in enumerate(corps):
        pc.cmd("body.rename", body=b, name=titre if k == 0 else "%s %d" % (titre, k + 1))
    pc.autres_corps = ["%s %d" % (titre, k + 1) for k in range(1, len(corps))]
    pc.premiere = False
    return pc

def latte():
    pc = Piece("latte", "Latte douglas 45 x 70", "#deb887")
    y0, y1 = P.latte_y; L, ep = P.bois
    e = pc.esquisse("Latte", plan_xz(y0)); e.rect(-L / 2, -P.bois_d - ep, L / 2, -P.bois_d)
    pc.protrusion(e.finir(), y1 - y0, inverse=True, nom="Latte")          # plan_xz: normal -Y, hence towards +Y
    return pc

def tuyau():
    pc = Piece("tuyau", "Tuyau O 50 a emboiture", "#f5f5f5")
    d, ep, dm, epm, prof, jeu, L = P.tuyau
    r, ri, rm = d / 2, d / 2 - ep, dm / 2; re = rm + epm; y = P.m_emb[1][3]
    y0 = P.emb_cone(re, True) - jeu; ym = y0 - prof; yb = ym - L
    revolution_y(pc, "Tuyau", [(rm, y + y0), (re, y + y0), (re, y + ym), (r, y + ym - (re - r)), (r, y + yb), (ri, y + yb),
                               (ri, y + ym), (rm, y + ym)])
    return pc

def vis():
    pc = Piece("vis", "Vis a bois 5 x 40 fraisee", "#bfbfc7")
    d, dt = P.pat_vis; h = (dt - d) / 2                                   # 90 deg head: 2.5 high
    e = pc.esquisse("Vis", plan_xz())                                     # (u, v) = (x, z): radius, axis
    e.polygone([(0, 0), (dt / 2, 0), (d / 2, -h), (d / 2, -37), (0, -40)])
    pc.revolution(e.finir(), "y", nom="Vis")
    return pc

def construire():
    return [du_step("panier", "panier", "Panier", "#303030"), du_step("substrat", "substrat", "Substrat", "#a0522d"),
            latte(), tuyau(), vis()]
