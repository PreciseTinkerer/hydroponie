# Common tools for the round parts of the tower: revolve profiles (r, y) around Y, sectors, bayonets
# (ergot_f, baionnette_f, baionnette_m of tour.scad). Frames: those of tour.scad, Y up.
# Angles "a" counted as atan2(z, x) around Y, as in tour.scad. A sector from a0 to a1 is the revolve
# of a sketch placed in the radial plane at angle a0 (u = radius, v = y): SolidCraft then turns towards the normal of
# the sketch, (-sin a0, 0, cos a0), hence towards increasing angles (checked on 18/11/2026).
import math
from sc import *
import param as P
from param import sin, cos, tan

AXE_Y = {"origin": [0, 0, 0], "dir": [0, 1, 0]}

def radial(a): return [cos(a), 0, sin(a)]
def plan_a(a, o=(0, 0, 0)): return plc(o, radial(a), (0, 1, 0))      # normal towards increasing angles

def fonction(pc, commande, op, nom, corps=None, nouveau=None, **p):
    """SolidCraft feature with operation op (new, join, cut, intersect) on the body "corps" (the part's body by
    default), or creating the body "nouveau" (op new)."""
    p.update(operation=op, name=pc._nom(nom))
    if op == "new":
        p["body_name"] = nouveau or pc.titre
        if p["body_name"] == pc.titre: pc.premiere = False
    else:
        p["targets"] = [corps or pc.titre]
    pc.cmd(commande, _controle="fonction", **p)
    return nom

def op_auto(pc):
    """new for the first feature of the part, join afterwards."""
    return "new" if pc.premiere else "join"

def revolution_y(pc, nom, pts, op=None, corps=None, nouveau=None):
    """Closed (r, y) profile, revolved 360 deg around Y."""
    e = pc.esquisse(nom, plan_xy()); e.polygone(pts)
    return fonction(pc, "solid.revolve", op or op_auto(pc), nom, corps, nouveau, sketch=e.finir(), axis="y", angle="360 deg")

def secteur(pc, nom, pts, a0, a1, op=None, corps=None, nouveau=None):
    """Closed (r, y) profile, revolved around Y from angle a0 to angle a1 (secteur_y of tour.scad)."""
    e = pc.esquisse(nom, plan_a(a0)); e.polygone(pts)
    return fonction(pc, "solid.revolve", op or op_auto(pc), nom, corps, nouveau, sketch=e.finir(), axis="y",
                    angle="%s deg" % num(a1 - a0))

def joindre(pc, outils, nom):
    pc.cmd("solid.combine", _controle="fonction", target=pc.titre, tools=list(outils), operation="join", name=pc._nom(nom))

def repeter_corps(pc, corps, n, nom):
    """n copies of a body around Y (the first included), all joined to the part's body."""
    pc.cmd("solid.pattern.circular", _controle="fonction", bodies=[corps], axis="Y", count=n, name=pc._nom(nom))
    joindre(pc, [corps] + ["%s (%d)" % (corps, i) for i in range(2, n + 1)], nom + "_joint")

# ---------------------------------------------------------------------------------------------------------------------
# Male bayonet: 6 lugs every 60 deg on a barrel of radius rs, out to rl; 30 deg chamfer below, conical top
# 45 deg that matches the female lug, solid stop up to the shoulder ys between a0 and a1, straight end at a2.
# g = [rs, rl, y0, y_chanfrein, y_cone, ys, a0, a1, a2]; "bas": inner outline of the lug, from top to bottom.
# Lug and stop: two sectors touching at a1 (tour.scad makes them overlap by 0.01 deg, useless in B-rep).
def baionnette_m(pc, nom, g, bas=None):
    rs, rl, y0, yc, yo, ys = g[:6]
    b = [tuple(p) for p in bas] if bas else [(rs - 0.5, y0)]; ri = b[0][0]
    pied = [(rl - (yc - y0) * tan(30), y0), (rl, yc)]
    f1 = secteur(pc, nom + "_ergot", pied + [(rl, yo), (rs, yo + rl - rs), (ri, yo + rl - rs)] + b, g[7], g[8])
    f2 = secteur(pc, nom + "_butee", pied + [(rl, ys + 0.5), (ri, ys + 0.5)] + b, g[6], g[7])
    return pc.polaire([f1, f2], 6, axe=AXE_Y, nom=nom)

# Female bayonet: 6 lugs every 60 deg, from r = ri to the ring rb, conical 45 deg underside (y = yc at rb), top
# at yh. Straight end at angle ar; ramped entry between "as" (start, on rb) and "ae" (end): the end profile
# is translated (not rotated) along a helix of radius rb that rises by "rampe": loft of 13 sections, where
# tour.scad makes the hull of each pair of neighbouring sections.
# g = [ri, rb, yc, yh, ae, as, ar, rampe]. A lug is a separate body (intersection), repeated then joined.
def ergot_f(pc, nom, g):
    ri, rb, yc, yh, ae, as_, ar, rampe = g
    k = yc + rb                                       # cone: y = k - r
    E = nom + "_ergot"
    # solid cone from ae to ar, cut off of what lies short of the plane parallel to the radial plane ae passing through the start of
    # the ramp on the ring (point ps, at angle as)
    secteur(pc, nom + "_cone", [(ri, k - ri), (rb + 0.5, k - rb - 0.5), (rb + 0.5, yh), (ri, yh)], ae, ar, op="new", nouveau=E)
    ps = mul(radial(as_), rb)
    e = pc.esquisse(nom + "_coupe", plan_a(ae, ps)); u0 = dot(ps, radial(ae))
    e.rect(ri - 5 - u0, yc - 5, rb + 5 - u0, yh + 5)
    fonction(pc, "solid.extrude", "cut", nom + "_coupe", E, sketch=e.finir(), distance=20, direction="negative")
    # ramp
    n = 12; secs = []
    for i in range(n + 1):
        a = ae + (as_ - ae) * i / n
        t = [rb * (cos(a) - cos(ae)), -rampe * i / n, rb * (sin(a) - sin(ae))]
        e = pc.esquisse("%s_rampe_%02d" % (nom, i), plan_a(ae, t))
        e.polygone([(ri - 1, k + rampe - ri + 1), (rb + 0.5, k + rampe - rb - 0.5), (rb + 0.5, yh + 1 + rampe), (ri - 1, yh + 1 + rampe)])
        secs.append(e.finir())
    fonction(pc, "solid.loft", "join", nom + "_rampe", E, sections=[{"sketch": s} for s in secs])
    # limits: r from ri to rb + 0.5, y from yc - 1 to yh, angle from ae to ar
    secteur(pc, nom + "_limites", [(ri, yc - 1), (rb + 0.5, yc - 1), (rb + 0.5, yh), (ri, yh)], ae, ar, op="intersect", corps=E)
    repeter_corps(pc, E, 6, nom)
