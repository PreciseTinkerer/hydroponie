# Shapes shared by the body and the lid: cavity (OpenSCAD cav2d) and rounded outer outline (plan_ext), on
# a horizontal plane plan_xy(z) of the box frame ((u, v) = (X, Y), normal +Z, toward the lid).
from sc import *
import param as P

def cav2d(e, d=0):
    """Cavity offset by d (OpenSCAD cav2d(d)): rectangle cav with corners R r_in, offset by d (radius r_in + d)."""
    x0, y0, x1, y1 = P.cav
    e.arrondi([(x0 - d, y0 - d), (x1 + d, y0 - d), (x1 + d, y1 + d), (x0 - d, y1 + d)], P.r_in + d)

def plan_ext(e, d=0):
    """Outer outline offset by d (OpenSCAD plan_ext(d)): the cavity offset by t_par + d."""
    cav2d(e, P.t_par + d)
