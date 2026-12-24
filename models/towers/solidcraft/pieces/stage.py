# Stage ("tower stage" v2.4): stage with 3 pockets tilted at 45 deg (60, 180, 300) that each carry a net pot,
# male bayonet below, female on top. v2: without central tube or ribs.
# Construction (same split as tour.scad, fillets apart): outer shell of the stage and bosses of the pockets (truncated cones
# 10 deg extended by two flat tangent flanks: tapered extrusion), minus the recess under each roof (cone
# 15 deg), minus the void (inside of the stage and of the pockets, tapered too), the void being cut back by the
# bottom lip, the shelf and the roof of each pocket, and the net pot seat; then the net pot hole and its 4 lugs, the
# bayonets, and the native SolidCraft fillets where tour.scad rolls balls (boule_roulante).
# Part frame: Y axis, that of the original part. Frame of a pocket (w, t, z): that of tour.scad (sp_rep0);
# pocket at 180 deg built, the two others by pattern.
import math
from sc import *
import param as P
from param import sin, cos, tan
from pieces.commun import revolution_y, baionnette_m, ergot_f, fonction, joindre, AXE_Y

# Without the rolling-ball webs since 23/11/2026 (the author: parts must open fast, simplifying is accepted): fillets
# and rounds of the pocket sharp. With them (CONGES = True), stage.sc was 116 MB and ~1 800 slices, minutes to open.
CONGES = False
WF, WB, W2 = P.sp_w                                   # shelf: front face, back face; underside of the seat
JEU_BILLE = 0.01                                      # see toile()
T_LOIN = 150                                          # flanks extended up to t = 150 (tour.scad: 95), cut by x <= -10

def mat(A=180): return P.m_ry(180 - A) * P.m_rep0
def P_(w, t, z, A=180):
    M = mat(A); p = [w, t, z, 1]
    return [sum(M[i][j] * p[j] for j in range(4)) for i in range(3)]
def D_(w, t, z, A=180):
    M = mat(A); return [M[i][0] * w + M[i][1] * t + M[i][2] * z for i in range(3)]
def plan_w(w, A=180):
    """Section plane w = const of the pocket: u = t, v = z, normal +w."""
    return plc(P_(w, 0, 0, A), D_(0, 1, 0, A), D_(0, 0, 1, A))
def plan_axe(A=180):
    """(w, t) plane of the pocket, pocket axis along u: revolve profiles (w, R) around its axis."""
    return plc(P_(0, 0, 0, A), D_(1, 0, 0, A), D_(0, 1, 0, A))

def section(e, R, T=T_LOIN):
    """Cross-section of the pocket (t, z) for a radius R: arc from 105 to 255 deg and tangent flanks up to t = T (sp_sec)."""
    s = (T - R * cos(105)) / sin(105)
    a, b = (R * cos(105), R * sin(105)), (R * cos(255), R * sin(255))
    fa = (a[0] + s * sin(105), a[1] - s * cos(105)); fb = (b[0] + s * sin(105), b[1] + s * cos(105))
    e.arc_par(a, b, (0, 0), (-R, 0)); e.polyligne([b, fb, fa, a])

def bossage(pc, nom, R0, w1, coupe_bas, r_avant=None):
    """Truncated cone 10 deg (radius R0 at w = -15, decreasing towards +w) and its flanks, from w = -15 to w1, face w1 rounded
    by r_avant (tangent to the cone and the flanks: the slices of sp_So, sp_Si), cut at x <= -10 (stays in the stage) and,
    for the outside, at y >= -70."""
    e = pc.esquisse(nom, plan_w(-15)); section(e, R0)
    fonction(pc, "solid.extrude", "new", nom, nouveau=nom, sketch=e.finir(), distance=num(w1 + 15), taper="-10 deg")
    if CONGES and r_avant:
        R1, T1 = R0 - (w1 + 15) * tan(10), T_LOIN - (w1 + 15) * tan(10)
        pc.cmd("solid.fillet", _controle="fonction", name=pc._nom(nom + "_arrondi"), body=nom, radius=num(r_avant),
               edges=[pt(P_(w1, -R1, 0)), pt(P_(w1, T1, 0))], tangent_chain=True)
    e = pc.esquisse(nom + "_coupe", plan_xy(-150)); e.rect(-300, -70 if coupe_bas else -300, -10, 300)
    fonction(pc, "solid.extrude", "intersect", nom + "_coupe", nom, sketch=e.finir(), distance=300)

