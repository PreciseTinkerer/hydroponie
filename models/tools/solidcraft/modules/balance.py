# TAL220 scale (balance_tal220.scad v11 and balance_tal220_ecran.scad E1): what the two bases have in common
# (O2 outline, fixed block and its rail, rib, magnet bases, mounting holes, M5, cable notch), tray, spacer, and the
# purchased parts of the view (load cell, screws, NAU7802, XIAO). Scale frame: X left-right, Y back (-) / front (+),
# Z vertical, load cell centered at X = Y = 0. Parameters P: the param.py of each scale (same names as the .scad files);
# P.o2 = [x0, x1, y0, y1] of the base outline (OpenSCAD O2(0)).
import math
from sc import *

def _contour(e, pts, rs, z):
    """Convex polygon pts (part points at height z) with corners rounded to radius rs[i] (0: sharp corner)."""
    q = [e.uv((x, y, z)) for x, y in pts]
    n = len(q); coins = []
    for i in range(n):
        a, b, c = q[i - 1], q[i], q[(i + 1) % n]
        if rs[i] <= 1e-9: coins.append((b, b, None, b)); continue
        d1, d2 = unit(sub(a, b)), unit(sub(c, b))
        th = math.acos(max(-1, min(1, dot(d1, d2))))
        t, h = rs[i] / math.tan(th / 2), rs[i] / math.sin(th / 2)
        coins.append((add(b, mul(d1, t)), add(b, mul(d2, t)), add(b, mul(unit(add(d1, d2)), h)), b))
    for i in range(n):
        p1, p2, cc, b = coins[i]
        if cc is not None: e.arc_par(p1, p2, cc, b)
        e.seg(p2, coins[(i + 1) % n][0])

def _poly(e, pts, r, z):
    if r > 1e-9: _contour(e, pts, [r] * len(pts), z)
    else: e.polygone([e.uv((x, y, z)) for x, y in pts])

def o2(e, P, d=0, x_max=None):
    """O2(d): base outline offset by d (< 0 inward), corners R base_r + d, in a horizontal sketch.
    x_max: cut at x = x_max (OpenSCAD jusqua_x), in the straight part of the outline: sharp corners on that side."""
    x0, x1, y0, y1 = P.o2
    r, z = P.base_r + d, e.plan[0][2]
    if x_max is None: return _poly(e, [(x0 - d, y0 - d), (x1 + d, y0 - d), (x1 + d, y1 + d), (x0 - d, y1 + d)], r, z)
    if x_max > x1 + d - r: raise ValueError("o2 : coupe a x = %g dans l'arrondi" % x_max)
    _contour(e, [(x0 - d, y0 - d), (x_max, y0 - d), (x_max, y1 + d), (x0 - d, y1 + d)], [r, 0, 0, r], z)

def rrect(e, c, x, y, r):
    """OpenSCAD rrect(x, y, h, r): rectangle x * y centered at c, corners R r, in a horizontal sketch."""
    _poly(e, [(c[0] - x/2, c[1] - y/2), (c[0] + x/2, c[1] - y/2), (c[0] + x/2, c[1] + y/2), (c[0] - x/2, c[1] + y/2)],
          r, e.plan[0][2])

def rect_xy(e, x0, y0, x1, y1):
    _poly(e, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 0, e.plan[0][2])

def plan_zx(y):
    """Plane y = const, normal -Y: (u, v) = (X, Z)."""
    return plc((0, y, 0), (1, 0, 0), (0, 0, 1))

def reperes_aimants(P):
    """Frame of each slot (aimant_fente.py): u from the stop toward the face where it opens, and stop -> face distance.
    mag_pos: [x, y] (face +-X by the sign of x, v11) or [x, y, face] (E1)."""
    rot = {"+x": (1, 0), "-x": (-1, 0), "+y": (0, 1), "-y": (0, -1)}
    x0, x1, y0, y1 = P.o2
    R, U = [], []
    for p in P.mag_pos:
        f = p[2] if len(p) > 2 else ("+x" if p[0] > 0 else "-x")
        ux, uy = rot[f]
        R.append(Repere((p[0] - ux*P.mag_px/2, p[1] - uy*P.mag_px/2, 0), (ux, uy, 0), (-uy, ux, 0), (0, 0, 1)))
        U.append({"+x": x1 - p[0], "-x": p[0] - x0, "+y": y1 - p[1], "-y": p[1] - y0}[f] + P.mag_px/2)
    if max(U) - min(U) > 1e-9: raise ValueError("fentes d'aimant a des distances differentes de leur face : %s" % U)
    return R, U[0]

