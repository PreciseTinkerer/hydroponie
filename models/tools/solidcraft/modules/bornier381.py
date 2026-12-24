# Pluggable 3.81 pitch terminal blocks mounted on the front panel (level box v1, valve box): frame screwed onto the face,
# header snapped into the frame from behind, screw plug from the front. Dimensions from the vendor drawing (P = number of pins),
# functions of the box param.py, same names as the .scad: cadre_l(n), trou_e(n), decoupe_l(n), and cadre_h, cadre_ep,
# cadre_trou, cadre_trou_z, decoupe_h, decoupe_z0, vis_prise, vis_boss, prise_prof, pas, t_face.
# The connector face is a plane y = const, normal -Y (outward); one connector: (xc, z0, n) = axis in x, bottom of the
# frame in z, number of pins.
import math
from sc import *

def plan_face(y):
    """Plane y = const, normal -Y: (u, v) = (X, Z)."""
    return plc((0, y, 0), (1, 0, 0), (0, 0, 1))

def decoupes(pc, P, prises, y_face, s=""):
    """Panel cutouts and pilot holes for the frame screws, through the face (OpenSCAD prises_decoupes); the
    pilot holes also go through the bosses."""
    e = pc.esquisse("Decoupes_prises" + s, plan_face(y_face - 1))
    for xc, z0, n in prises:
        dl = P.decoupe_l(n)
        e.rect(xc - dl/2, z0 + P.decoupe_z0, xc + dl/2, z0 + P.decoupe_z0 + P.decoupe_h)
    pc.cavite(e.finir(), P.t_face + 2, nom="Decoupes_prises" + s)
    e = pc.esquisse("Avant_trous_prises" + s, plan_face(y_face - 1))
    for xc, z0, n in prises:
        for sg in (-1, 1): e.cercle((xc + sg * P.trou_e(n)/2, z0 + P.cadre_trou_z), P.vis_prise/2)
    pc.cavite(e.finir(), P.t_face + P.vis_boss[1] + 2, nom="Avant_trous_prises" + s)

def bossages(pc, P, prises, y_face_in, s=""):
    """Bosses for the frame screws behind the face, trimmed 0.3 from the edge of the cutout, where frame and header pass
    (OpenSCAD prises_bossages): a disc cut by a chord, extruded by vis_boss[1] inward."""
    r = P.vis_boss[0] / 2
    e = pc.esquisse("Bossages_prises" + s, plc((0, y_face_in, 0), (0, 0, 1), (1, 0, 0)))   # (u, v) = (Z, X), normal +Y
    for xc, z0, n in prises:
        zc = z0 + P.cadre_trou_z
        for sg in (-1, 1):
            xb, xl = xc + sg * P.trou_e(n)/2, xc + sg * (P.decoupe_l(n)/2 + 0.3)     # center, chord
            h = math.sqrt(r * r - (xb - xl) ** 2)
            p, q = (zc - h, xl), (zc + h, xl)
            e.arc_par(p, q, (zc, xb), (zc, xb + sg * r))
            e.seg(q, p)
    pc.protrusion(e.finir(), P.vis_boss[1], nom="Bossages_prises" + s)

def modele(P, prises, noms, y_face, nom="prises", couleur="#5FAE3E"):
    """Connectors of the 3D view, approximate ENVELOPES (vendor drawing): per connector, the frame in front of the face (with its
    screw holes and the header window), the header behind (frame window and prise_prof) and the plug, cable not included
    (OpenSCAD prises_modele). Three bodies per connector, named Cadre_<name>, Embase_<name>, Fiche_<name>."""
    pc = Piece(nom, "Cadre_" + noms[0], couleur, qualite="standard")
    for k, ((xc, z0, n), nm) in enumerate(zip(prises, noms)):
        cl, dl, zd = P.cadre_l(n), P.decoupe_l(n), z0 + P.decoupe_z0
        e = pc.esquisse("Cadre_" + nm, plan_face(y_face))
        e.arrondi([(xc - cl/2, z0), (xc + cl/2, z0), (xc + cl/2, z0 + P.cadre_h), (xc - cl/2, z0 + P.cadre_h)], 2)
        if k == 0: pc.protrusion(e.finir(), P.cadre_ep, nom="Cadre_" + nm)
        else: pc.a_part(e.finir(), P.cadre_ep, "Cadre_" + nm)
        e = pc.esquisse("Trous_cadre_" + nm, plan_face(y_face + 1))
        for sg in (-1, 1): e.cercle((xc + sg * P.trou_e(n)/2, z0 + P.cadre_trou_z), P.cadre_trou/2)
        e.rect(xc - dl/2 + 0.1, zd + 0.1, xc + dl/2 - 0.1, zd + P.decoupe_h - 0.1)
        pc.cmd("solid.extrude", _controle="fonction", sketch=e.finir(), distance=num(P.cadre_ep + 2), operation="cut",
               name=pc._nom("Trous_cadre_" + nm), targets=["Cadre_" + nm])
        e = pc.esquisse("Embase_" + nm, plan_face(y_face))
        e.rect(xc - dl/2 + 0.1, zd + 0.1, xc + dl/2 - 0.1, zd + P.decoupe_h - 0.1)
        pc.a_part(e.finir(), P.t_face + P.prise_prof, "Embase_" + nm, inverse=True)
        lf = n * P.pas + 10.4
        e = pc.esquisse("Fiche_" + nm, plan_face(y_face - P.cadre_ep))
        e.rect(xc - lf/2, zd + 0.6, xc + lf/2, zd + 0.6 + 11.1)
        pc.a_part(e.finir(), 13, "Fiche_" + nm)
    return pc