def demi_w(pc, nom, corps, w0, garde):
    """Keeps of the body the part w <= w0 (garde < 0) or w >= w0 (garde > 0): sp_demi."""
    e = pc.esquisse(nom, plan_w(w0 - 400 if garde < 0 else w0)); e.rect(-400, -400, 400, 400)
    fonction(pc, "solid.extrude", "intersect", nom, corps, sketch=e.finir(), distance=400)

def toit(pc, nom, w0, R):
    """Under a roof: 15 deg cone with axis parallel to w (t = sp_tr), from w0 to 130, radius from 150 to R(w), +-16 deg (sp_toit)."""
    u = D_(1, 0, 0); v = D_(0, cos(16), -sin(16))               # normal (0, sin 16, cos 16): towards +z
    e = pc.esquisse(nom, plc(P_(0, P.sp_tr, 0), u, v))
    e.polygone([(w0, 150), (w0, R(w0)), (130, R(130)), (130, 150)])
    fonction(pc, "solid.revolve", "new", nom, nouveau=nom, sketch=e.finir(), axis="x", angle="32 deg")

def trois(pc, corps, nom):
    """The pocket body at 180 and its two copies at 300 and 60 deg."""
    pc.cmd("solid.pattern.circular", _controle="fonction", bodies=[corps], axis="Y", count=3, name=pc._nom(nom))
    return [corps, corps + " (2)", corps + " (3)"]

def combiner(pc, cible, outils, op, nom):
    pc.cmd("solid.combine", _controle="fonction", target=cible, tools=list(outils), operation=op, name=pc._nom(nom))