def socles_aimants(pc, P, reperes, u_ouv):
    """mag_pad: block under each slot, from the underside to mag_pad_h, mag_wall around, stopped 0.5 from the face."""
    e = pc.esquisse("Socles_aimants", plan_xy(0))
    w = P.mag_py/2 + P.mag_wall
    for R in reperes:
        e.polygone([e.uv(R.p(u, v, 0)) for u, v in ((-P.mag_wall, -w), (u_ouv - 0.5, -w), (u_ouv - 0.5, w), (-P.mag_wall, w))])
    pc.protrusion(e.finir(), P.mag_pad_h, nom="Socles_aimants")

def bloc_fixe(pc, P):
    """Fixed block of the load cell (two blocks), side rail on one side (cell_rails), rib under the load cell."""
    y0 = -P.cell_l/2 - 2
    e = pc.esquisse("Bloc_fixe", plan_xy(P.floor_t)); rect_xy(e, -P.boss_w/2, y0, P.boss_w/2, y0 + P.boss_len)
    pc.protrusion(e.finir(), P.boss_z1 - P.floor_t, nom="Bloc_fixe")
    e = pc.esquisse("Appui_cellule", plan_xy(P.floor_t)); rect_xy(e, -P.boss_w/2, y0, P.boss_w/2, y0 + P.pad_len + 2)
    pc.protrusion(e.finir(), P.cell_z0 - P.floor_t, nom="Appui_cellule")
    s = P.cell_rail_side
    x0 = s*(P.cell_s/2 + P.cell_side_clear); x1 = x0 + s*P.cell_rail_t
    z0, z1, c = P.cell_z0, P.cell_z0 + P.cell_rail_h, s*P.cell_rail_ch
    e = pc.esquisse("Rail", plan_zx(y0 + P.pad_len + 2))                    # normal -Y
    e.polygone([(x0, z0), (x1, z0), (x1, z1), (x0 + c, z1), (x0, z1 - P.cell_rail_ch)])
    pc.protrusion(e.finir(), P.pad_len + 2, nom="Rail")
    e = pc.esquisse("Nervure", plan_xy(P.floor_t))
    rect_xy(e, -P.rib_w/2, y0 + P.boss_len, P.rib_w/2, P.o2[3] - P.wall_t)
    pc.protrusion(e.finir(), P.rib_z1 - P.floor_t, nom="Nervure")

def percages(pc, P):
    """Base mounting holes (countersunk on the inner side), M5 from below and their counterbore, cable notch at the foot of the rib."""
    e = pc.esquisse("Fixations", plan_xy(P.floor_t))
    for sx in (-1, 1):
        for sy in (-1, 1): e.cercle(e.uv((sx*P.socle_vis[0], P.bc + sy*P.socle_vis[1], P.floor_t)), P.socle_vis_d/2)
    pc.percage(e.finir(), P.socle_vis_d, traversant=True, fraisage=(P.socle_vis_tete, 90), nom="Fixations")
    e = pc.esquisse("M5", plan_xy(0))
    for y in P.fix_holes: e.cercle((0, y), P.m5_clear/2)
    pc.cavite(e.finir(), P.cell_z0 + 1, inverse=True, nom="M5")
    e = pc.esquisse("Lamages_M5", plan_xy(0))
    for y in P.fix_holes: e.cercle((0, y), P.m5_head_d/2)
    pc.cavite(e.finir(), P.m5_seat, inverse=True, nom="Lamages_M5")
    e = pc.esquisse("Passage_cable", plan_xy(P.floor_t))
    rect_xy(e, -P.rib_w/2 - 1, P.rib_notch_y - P.rib_notch[0]/2, P.rib_w/2 + 1, P.rib_notch_y + P.rib_notch[0]/2)
    pc.cavite(e.finir(), P.rib_notch[1], inverse=True, nom="Passage_cable")

