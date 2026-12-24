# 19 x 9 x 4.6 magnet slid into a slot in the bottom and held by a catch: generation of the scales (mag_slot and
# clip_hook of balance_tal220.scad and balance_tal220_ecran.scad), reused by the measuring box (pockets and
# mag_ergot of boite_mesure.scad). Not to be confused with aimant.py (pump v2 and valve boxes: pocket
# in a wall, base and chamfered catch).
# Slot frame (R): u from the stop (u = 0, the magnet stops there) toward the opening, v across (centered), w up
# from the underside of the part. All the slots of a part have their bottom at the same height.
#   fentes(pc, reperes, u_ouv, py, z0, z1, ch, ext)  slot u from 0 to u_ouv + 1, v +-py/2, w from z0 to z1; entry
#                                                      chamfered at 45 deg by ch, from u_ouv - ch to u_ouv + ext;
#                                                      fond_plat (scales): the entry bottom stays at z0
#   ergots(pc, reperes, u_f, z0, h, larg, u_max, ch)   catch on the bottom: flat face at u_f (clip_gap beyond the end of
#                                                      the magnet), 0.3 flat, 1.5 ramp toward the opening (stopped at
#                                                      u_max), h high, larg wide
#   modele(reperes, u0, w0, mag)                       magnets of the view, from u0 to u0 + mag[0], w from w0 to w0 + mag[2]
from sc import *

def _rect(e, R, u0, u1, v0, v1, w):
    e.polygone([e.uv(R.p(u, v, w)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])

def fentes(pc, reperes, u_ouv, py, z0, z1, ch, ext=0, s="", fond_plat=False):
    """Slots (cube of mag_slot, pocket of boite_mesure) and their chamfered entry (hull of two sections: nominal
    at u_ouv - ch, grown by ch + ext on each side at u_ouv + ext), one cut with a 45 deg draft per slot.
    fond_plat (mag_slot of the scales): the grown section keeps its bottom at z0, a loft between the two sections."""
    e = pc.esquisse("Fentes_aimants" + s, reperes[0].plan((0, 0, z0)))
    for R in reperes: _rect(e, R, 0, u_ouv + 1, -py/2, py/2, z0)
    pc.cavite(e.finir(), z1 - z0, inverse=True, nom="Fentes_aimants" + s)
    for k, R in enumerate(reperes):
        n = "Entree_aimant_%d%s" % (k + 1, s)
        e = pc.esquisse(n, R.plan((u_ouv - ch, 0, 0), (0, 1, 0), (0, 0, 1)))    # (u, v) = (v, w), normal +u
        e.rect(-py/2, z0, py/2, z1)
        if fond_plat:
            a, d = e.finir(), ch + ext
            e = pc.esquisse(n + "_bout", R.plan((u_ouv + ext, 0, 0), (0, 1, 0), (0, 0, 1)))
            e.rect(-py/2 - d, z0, py/2 + d, z1 + d)
            pc.lissage([a, e.finir()], enleve=True, nom=n)
            continue
        pc.cavite(e.finir(), ch + ext, inverse=True, depouille=45, coins="preserve_curvature", nom=n)

def ergots(pc, reperes, u_f, z0, h, larg, u_max, ch, s=""):
    """Catches (clip_hook, mag_ergot): (u, w) profile extruded by larg across. The bottom follows the slot bottom (z0)
    up to the start of the entry chamfer (u_max - ch) and dips 0.2 into the bottom for the join; beyond that, the
    ramp overhangs the chamfer as in OpenSCAD."""
    ue = min(u_f + 0.3 + 1.5, u_max)                    # end of the ramp
    ub = min(ue, u_max - ch)                            # end of the contact with the bottom
    prof = [(u_f, z0 - 0.2), (u_f, z0 + h), (u_f + 0.3, z0 + h)]
    prof += [(ue, z0)] if ub == ue else [(ue, z0), (ub, z0)]
    prof += [(ub - 0.2, z0 - 0.2)]
    for k, R in enumerate(reperes):
        n = "Ergot_aimant_%d%s" % (k + 1, s)
        e = pc.esquisse(n, R.plan((0, larg/2, 0), (1, 0, 0), (0, 0, 1)))       # (u, v) = (u, w), normal -v
        e.polygone(prof)
        pc.protrusion(e.finir(), larg, nom=n)

def modele(reperes, u0, w0, mag, nom="aimants", couleur="#B8BCC4"):
    """Magnets of the view: one body per magnet, Aimant_1, Aimant_2..."""
    pc = Piece(nom, "Aimant_1", couleur, qualite="standard")
    for k, R in enumerate(reperes):
        e = pc.esquisse("Aimant_%d" % (k + 1), R.plan((0, 0, w0)))
        e.rect(u0, -mag[1]/2, u0 + mag[0], mag[1]/2)
        if k == 0: pc.protrusion(e.finir(), mag[2], nom="Aimant_1")
        else: pc.a_part(e.finir(), mag[2], "Aimant_%d" % (k + 1))
    return pc