def centres(T, pas=0.5):
    """Waypoints of the ball pipe: the cubic spline through the slice centres (arc length parameter),
    resampled at a regular step. Through the centres themselves, very unevenly spaced (0.735 then 0.096 on sp_chA),
    the control net of the pipe folds back and SMLib rejects the result ("Control Net doubles back").
    Step of 0.5, lengthened if needed (400 intervals at most)."""
    from scipy.interpolate import CubicSpline
    import numpy as np
    p = np.array([c for c, d1, d2 in T], float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    n = min(400, max(8, int(math.ceil(s[-1] / pas))))      # sketch.spline3d: 500 points at most
    return [list(q) for q in CubicSpline(s, p)(np.linspace(0, s[-1], n + 1))]

def toile(pc, nom, T, r, h, large=False):
    """Rolling-ball fillet (boule_roulante of tour.scad): the corner between the ball and the edge, slice by slice.
    Each slice [centre, d1, d2] (pocket frame) gives a pentagon in the (d1, d2) plane: contacts at r + 0.03
    (r + 0.06 if large; OpenSCAD: r + 0.01), then at r + h, and the corner at 0.1 + h beyond the edge; loft of the
    pentagons (50 at most per loft, the next ones joined), minus the pipe of radius r along a spline through the
    centres (OpenSCAD: pairwise hulls of balls).
    Slices dropped at the chain end where the two faces become tangent (less than 10 deg between d1 and d2: the
    web there is less than r (1 - cos 5) = 0.008 mm thick for R2, and its pentagons degenerate). Ball of r - JEU_BILLE:
    at exactly r, the pipe is tangent to both faces and the SMLib booleans fail ("no radial edge use
    classifies the face's edge use", checked on 18/11/2026); 0.01 less, it clearly leaves them and the fillet
    meets them with a step of a few hundredths. large: ball of r + 2 JEU_BILLE, for the webs of sp_chA, which
    start on the flank where the boss is already rounded by the same balls (native fillet): at r - 0.01, there would remain
    a 0.01 shell between two parallel surfaces ("Bad Loop Orient"). Not r + 0.01: the ball then rolls on
    the R10 fillet (R11.5 for the void), made by a ball of r - 0.01, 12 from its centre; 2.01 + 9.99 = 12, again a
    tangency ("partially Coincident Edges"). At r + 0.02, it goes 0.01 into it. Contacts 0.04 beyond the pipe, not
    at r + 0.01 like OpenSCAD: the R2 web rolling on the R10 fillet (ball of 9.99) would put its contacts at
    12 - 2.01 = 9.99, right on the pipe ("Face has Coincident Edges"); same for r3.5 on R8.5."""
    ok = [math.degrees(math.acos(max(-1, min(1, dot(t[1], t[2]))))) >= 10 for t in T]
    i0 = ok.index(True); i1 = len(ok) - ok[::-1].index(True)
    if not all(ok[i0:i1]): raise ValueError("%s : tranches de moins de 10 deg au milieu de la chaine" % nom)
    T = T[i0:i1]
    jeu = 2 * JEU_BILLE if large else -JEU_BILLE; k = jeu + 0.04           # pipe r + jeu, contacts 0.04 beyond
    secs = []
    for i, (c, d1, d2) in enumerate(T):
        c, d1, d2 = P_(*c), unit(D_(*d1)), unit(D_(*d2))
        e2 = unit(sub(d2, mul(d1, dot(d1, d2)))); s = add(d1, d2)
        q = [add(c, mul(d1, r + k)), add(c, mul(d1, r + h)),
             add(add(c, mul(s, r / (1 + dot(d1, d2)))), mul(unit(s), 0.1 + h)), add(c, mul(d2, r + h)), add(c, mul(d2, r + k))]
        e = pc.esquisse("%s_%d" % (nom, i), plc(c, d1, e2)); e.polygone([e.uv(p) for p in q]); secs.append(e.finir())
    i, j = 0, 0
    while i < len(secs) - 1:
        b = min(i + 49, len(secs) - 1); j += 1
        fonction(pc, "solid.loft", "new" if i == 0 else "join", "%s_lissage%d" % (nom, j), nom, nouveau=nom,
                 sections=[{"sketch": s} for s in secs[i:b + 1]])
        i = b
    ch = "Esq_%s_centres" % nom
    pc.cmd("sketch.create", plane={"origin": [0, 0, 0], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}, name=ch)
    pc.cmd("sketch.options", sketch_3d=True)
    pc.cmd("sketch.spline3d", points=[pt(P_(*c)) for c in centres(T)])
    pc.cmd("sketch.finish")
    fonction(pc, "solid.pipe", "cut", nom + "_bille", nom, path_sketch=ch, path=["w1"],
             diameter=num(2 * (r + jeu)))
    return nom

def ergots2d(e):
    """Outline of the net pot hole seen from the front (t, z): ring R32.5 to R45 and 4 lugs inwards down to R30, between
    two chords (normals at a +- 25 deg, at 32.5 cos 45 from the centre), rounded ends R2, fillets R2 against the ring
    (sp_ergots2d: opening then closing of radius 2)."""
    d = 32.5 * cos(45); r = 2
    e.cercle((0, 0), 45)
    pts = []
    for k in range(4):
        a = 45 + 90 * k
        for s in (-1, 1):                              # side of the chord with normal a + 25 s
            n = a + 25 * s
            # rounded end (convex): centre at 32 from the centre, at d + 2 from the chord
            ab = n - s * math.degrees(math.acos((d + r) / (30 + r)))
            cb = (32 * cos(ab), 32 * sin(ab))
            tb_arc, tb_lig = (30 * cos(ab), 30 * sin(ab)), (cb[0] - r * cos(n), cb[1] - r * sin(n))
            # fillet against the ring (concave): centre at 30.5 from the centre, at d - 2 from the chord
            ac = n - s * math.degrees(math.acos((d - r) / (32.5 - r)))
            cc = (30.5 * cos(ac), 30.5 * sin(ac))
            tc_arc, tc_lig = (32.5 * cos(ac), 32.5 * sin(ac)), (cc[0] + r * cos(n), cc[1] + r * sin(n))
            pts.append((s, a, cb, tb_arc, tb_lig, cc, tc_arc, tc_lig))
    # walk of the inner outline counterclockwise: for each lug, side s = -1 then s = +1
    def court(p, q, c):
        e.arc_par(p, q, c, add(c, add(unit(sub(p, c)), unit(sub(q, c)))))
    for k in range(4):
        m, p = pts[2 * k + 1], pts[2 * k]                # side of decreasing angles (chord with normal a + 25), then the other
        _, a, cb, tba, tbl, cc, tca, tcl = m
        court(tca, tcl, cc); e.seg(tcl, tbl); court(tbl, tba, cb)
        _, _, cb2, tba2, tbl2, cc2, tca2, tcl2 = p
        e.arc_par(tba, tba2, (0, 0), (30 * cos(a), 30 * sin(a)))        # end R30
        court(tba2, tbl2, cb2); e.seg(tbl2, tcl2); court(tcl2, tca2, cc2)
        nxt = pts[(2 * k + 3) % 8]
        e.arc_par(tca2, nxt[6], (0, 0), (32.5 * cos(a + 45), 32.5 * sin(a + 45)))   # ring R32.5 up to the next lug

def construire():
    pc = Piece("stage", "Etage", "#008080", qualite="fine")
    import pieces.chaines as C
    # ---- outside: shell, pocket bosses (front face rounded R2), R10 fillet against the stage (sp_Or_plus) ----
    revolution_y(pc, "Enveloppe", P.stage_o)
    bossage(pc, "Poche_ext", P.sp_Ro(-15), WF, True, 2)
    if CONGES:
        toile(pc, "Conge_pot", C.TA, 10, 1); demi_w(pc, "Conge_pot_avant", "Conge_pot", WF, -1)
        combiner(pc, "Poche_ext", ["Conge_pot"], "join", "Poche_conge")
    combiner(pc, pc.titre, trois(pc, "Poche_ext", "Poches_ext"), "join", "Poches_ext_jointes")
    if CONGES:                                         # R2 round of the front face along the R10 fillet (sp_Or_moins)
        toile(pc, "Arrondi_avant_g", C.sp_chA(-1), 2, 0.3, True); toile(pc, "Arrondi_avant_d", C.sp_chA(1), 2, 0.3, True)
        combiner(pc, "Arrondi_avant_g", ["Arrondi_avant_d"], "join", "Arrondis_avant")
        combiner(pc, pc.titre, trois(pc, "Arrondi_avant_g", "Arrondis_avant_3"), "cut", "Arrondis_avant_coupes")
    # ---- recess under the roof: R10 round against the stage, minus the R2 fillet against the shelf (sp_Cr) ----
    toit(pc, "Evidement", WF, P.sp_Rto)
    if CONGES:
        toile(pc, "Arrondi_toit", C.TBo, 10, 1); demi_w(pc, "Arrondi_toit_avant", "Arrondi_toit", WF, 1)
        combiner(pc, "Evidement", ["Arrondi_toit"], "join", "Evidement_arrondi")
        toile(pc, "Conge_toit", C.chB, 2, 0.3)
        combiner(pc, "Evidement", ["Conge_toit"], "cut", "Evidement_conge")
    combiner(pc, pc.titre, trois(pc, "Evidement", "Evidements"), "cut", "Evidements_coupes")
    # ---- void: inside of the stage and of the pockets (back of the shelf blended R0.5, R11.5 round against the stage) ----
    revolution_y(pc, "Vide", P.stage_v, op="new", nouveau="Vide")
    bossage(pc, "Poche_int", P.sp_Ri(-15), WB, False, 0.5)
    if CONGES:
        toile(pc, "Vide_pot", C.TA, 11.5, 1); demi_w(pc, "Vide_pot_arriere", "Vide_pot", WB, -1)
        combiner(pc, "Poche_int", ["Vide_pot"], "join", "Poche_int_conge")
    combiner(pc, "Vide", trois(pc, "Poche_int", "Poches_int"), "join", "Poches_int_jointes")
    if CONGES:                                         # R0.5 fillet of the back of the shelf along the round (sp_Vr_moins)
        toile(pc, "Conge_dos_g", C.sp_chA(-1), 0.5, 0.3, True); toile(pc, "Conge_dos_d", C.sp_chA(1), 0.5, 0.3, True)
        combiner(pc, "Conge_dos_g", ["Conge_dos_d"], "join", "Conges_dos")
        combiner(pc, "Vide", trois(pc, "Conge_dos_g", "Conges_dos_3"), "cut", "Conges_dos_coupes")
    revolution_y(pc, "Levre", P.stage_levre, op="cut", corps="Vide")
    # shelf and roof protected from the void: R8.5 fillet against the stage, minus the r3.5 round at the back (sp_Pr)
    toit(pc, "Toit", WB, P.sp_Rti)
    if CONGES:
        toile(pc, "Conge_toit_int", C.TBo, 8.5, 1); demi_w(pc, "Conge_toit_int_arriere", "Conge_toit_int", WB, 1)
        combiner(pc, "Toit", ["Conge_toit_int"], "join", "Toit_conge")
        toile(pc, "Arrondi_dos", C.chB, 3.5, 0.5)
        combiner(pc, "Toit", ["Arrondi_dos"], "cut", "Toit_arrondi")
    combiner(pc, "Vide", trois(pc, "Toit", "Toits"), "cut", "Toits_proteges")
    for A in P.stage_poches:                          # net pot seat; at 180, chamfer up to R36.5 at the back of the shelf
        prof = [(W2, 29), (W2, 34.5), (WB, 36.5), (WB + 0.3, 36.5), (WB + 0.3, 29)] if A == 180 else \
               [(W2, 29), (W2, 35), (WB + 0.3, 35), (WB + 0.3, 29)]
        e = pc.esquisse("Siege_%d" % A, plan_axe(A)); e.polygone(prof)
        fonction(pc, "solid.revolve", "cut", "Siege_%d" % A, "Vide", sketch=e.finir(), axis="x", angle="360 deg")
    combiner(pc, pc.titre, ["Vide"], "cut", "Vide_coupe")
    # ---- bayonets ----
    ergot_f(pc, "Baionnette_f", P.stage_ergots_f)
    baionnette_m(pc, "Baionnette_m", P.stage_ergots_m, P.stage_ergots_bas)
    # ---- net pot hole and its lugs ----
    e = pc.esquisse("Trou", plan_w(W2 - 1)); e.cercle((0, 0), 32.5)
    fonction(pc, "solid.extrude", "new", "Trou", nouveau="Trou", sketch=e.finir(), distance=num(WF - W2 + 2))
    e = pc.esquisse("Ergots", plan_w(W2 - 1)); ergots2d(e)
    fonction(pc, "solid.extrude", "new", "Ergots", nouveau="Ergots", sketch=e.finir(), distance=num(WF - W2 + 2))
    e = pc.esquisse("Ergots_profil", plan_axe())
    e.polygone([(WF + 2, 30), (WB, 30), (W2, 32), (W2 - 2, 32), (W2 - 2, 40), (WF + 2, 40)])
    fonction(pc, "solid.revolve", "intersect", "Ergots_profil", "Ergots", sketch=e.finir(), axis="x", angle="360 deg")
    combiner(pc, "Trou", ["Ergots"], "cut", "Trou_ergots")
    combiner(pc, pc.titre, trois(pc, "Trou", "Trous"), "cut", "Trous_coupes")
    return [pc]
