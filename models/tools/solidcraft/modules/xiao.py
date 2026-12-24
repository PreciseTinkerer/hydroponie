# XIAO ESP32-C6 and its latch, generation of the pump box v2, the level box v1 and the valve box
# (OpenSCAD modules xiao_semelle, xiao_mount, usb_cut, vr_cuts, verrou_profil and verrou, identical in the three .scad files),
# reused by the measuring box and the scales (v11: pockets without relief and connector without pocket; v11 and E1: without
# pad, xiao_pad = 0).
# XIAO frame (xiao_frame): x inward from the connector wall (x_mur: outer face of that wall),
# y across, z from the underside of the box. Parameters P: xiao_*, usb_*, vr_*, x_mur, t_fond, t_ar, floor_t, paroi_usb.
from sc import *

def socle(pc, P, R, s=""):
    """Pad on the bottom (xiao_semelle), bed, rear stop and U guides (xiao_mount)."""
    xb, yb = P.xiao_b
    xs0, sx1 = P.x_mur + P.t_ar, xb/2 + P.xiao_stop_gap + P.xiao_stop_t
    if P.xiao_pad > 0:
        e = pc.esquisse("Semelle_XIAO" + s, R.plan((0, 0, P.t_fond)))
        e.polygone([(xs0, -18.2), (8.0, -18.2), (8.0, -10.8), (sx1, -10.8), (sx1, 10.8), (8.0, 10.8), (8.0, 18.2), (xs0, 18.2)])
        pc.protrusion(e.finir(), P.xiao_pad, nom="Semelle_XIAO" + s)
    # bed set back 2 mm from the long sides: room for the solder joints of the castellated pins
    e = pc.esquisse("Lit_XIAO" + s, R.plan((0, 0, P.floor_t)))
    e.rect(-xb/2 + P.xiao_lit_x0, -yb/2 + 2, xb/2 - 0.5, yb/2 - 2)
    pc.protrusion(e.finir(), P.xiao_bed - P.floor_t, nom="Lit_XIAO" + s)
    # rear stop and side guides as a single U, 0.1 mm below the top of the PCB
    x0, xg = xb/2 + P.xiao_stop_gap, 8.8
    ye, yi = yb/2 + 1.65, yb/2 + 0.15
    e = pc.esquisse("Butee_XIAO" + s, R.plan((0, 0, P.floor_t)))
    e.polygone([(xg, -ye), (sx1, -ye), (sx1, ye), (xg, ye), (xg, yi), (x0, yi), (x0, -yi), (xg, -yi)])
    pc.protrusion(e.finir(), P.xiao_bed + P.xiao_t - 0.1 - P.floor_t, nom="Butee_XIAO" + s)

def prise(pc, P, R, s="", poche=True):
    """USB-C connector hole in the wall, and inner pocket that thins the wall to paroi_usb (usb_cut)."""
    w, h = P.usb_r[0] + P.usb_clear[0], P.usb_r[1] + P.usb_clear[1]
    e = pc.esquisse("Prise_USB" + s, R.plan((P.x_mur - 1, 0, 0), (0, 0, 1), (0, 1, 0)))   # (u, v) = (z, y), normal -x
    e.rect(P.usb_z - h/2, -w/2, P.usb_z + h/2, w/2)
    pc.cavite(e.finir(), P.t_ar + 2, nom="Prise_USB" + s)
    if not poche: return
    e = pc.esquisse("Poche_prise" + s, R.plan((P.x_mur + P.paroi_usb, 0, 0), (0, 0, 1), (0, 1, 0)))
    e.rect(P.floor_t, -P.xiao_b[1]/2 - 0.5, P.usb_z + P.usb_r[1]/2 + 2.5, P.xiao_b[1]/2 + 0.5)
    pc.cavite(e.finir(), P.t_ar - P.paroi_usb, nom="Poche_prise" + s)

def poches_verrou(pc, P, R, s="", degagement=True):
    """Pockets for the latch legs (vr_cuts): under the tooth, the leg and the passage above the bottom, one per side.
    Without relief (scale v11): the pocket rises floor_t above its bottom, the notch up to the tooth."""
    y1, y2 = P.vr_post_out - P.vr_tooth - 0.1, P.vr_post_out
    y3 = P.vr_post_out + P.vr_jeu + P.vr_leg_t + P.vr_tooth + 0.4
    zb, zm, zh, zt = P.vr_pocket_z, P.vr_tooth_z, P.floor_t + P.vr_pocket_z, P.vr_top + 1
    poly = [(y1, zb), (y3, zb), (y3, zt), (y1, zt), (y1, P.floor_t), (y2, P.floor_t), (y2, zm), (y1, zm)]
    if not degagement: poly = [(y1, zb), (y3, zb), (y3, zb + P.floor_t), (y2, zb + P.floor_t), (y2, zm), (y1, zm)]
    x0 = P.vr_x - P.vr_w/2 - 0.3
    e = pc.esquisse("Poches_verrou" + s, R.plan((x0, 0, 0), (0, 1, 0), (0, 0, 1)))     # (u, v) = (y, z), normal +x
    for sg in (1, -1): e.polygone([(sg * y, z) for y, z in poly])
    pc.cavite(e.finir(), P.vr_w + 0.6, inverse=True, nom="Poches_verrou" + s)

def verrou(P, R, nom="verrou", titre="Verrou", couleur="#E0833A"):
    """The latch, a separate part (verrou_profil extruded by vr_w along x): bar, rest on the shield can, toothed legs.
    vr_slot > 0 (scale v11): slot of vr_slot between the bar and each leg, under the web that connects them."""
    pc = Piece(nom, titre, couleur)
    yl, yo, yd, yp = P.vr_leg_in, P.vr_leg_out, P.vr_leg_in - P.vr_tooth, P.vr_pad_y/2
    zw, zv = P.vr_tooth_z, P.vr_top - P.vr_web_t
    fente = [(zv, yl), (zv, yl - P.vr_slot), (P.vr_bar_z0, yl - P.vr_slot)] if P.vr_slot > 0 else [(P.vr_bar_z0, yl)]
    demi = [(P.vr_top, yo), (P.vr_leg_z0, yo), (P.vr_leg_z0, yl), (zw - 0.4, yd), (zw, yd), (zw, yl)] + fente + [
            (P.vr_bar_z0, yp), (P.vr_can + P.vr_pad_gap, yp)]
    contour = demi + [(z, -y) for z, y in reversed(demi)]
    e = pc.esquisse("Profil", R.plan((P.vr_x - P.vr_w/2, 0, 0), (0, 1, 0), (0, 0, 1)))  # (u, v) = (y, z), normal +x
    e.polygone([(y, z) for z, y in contour])
    pc.protrusion(e.finir(), P.vr_w, nom="Verrou")
    return pc