# ---------- tray and spacer (identical on both scales), at their mounting position ----------
def plateau(P, couleur="#9FB86A"):
    pc = Piece("plateau", "Plateau", couleur)
    z0 = P.plate_z0
    e = pc.esquisse("Plaque", plan_xy(z0)); rrect(e, (0, 0), P.tray_x, P.tray_y, 6)
    pc.protrusion(e.finir(), P.plate_t, nom="Plaque")
    # rim: four bars, corners notched by rim_notch (the inner rounding falls into the notch)
    hx, hy, w, n = P.tray_x/2, P.tray_y/2, P.rim_w, P.rim_notch
    e = pc.esquisse("Rebord", plan_xy(z0 + P.plate_t))
    for s in (-1, 1):
        rect_xy(e, -(hx - n), s*(hy - w), hx - n, s*hy)
        rect_xy(e, s*(hx - w), -(hy - n), s*hx, hy - n)
    pc.protrusion(e.finir(), P.rim_h, nom="Rebord")
    # groove on the underside (2 mm ring): cut, then the center added back, before the holes
    e = pc.esquisse("Rainure", plan_xy(z0)); rrect(e, (0, 0), P.tray_x - 10, P.tray_y - 10, 4)
    pc.cavite(e.finir(), 2, inverse=True, nom="Rainure")
    e = pc.esquisse("Centre", plan_xy(z0)); rrect(e, (0, 0), P.tray_x - 14, P.tray_y - 14, 2)
    pc.protrusion(e.finir(), 2, nom="Centre")
    e = pc.esquisse("Trous_M4", plan_xy(z0 + P.plate_t))
    for y in P.load_holes: e.cercle((0, y), P.m4_head_d/2)
    pc.percage(e.finir(), P.m4_clear, traversant=True, lamage=(P.m4_head_d, P.m4_cbore), nom="Trous_M4")
    return pc

def cale(P, couleur="#E0833A"):
    pc = Piece("cale", "Cale", couleur)
    e = pc.esquisse("Cale", plan_xy(P.cell_z1)); rrect(e, (0, P.cell_l/2 - P.pad_len/2 + 1), 14, P.pad_len + 2, 2)
    pc.protrusion(e.finir(), P.spacer_t, nom="Cale")
    e = pc.esquisse("Trous_M4", plan_xy(P.cell_z1 + P.spacer_t))
    for y in P.load_holes: e.cercle((0, y), P.m4_clear/2)
    pc.percage(e.finir(), P.m4_clear, traversant=True, nom="Trous_M4")
    return pc

# ---------- purchased parts of the view, in place (simplified models from the .scad files: tal220, screw, nau_pcb, xiao_pcb) ----------
def cellule(P, couleur="#D8D8D8"):
    """TAL220: drilled bar (M5 on the fixed side, M4 on the load side), oblong slot across, potting of the gauges underneath."""
    pc = Piece("cellule", "Cellule", couleur, qualite="standard")
    s, z0 = P.cell_s, P.cell_z0
    e = pc.esquisse("Barreau", plan_xy(z0)); rect_xy(e, -s/2, -P.cell_l/2, s/2, P.cell_l/2)
    pc.protrusion(e.finir(), s, nom="Barreau")
    e = pc.esquisse("Trous", plan_xy(z0 + s))
    for y in P.fix_holes: e.cercle((0, y), P.fix_d/2)
    for y in P.load_holes: e.cercle((0, y), P.load_d/2)
    pc.cavite(e.finir(), s + 1, nom="Trous")
    e = pc.esquisse("Lumiere", plan_yz(-s/2 - 1)); e.oblong((-6, z0 + s/2), (6, z0 + s/2), 4)      # (u, v) = (Y, Z)
    pc.cavite(e.finir(), s + 2, inverse=True, nom="Lumiere")
    y0 = -P.cell_l/2
    e = pc.esquisse("Enrobage", plan_xy(z0)); rect_xy(e, -s/2 + 1, y0 + P.pot_zone[0], s/2 - 1, y0 + P.pot_zone[1])
    pc.protrusion(e.finir(), P.pot_h, inverse=True, nom="Enrobage")
    return pc

