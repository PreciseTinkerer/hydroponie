# Gridfinity bin from GRIDFINITY-REBUILT 2.0.0 (kennetek, MIT; src/core, read on
# 19/11/2026): infill, scoop hollow, wall, stacking lip, bridge and feet, at the library dimensions
# (standard.scad: same names in comments). bin_render frame: bin centered in X and Y, underside at z = 0, -Y = front
# (scoop side). No magnets or screws under the feet (default bundle_hole_options()), a single compartment.
# bin_render order, to keep: infill, minus the hollow and what the part engraves into it; then wall, lip, bridge and feet,
# added afterwards: the lip support fills the top of the hollow along the wall, as in the library.
# Only intended deviation: the lip fillet is an exact arc, where radius_line_edge() places points at $fa / $fs
# (its apex moves with the resolution, by 0.0005 at $fa 1 / $fs 0.05).
#   d = dims(nx, ny, u); remplissage(pc, d); o = creux(pc, d); (part cuts into tool o, cible = o);
#   retirer(pc, o); (engravings); paroi(pc, d); levre(pc, d); base(pc, d, nx, ny)
import math
from sc import *

GRID = 42                   # GRID_DIMENSIONS_MM
BASE_GAP = 0.5              # BASE_GAP_MM
TOL = 0.02                  # TOLLERANCE
D_WALL = 0.95               # d_wall
R_F2 = 2.8                  # r_f2: hollow radius
D_DIV = 1.2                 # d_div
R_HAUT = 7.5 / 2            # BASE_TOP_RADIUS
H_BASE = 7                  # BASE_HEIGHT
PROFIL_BASE = [(0, 0), (0.8, 0.8), (0.8, 0.8 + 1.8), (0.8 + 2.15, 0.8 + 1.8 + 2.15)]   # BASE_PROFILE
H_PROFIL = PROFIL_BASE[3][1]                # BASE_PROFILE_HEIGHT, 4.75
H_SUPPORT = 1.2             # STACKING_LIP_SUPPORT_HEIGHT
LEVRE = [(0, 0), (0.7, 0.7), (0.7, 0.7 + 1.8), (0.7 + 1.9, 0.7 + 1.8 + 1.9),          # STACKING_LIP
         (0.7 + 1.9 - TOL, -(H_SUPPORT + 0.7 + 1.9)), (0, -H_SUPPORT)]
R_LEVRE = 0.6               # STACKING_LIP_FILLET_RADIUS, at corner 3 of the lip

def conge_levre():
    """Tangent points (45 deg side, outer side) and center of the lip fillet, radius_line_edge(STACKING_LIP, 3)."""
    a, p, b = LEVRE[2], LEVRE[3], LEVRE[4]
    u1, u2 = unit(sub(a, p)), unit(sub(b, p))
    th = math.acos(dot(u1, u2))
    return add(p, mul(u1, R_LEVRE / math.tan(th / 2))), add(p, mul(u2, R_LEVRE / math.tan(th / 2))), \
        add(p, mul(unit(add(u1, u2)), R_LEVRE / math.sin(th / 2)))

def h_levre():
    """stacking_lip_height(): lip height above 7 x u (3.5474)."""
    return conge_levre()[2][1] + R_LEVRE

def dims(nx, ny, u):
    """Dimensions of a bin of nx x ny cells and u units of 7 mm (height(u, 0, false)): g outside (42 n - 0.5), hm height
    without the lip, s hollow (cgs()), z_haut top of the infill, z_creux top of the hollow tool (bin_render)."""
    g = (GRID * nx - BASE_GAP, GRID * ny - BASE_GAP); hm = max(7 * u, H_BASE)
    remp = hm - H_BASE - H_SUPPORT
    return dict(g=g, hm=hm, s=(g[0] - 2 * D_WALL - D_DIV / 2, g[1] - 2 * D_WALL - D_DIV / 2, remp),
                z_haut=H_BASE + remp, z_creux=H_BASE + remp + TOL, cases=[(GRID * (i - (nx - 1) / 2), GRID * (j - (ny - 1) / 2))
                                                                     for i in range(nx) for j in range(ny)])

def rect_arrondi(e, l, h, r, c=(0, 0)):
    """rounded_square(size, r, center=true): offset(r) of a square of size - 2 r."""
    x, y = l / 2, h / 2
    e.arrondi([(c[0] - x, c[1] - y), (c[0] + x, c[1] - y), (c[0] + x, c[1] + y), (c[0] - x, c[1] + y)], r)

def remplissage(pc, d):
    """bin_render_infill: rounded_square(g - 0.02, 3.75) from z 7 to the top of the infill. First feature of the part."""
    e = pc.esquisse("Remplissage", plan_xy(H_BASE))
    rect_arrondi(e, d["g"][0] - TOL, d["g"][1] - TOL, R_HAUT)
    pc.protrusion(e.finir(), d["z_haut"] - H_BASE, nom="Remplissage")

