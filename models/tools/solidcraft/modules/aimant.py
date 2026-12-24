# 19 x 9 x 4.6 magnets slid from outside into the bottom of a box, until a catch clicks (OpenSCAD mag_socle,
# mag_logement, mag_ergot and aimants, identical in the pump v2 and valve boxes; dimensions of the
# scales). A BASE against the wall carries the pocket roof, the pocket going through the wall flush with the bottom; chamfered
# entry (sides and roof, not the underside); catch on the skin, at the entry, cut by the bottom chamfer of the box.
# Pocket frame (aimants_cadre, aimant_frame): u across (pocket centered), v up from the underside
# of the box, w along the pocket, w = 0 on the inner face of the wall, w = t_par on its outer face, w < 0
# inward; right-handed (an OpenSCAD mirror is done by flipping u, the pocket being symmetric).
# Parameters P: mag, mag_jeu, mag_peau, mag_paroi, mag_h, mag_w, mag_l, t_bas, clip_w, clip_h, clip_plat, clip_rampe,
# t_fond, t_par, chanf.
from sc import *

def _plan_v(R, v):
    """Horizontal plane of the frame at height v, normal +v: (u, v) = (w, u)."""
    return R.plan((0, v, 0), (0, 0, 1), (1, 0, 0))

def _rects(e, reperes, u, v, w):
    """Rectangle [u0, u1] x [w0, w1] at height v of each pocket, in sketch e (common plane)."""
    for R in reperes:
        e.polygone([e.uv(R.p(a, v, b)) for a, b in ((u[0], w[0]), (u[1], w[0]), (u[1], w[1]), (u[0], w[1]))])

def socles(pc, P, reperes, s=""):
    """Bases against the wall, from the top of the bottom to the top of the roof (t_bas)."""
    e = pc.esquisse("Socles_aimants" + s, _plan_v(reperes[0], P.t_fond))
    a = P.mag_w/2 + P.mag_paroi
    _rects(e, reperes, (-a, a), P.t_fond, (P.t_par - P.mag_l - P.mag_paroi, 0))
    pc.protrusion(e.finir(), P.t_bas - P.t_fond, nom="Socles_aimants" + s)

def logements(pc, P, reperes, s=""):
    """Pockets, from the stop through the wall, and their entry chamfered at 45 deg over 0.5 (sides and roof),
    extended 0.5 outside: one loft per pocket."""
    e = pc.esquisse("Logements_aimants" + s, _plan_v(reperes[0], P.mag_peau))
    _rects(e, reperes, (-P.mag_w/2, P.mag_w/2), P.mag_peau, (P.t_par - P.mag_l, P.t_par + 1))
    pc.cavite(e.finir(), P.mag_h, inverse=True, nom="Logements_aimants" + s)
    for i, R in enumerate(reperes):
        sec = []
        for k, (w, d) in enumerate(((P.t_par - 0.5, 0), (P.t_par + 0.5, 1))):
            e = pc.esquisse("Entree_aimant%d_%d%s" % (i + 1, k + 1, s), R.plan((0, 0, w), (1, 0, 0), (0, 1, 0)))
            e.rect(-P.mag_w/2 - d, P.mag_peau, P.mag_w/2 + d, P.mag_peau + P.mag_h + d)
            sec.append(e.finir())
        pc.lissage(sec, enleve=True, nom="Entree_aimant%d%s" % (i + 1, s))

def profil_ergot(P):
    """Catch profile (w, v), already cut by the bottom chamfer like the OpenSCAD intersection: flat at clip_h
    above the skin, clip_rampe ramp toward the outside, and 0.2 into the skin for the join."""
    wf = P.t_par - P.clip_rampe - P.clip_plat
    v0, vh = P.mag_peau, P.mag_peau + P.clip_h
    a, b = (wf + P.clip_plat, vh), (wf + P.clip_plat + P.clip_rampe, v0)        # ramp from a to b
    def ch(v): return v + P.t_par - P.chanf                                   # bottom chamfer: w = ch(v)
    t = (ch(a[1]) - a[0]) / ((b[0] - a[0]) - (b[1] - a[1]))
    i = (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
    vb = v0 - 0.2
    return [(wf, vb), (wf, vh), a, i, (ch(vb), vb)]

def ergots(pc, P, reperes, s=""):
    """Catches, to add after the pockets: profile extruded by clip_w across, centered."""
    prof = profil_ergot(P)
    for i, R in enumerate(reperes):
        n = "Ergot%d%s" % (i + 1, s)
        e = pc.esquisse(n, R.plan((-P.clip_w/2, 0, 0), (0, 1, 0), (0, 0, 1)))   # (u, v) = (v, w), normal +u
        e.polygone([(v, w) for w, v in prof])
        pc.protrusion(e.finir(), P.clip_w, nom=n)

def modele(P, reperes, nom="aimants", titre="Aimant_1", couleur="#9AA3AB"):
    """Magnets of the 3D view, against the stop at the end of their pocket (OpenSCAD aimants_modele): one body each."""
    pc = Piece(nom, titre, couleur, qualite="standard")
    for i, R in enumerate(reperes):
        v0 = P.mag_peau + P.mag_jeu[2]/2
        e = pc.esquisse("Aimant_%d" % (i + 1), _plan_v(R, v0))
        w0 = P.t_par - P.mag_l
        e.rect(w0, -P.mag[1]/2, w0 + P.mag[0], P.mag[1]/2)
        if i == 0: pc.protrusion(e.finir(), P.mag[2], nom="Aimant_1")
        else: pc.a_part(e.finir(), P.mag[2], "Aimant_%d" % (i + 1))
    return pc