def vis(P, couleur="#3A3A3A"):
    """M5 from below (head under the base counterbore) and M4 from above (head in the tray counterbore): one body per screw."""
    pc = Piece("vis", "Vis_1", couleur, qualite="standard")
    l = [(y, P.m5_seat, 5, P.m5_len, 8.5, -5) for y in P.fix_holes]                 # (y, z, d, l, head, h): shank toward +z
    l += [(y, P.plate_z1 - P.m4_cbore - P.m4_len, 4, P.m4_len, 7, 4) for y in P.load_holes]   # head above the shank
    for k, (y, z, d, L, dt, ht) in enumerate(l):
        n = "Vis_%d" % (k + 1)
        e = pc.esquisse(n, plan_xy(z)); e.cercle((0, y), d/2)
        if k == 0: pc.protrusion(e.finir(), L, nom=n)
        else: pc.a_part(e.finir(), L, n)
        pc.cible = n
        zt = z if ht < 0 else z + L
        e = pc.esquisse("Tete_%d" % (k + 1), plan_xy(zt)); e.cercle((0, y), dt/2)
        pc.protrusion(e.finir(), abs(ht), inverse=ht < 0, nom="Tete_%d" % (k + 1))
    pc.cible = None
    return pc

def nau(P, couleur="#1B1B1B"):
    """NAU7802: drilled PCB, 4-way terminal block (3.81 pitch, measured), two STEMMA QT connectors."""
    pc = Piece("nau", "NAU7802", couleur, qualite="standard")
    cx, cy = P.nau_c; z = P.pcb_bot; zc = z + P.nau_t; bx, by = P.nau_b
    e = pc.esquisse("Circuit", plan_xy(z)); rect_xy(e, cx - bx/2, cy - by/2, cx + bx/2, cy + by/2)
    for x, y in P.nau_holes: e.cercle((cx + x, cy + y), P.nau_hole/2)
    pc.protrusion(e.finir(), P.nau_t, nom="Circuit")
    e = pc.esquisse("Bornier", plan_xy(zc)); rect_xy(e, cx - bx/2 - 0.2, cy - 8.25, cx - bx/2 + 7.6, cy + 8.25)
    pc.protrusion(e.finir(), P.nau_comp, nom="Bornier")
    e = pc.esquisse("Qwiic", plan_xy(zc))
    for s in (-1, 1):
        y0 = cy + by/2 - 4.3 if s > 0 else cy - by/2
        rect_xy(e, cx - 3, y0, cx + 3, y0 + 4.3)
    pc.protrusion(e.finir(), 2.9, nom="Qwiic")
    return pc

def xiao(P, couleur="#1B1B1B"):
    """XIAO ESP32-C6: PCB, shield can, USB-C connector (overhang usb_over), in the scale frame."""
    pc = Piece("xiao", "XIAO", couleur, qualite="standard")
    cx, cy = P.xiao_c; z = P.xiao_bed; zc = z + P.xiao_t; xb, yb = P.xiao_b
    e = pc.esquisse("Circuit", plan_xy(z)); rect_xy(e, cx - xb/2, cy - yb/2, cx + xb/2, cy + yb/2)
    pc.protrusion(e.finir(), P.xiao_t, nom="Circuit")
    e = pc.esquisse("Blindage", plan_xy(zc)); rect_xy(e, cx - 5.5, cy - 6.5, cx + 7.5, cy + 6.5)
    pc.protrusion(e.finir(), P.xiao_can_h, nom="Blindage")
    e = pc.esquisse("Prise", plan_xy(zc)); rect_xy(e, cx - xb/2 - P.usb_over, cy - P.usb_r[0]/2, cx - xb/2 - P.usb_over + 7.5, cy + P.usb_r[0]/2)
    pc.protrusion(e.finir(), P.usb_r[1], nom="Prise")
    return pc