def creux(pc, d, nom="Creux"):
    """Hollow tool, compartment_cutter(cgs(), 1, 0): lower half of a rounded_cube of radius 2.8 (vertical
    and bottom edges rounded, spherical corners), top at z_creux, minus the front scoop (_compartment_scoop on s + 0.02:
    lower front corner minus a circle of radius (s.z + 0.02) / 2). Returns the name of the tool body and leaves it as target: the part
    removes from it what it wants to keep, then retirer(pc, nom)."""
    sx, sy, sz = d["s"]; zc = d["z_creux"]; z0 = zc - sz
    e = pc.esquisse(nom, plan_xy(zc)); e.rect(-sx / 2, -sy / 2, sx / 2, sy / 2)
    pc.outil(e.finir(), sz, nom, inverse=True)
    pc.cible = nom
    pc.conge([(i * sx / 2, j * sy / 2, zc - sz / 2) for i in (-1, 1) for j in (-1, 1)]
             + [(0, -sy / 2, z0), (sx / 2, 0, z0), (0, sy / 2, z0), (-sx / 2, 0, z0)], R_F2, nom=nom + "_conges")
    k = (sz + TOL) / 2; yl = -(sy + TOL) / 2; zb = zc - (sz + TOL)          # radius, front and underside of the scoop
    e = pc.esquisse(nom + "_cuillere", plan_yz(0))                          # (u, v) = (y, z); extended outside the hollow
    e.seg((yl - 1, zb - 1), (yl + k, zb - 1)); e.seg((yl + k, zb - 1), (yl + k, zb))
    e.arc_par((yl + k, zb), (yl, zb + k), (yl + k, zb + k), (yl, zb))
    e.seg((yl, zb + k), (yl - 1, zb + k)); e.seg((yl - 1, zb + k), (yl - 1, zb - 1))
    pc.cavite(e.finir(), sx + 2, sym=True, nom=nom + "_cuillere")
    return nom

def retirer(pc, nom="Creux"):
    """Removes the hollow tool from the infill."""
    pc.cible = None
    pc.combiner([nom], "cut", nom=nom + "_retire")

def paroi(pc, d):
    """render_wall, straight part: rounded_square(g, 3.75) minus rounded_square(g - 1.9, 3.75), from z 7 to hm."""
    gx, gy = d["g"]
    e = pc.esquisse("Paroi", plan_xy(H_BASE))
    rect_arrondi(e, gx, gy, R_HAUT); rect_arrondi(e, gx - 2 * D_WALL, gy - 2 * D_WALL, R_HAUT)
    pc.protrusion(e.finir(), d["hm"] - H_BASE, nom="Paroi")

def levre(pc, d):
    """render_wall, lip: _profile_wall (STACKING_LIP filleted, x + 3.75 - 2.6 from the corner centers, y + hm) as
    sweep_rounded does: extruded along the four sides, from one corner center to the next, and revolved 90 deg around
    each corner. Exact surfaces: a sweep along the perimeter deviated 0.04 from the fillet on a 1 x 2."""
    gx, gy = d["g"]; hm = d["hm"]
    a, b = gx / 2 - R_HAUT, gy / 2 - R_HAUT; r = R_HAUT - LEVRE[3][0]       # corner centers; 1.15
    t1, t2, c = conge_levre()
    def profil(e, u0, s):                                                   # corner center at u = u0, outside toward s
        X = lambda p: (u0 + s * (r + p[0]), hm + p[1])
        e.polyligne([X(p) for p in (LEVRE[0], LEVRE[1], LEVRE[2], t1)])
        e.arc_par(X(t1), X(t2), X(c), X(LEVRE[3]))
        e.polyligne([X(t2), X(LEVRE[4]), X(LEVRE[5]), X(LEVRE[0])])
    e = pc.esquisse("Levre_x", plan_xz(0)); profil(e, a, 1); profil(e, -a, -1)       # (u, v) = (x, z)
    pc.protrusion(e.finir(), 2 * b, sym=True, nom="Levre_x")
    e = pc.esquisse("Levre_y", plan_yz(0)); profil(e, b, 1); profil(e, -b, -1)       # (u, v) = (y, z)
    pc.protrusion(e.finir(), 2 * a, sym=True, nom="Levre_y")
    for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1)):                       # diagonal plane of the corner, axis = its y axis
        nom = "Levre_coin_%s%s" % ("+-"[i < 0], "+-"[j < 0])
        e = pc.esquisse(nom, plc((i * a, j * b, 0), (i, j, 0), (0, 0, 1))); profil(e, 0, 1)
        pc.revolution(e.finir(), "y", angle=90, sym=True, nom=nom)

def base(pc, d, nx, ny):
    """gridfinityBase: bridge rounded_square(g, 3.75) from z 4.75 to 7, then one foot per cell (base_solid: 41.5 r 3.75 at
    the top, 45 deg over 2.15, straight over 1.8, 45 deg over 0.8 down to 35.6 r 0.8), extruded from the bridge downward."""
    gx, gy = d["g"]
    e = pc.esquisse("Pont", plan_xy(H_PROFIL)); rect_arrondi(e, gx, gy, R_HAUT)
    pc.protrusion(e.finir(), H_BASE - H_PROFIL, nom="Pont")
    l = GRID - BASE_GAP; (x1, z1), (x2, z2), (x3, z3) = PROFIL_BASE[1:]
    # slice: height of its top, inset of its top from the top of the foot (41.5), thickness, draft
    for nom, z, k, h, dep in (("Pieds_haut", z3, 0, z3 - z2, -45), ("Pieds_milieu", z2, x3 - x2, z2 - z1, None),
                              ("Pieds_bas", z1, x3 - x1, z1, -45)):
        e = pc.esquisse(nom, plan_xy(z))
        for c in d["cases"]: rect_arrondi(e, l - 2 * k, l - 2 * k, R_HAUT - k, c)
        pc.protrusion(e.finir(), h, inverse=True, depouille=dep, nom=nom)
