# Snap-fit lid of the level box v2 (OpenSCAD couvercle_place()), in the box frame: lip and groove
# (shared module couvercle.py), ep_couv plate chamfered on top, e-paper screen cheeks (slot closed on the
# stop side over joue_prise, ledge removed beyond), active area window, straight over fen_droit then chamfered at 45 deg.
from sc import *
import param as P
from pieces.commun import cav2d, plan_ext
from modules import couvercle

def ep_rect(e, xr, yr):
    """Rectangle in the screen module frame ([X0, X1], [Y0, Y1]), on a plan_xy."""
    e.rect(P.ep_x0 + xr[0], P.ep_y0 + yr[0], P.ep_x0 + xr[1], P.ep_y0 + yr[1])

def construire():
    pc = Piece("couvercle", "Couvercle", "#FFA500")
    couvercle.levre(pc, P, plan_xy, cav2d, P.hz, P.groove_z)
    # --- plate, top chamfer ---
    e = pc.esquisse("Plaque", plan_xy(P.hz)); plan_ext(e)
    pc.protrusion(e.finir(), P.ep_couv, nom="Plaque")
    pc.chanfrein([(P.encoche_x, P.cav[1] - P.t_par, P.hz + P.ep_couv)], P.chanf, nom="Chanfrein_dessus")
    # --- screen cheeks: block, PCB slot (closed on the stop side), ledge removed outside the grip ---
    # slot and ledge extended 0.5 beyond the inner face of the cheek, into empty space, for a clean cut
    b, z1 = P.ep_b, P.ep_z1
    xj = [[-P.joue_jeu - P.joue_t, P.joue_rail], [b[0] - P.joue_rail, b[0] + P.joue_jeu + P.joue_t]]
    xf = [[-P.joue_jeu, P.joue_rail + 0.5], [b[0] - P.joue_rail - 0.5, b[0] + P.joue_jeu]]
    zj = z1 - P.ep_pcb_t - P.joue_dessous
    e = pc.esquisse("Joues", plan_xy(zj))
    for x in xj: ep_rect(e, x, [-P.joue_butee - 1.5, b[1] + 2])
    pc.protrusion(e.finir(), P.hz - zj, nom="Joues")
    zf = z1 - P.ep_pcb_t - P.joue_fente/2
    e = pc.esquisse("Fentes_joues", plan_xy(zf))
    for x in xf: ep_rect(e, x, [-P.joue_butee, b[1] + 3])
    pc.cavite(e.finir(), P.ep_pcb_t + P.joue_fente, inverse=True, nom="Fentes_joues")
    zr = z1 - P.ep_pcb_t - P.joue_dessous - 1
    e = pc.esquisse("Rebords_joues", plan_xy(zr))
    for x in xf: ep_rect(e, x, [P.joue_prise, b[1] + 3])
    pc.cavite(e.finir(), z1 + P.joue_fente/2 - zr, inverse=True, nom="Rebords_joues")
    # --- window: active area + fen_marge, straight up to fen_droit above the joint, then 45 deg chamfer ---
    aa, m = P.ep_aa, P.fen_marge
    xr, yr = [aa[0] - m, aa[0] + aa[2] + m], [aa[1] - m, aa[1] + aa[3] + m]
    e = pc.esquisse("Fenetre", plan_xy(P.hz - 1)); ep_rect(e, xr, yr)
    pc.cavite(e.finir(), 1 + P.fen_droit, inverse=True, nom="Fenetre")
    e = pc.esquisse("Chanfrein_fenetre", plan_xy(P.hz + P.fen_droit)); ep_rect(e, xr, yr)
    pc.cavite(e.finir(), P.ep_couv - P.fen_droit + 0.5, inverse=True, depouille=45, coins="preserve_curvature",
              nom="Chanfrein_fenetre")
    return [pc]
