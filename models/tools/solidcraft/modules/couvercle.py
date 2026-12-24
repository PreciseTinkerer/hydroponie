# Snap-fit lid, shared by the pump v2, level v1 and v2 and valve boxes (couvercle_place(), bourrelets() and
# entry chamfer of their .scad files): lip under the plate at lip_fit from the cavity walls, V groove all around,
# body beads facing the groove, lip entry chamfer in the body. The plate, its chamfers and
# the bead segments are specific to each box.
# Dimensions: same names in the box param.py (lip_t, lip_h, lip_fit, gorge_p, gorge_l, bead_d, bead_l, entree).
# The box provides:
#   plan(h)        horizontal sketch plane at height h, normal toward the lid
#   cav2d(e, d)    cavity outline offset by d (<= 0: inward), drawn in a sketch on that plane
#   joint, gorge   heights of the body top (y_joint, hz) and of the groove middle (groove_y, groove_z)
import math

def levre(pc, P, plan, cav2d, joint, gorge):
    """Solid lip (straight bottom, two frustums for the groove, straight top), then its hollow of thickness lip_t, up to above
    the joint: first features of the lid, before the plate. The OpenSCAD groove (hull of two offsets toward
    the inside of the cavity) is made by the draft of two frustums from the groove bottom: flat flanks mitred
    at sharp corners, cones at the roundings, like the hull."""
    gl = P.gorge_l
    dg = -P.lip_fit - P.gorge_p                                 # groove bottom
    pente = math.degrees(math.atan(P.gorge_p / gl))             # 29.36 deg: 0.45 over 0.8
    h0 = joint - P.lip_h                                        # lip bottom
    e = pc.esquisse("Levre_bas", plan(h0)); cav2d(e, -P.lip_fit)
    pc.protrusion(e.finir(), gorge - gl - h0, nom="Levre_bas")
    e = pc.esquisse("Gorge_bas", plan(gorge)); cav2d(e, dg)
    pc.protrusion(e.finir(), gl, inverse=True, depouille=pente, coins="preserve_curvature", nom="Gorge_bas")
    e = pc.esquisse("Gorge_haut", plan(gorge)); cav2d(e, dg)
    pc.protrusion(e.finir(), gl, depouille=pente, coins="preserve_curvature", nom="Gorge_haut")
    e = pc.esquisse("Levre_haut", plan(gorge + gl)); cav2d(e, -P.lip_fit)
    pc.protrusion(e.finir(), joint - gorge - gl, nom="Levre_haut")
    e = pc.esquisse("Creux_levre", plan(h0)); cav2d(e, -P.lip_fit - P.lip_t)
    pc.cavite(e.finir(), P.lip_h + 0.5, inverse=True, nom="Creux_levre")

def entree_levre(pc, P, plan, cav2d, joint):
    """Lip entry chamfer in the body: 45 deg over entree, arcs around the sharp corners (OpenSCAD offset(r))."""
    e = pc.esquisse("Entree_levre", plan(joint - P.entree)); cav2d(e)
    pc.cavite(e.finir(), 2 * P.entree, inverse=True, depouille=45, coins="round", nom="Entree_levre")

def profil_bourrelet(P, w, s, gorge):
    """Bead profile, (n, h): n normal to the wall, h the height. Triangle protruding bead_d + lip_fit
    from face w of the wall (s: direction from the wall inward, +1 or -1), from gorge - bead_l to gorge + bead_l,
    extended 0.3 into the wall for the join. Extruded along the wall over the length of one segment."""
    h, l = P.bead_d + P.lip_fit, P.bead_l
    return [(w - 0.3 * s, gorge - l), (w, gorge - l), (w + h * s, gorge), (w, gorge + l), (w - 0.3 * s, gorge + l)]
