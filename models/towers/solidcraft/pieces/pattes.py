# Wood mountings (v2): brackets screwed onto the batten, at bois_d from the axis, on the -Z side. Common to both brackets: deck
# (ring and arm in one piece, hull), mounting plate drilled for dia. 5 countersunk wood screws (heads on the tower side),
# stiffeners. Frames: bottom bracket, that of the bottom stage; top bracket, that of the dripper ring.
import math
from sc import *
import param as P
from pieces.commun import revolution_y, fonction

def plateau(pc, nom, y0, y1, re):
    """Ring of radius re and arm up to the mounting plate, from y0 to y1: hull of the circle and the rectangle (x +-30, z from the
    plate to 0), tangents from the circle to the two corners of the arm. tour.scad sinks the arm 0.01 into the plate, here touching."""
    c = P.pat_platine[0] / 2; zp = -P.bois_d + P.pat_platine[1]
    d = math.hypot(c, zp); th = math.degrees(math.atan2(zp, c) + math.acos(re / d))     # tangent on the +x side
    T = (re * math.cos(math.radians(th)), re * math.sin(math.radians(th)))
    e = pc.esquisse(nom, plan_xz(y1))                 # u = x, v = z; normal -Y: downwards from y1
    e.arc_par(T, (-T[0], T[1]), (0, 0), (0, re))
    e.polyligne([(-T[0], T[1]), (-c, zp), (c, zp), T])
    return fonction(pc, "solid.extrude", "new" if pc.premiere else "join", nom, sketch=e.finir(), distance=num(y1 - y0))

def platine(pc, y0, y1):
    e = pc.esquisse("Platine", plan_xz(y1)); c = P.pat_platine[0] / 2
    e.rect(-c, -P.bois_d, c, -P.bois_d + P.pat_platine[1])
    return fonction(pc, "solid.extrude", "join", "Platine", sketch=e.finir(), distance=num(y1 - y0))

def vis(pc, trous):
    """Screw holes: dia. 5.4 through, 90 deg countersink of dia. 10.4 on the tower-side face (z -192)."""
    for i, (x, y) in enumerate(trous):
        pc.cmd("solid.hole", _controle="fonction", name=pc._nom("Vis_%d" % (i + 1)), targets=[pc.titre],
               position=[num(x), num(y), num(-P.bois_d + P.pat_platine[1])], diameter=num(P.pat_vis[0] + 0.4),
               type="countersink", cs_diameter=num(P.pat_vis[1] + 0.4), cs_angle="90 deg")

def raidisseur(pc, nom, x0, x1, pts):
    """Profile (y, z) extruded along X from x0 to x1 (ext_x of tour.scad)."""
    e = pc.esquisse(nom, plan_yz(x0)); e.polygone(pts)
    return fonction(pc, "solid.extrude", "join", nom, sketch=e.finir(), distance=num(x1 - x0))

def patte_bas():
    pc = Piece("patte_bas", "Patte du bas", "#a0522d")
    y0, y1, re, ra = P.pb_plateau; j = P.pat_jeu * math.sqrt(2)
    plateau(pc, "Plateau", y0, y1, re)
    revolution_y(pc, "Siege", [(0, y0 - 1), (ra, y0 - 1), (ra, P.dc_y(ra - j)), (P.dc_r(y1 + 1) + j, y1 + 1), (0, y1 + 1)], op="cut")
    revolution_y(pc, "Jupe", [(re - P.pb_jupe[0], y0 - P.pb_jupe[1]), (re, y0 - P.pb_jupe[1]), (re, y0), (re - P.pb_jupe[0], y0)])
    platine(pc, P.pb_bas, y1)
    zb = -P.bois_d + P.pat_platine[1]; zf = -math.sqrt((re - P.pb_jupe[0] / 2) ** 2 - P.pb_raid[1] ** 2)
    for s, n in ((1, "Raidisseur_droit"), (-1, "Raidisseur_gauche")):
        x0, x1 = (P.pb_raid[0], P.pb_raid[1]) if s > 0 else (-P.pb_raid[1], -P.pb_raid[0])
        raidisseur(pc, n, x0, x1, [(y0, zb), (y0 - P.pb_raid[2], zb), (y0 - P.pb_raid[3], zf), (y0, zf)])
    vis(pc, P.pb_vis)
    return pc

def patte_haut():
    pc = Piece("patte_haut", "Patte du haut", "#a0522d")
    y0, y1, re, ri = P.ph_anneau
    plateau(pc, "Plateau", y0, y1, re)
    revolution_y(pc, "Alesage", [(0, y0 - 1), (ri, y0 - 1), (ri, y1 - 1), (ri + 2, y1 + 1), (0, y1 + 1)], op="cut")
    platine(pc, P.ph_bas, y1)
    zb = -P.bois_d + P.pat_platine[1]; c = P.ph_raid[2]
    for s, n in ((1, "Raidisseur_droit"), (-1, "Raidisseur_gauche")):
        x0, x1 = (P.ph_raid[0], P.ph_raid[1]) if s > 0 else (-P.ph_raid[1], -P.ph_raid[0])
        raidisseur(pc, n, x0, x1, [(y0, zb), (y0 - c, zb), (y0, zb + c)])
    vis(pc, P.ph_vis)
    return pc
