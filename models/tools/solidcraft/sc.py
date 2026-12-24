# Shared tools of the SolidCraft reworks (SolidCraft 0.44): each part is written as a sequence of SolidCraft
# commands (the `solidcraft-cli run` format), then built from the command line by construire.py (same folder).
# Taken from the Trommel rework (which also uses it since 19/11/2026), plus the draft
# of extrusions (depouille, coins) and the countersink of holes.
#
# Sketch: the geometry is given at its exact dimensions (segments, arcs, circles); at the end, sketch.auto_constrain adds
# the constraints (coincidences, horizontals and verticals, tangencies) then dimensions what is still free from the sketch
# origin, at the drawn values. Tight tolerances (1e-4 mm, 1e-5 deg): a nearly horizontal line is not
# straightened, two close points are not merged. Each sketch must end at 0 degrees of freedom: construire.py
# checks it on the reply of each auto_constrain and stops everything otherwise.
#
# Features: same names and same directions as commun.py of the FreeCAD Trommel rework (removed on 20/11/2026). Warning, a CAVITE (pocket) goes against the normal
# of the sketch (like the FreeCAD Pocket) whereas the SolidCraft extrude cut goes, by default, along
# the normal: cavite() therefore passes direction "negative".
import math

def add(a, b): return [a[i] + b[i] for i in range(len(a))]
def sub(a, b): return [a[i] - b[i] for i in range(len(a))]
def mul(a, k): return [x * k for x in a]
def dot(a, b): return sum(a[i] * b[i] for i in range(len(a)))
def norm(a): return math.sqrt(dot(a, a))
def unit(a): n = norm(a); return [x / n for x in a]
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]

def num(x):
    """Clean number for JSON (no -0.0, no 1e-17 for 0)."""
    x = float(x)
    return 0.0 if abs(x) < 1e-12 else round(x, 10)

def pt(p): return [num(v) for v in p]

# usual sketch planes: (origin, x axis, y axis) in part coordinates, like plc() of commun.py
def plc(o=(0, 0, 0), u=(1, 0, 0), v=(0, 1, 0)): return (list(o), unit(list(u)), unit(list(v)))
def plan_xy(z=0): return plc((0, 0, z), (1, 0, 0), (0, 1, 0))            # normal +Z
def plan_yz(x=0): return plc((x, 0, 0), (0, 1, 0), (0, 0, 1))            # normal +X
def plan_xz(y=0): return plc((0, y, 0), (1, 0, 0), (0, 0, 1))            # normal -Y
def plan_zy(x=0): return plc((x, 0, 0), (0, 0, 1), (0, 1, 0))            # normal -X: (u, v) = (z, y)
def normale(plan): return cross(plan[1], plan[2])


class Repere:
    """Local frame of a module (XIAO, board, cradle...) in the part, like the multmatrix of an OpenSCAD *_frame():
    origin o and images ex, ey, ez of the local axes (orthonormal, right-handed: a mirror is done inside the module).
    The sketches of a module sit on its local planes and are drawn in local coordinates."""
    def __init__(self, o, ex, ey, ez):
        self.o, self.ax = list(o), [list(ex), list(ey), list(ez)]
        if abs(dot(cross(ex, ey), ez) - 1) > 1e-9 or abs(dot(ex, ey)) + abs(dot(ey, ez)) + abs(dot(ez, ex)) > 1e-9:
            raise ValueError("repere non orthonorme direct : %s" % self.ax)

    def p(self, x, y, z):
        """Local point -> part."""
        return [self.o[i] + x * self.ax[0][i] + y * self.ax[1][i] + z * self.ax[2][i] for i in range(3)]

    def d(self, v):
        """Local direction -> part."""
        return [v[0] * self.ax[0][i] + v[1] * self.ax[1][i] + v[2] * self.ax[2][i] for i in range(3)]

    def plan(self, o=(0, 0, 0), u=(1, 0, 0), v=(0, 1, 0)):
        """Sketch plane through the local point o, with local axes u and v (normal u x v)."""
        return plc(self.p(*o), self.d(u), self.d(v))

    def matrice(self):
        """3MF transform (<item transform>, row vector): images of ex, ey, ez, then the origin."""
        return [self.ax[0][0], self.ax[0][1], self.ax[0][2], self.ax[1][0], self.ax[1][1], self.ax[1][2],
                self.ax[2][0], self.ax[2][1], self.ax[2][2], self.o[0], self.o[1], self.o[2]]


class Esquisse:
    def __init__(self, piece, nom, plan):
        self.piece, self.nom, self.plan = piece, "Esq_" + nom, plan
        self.n = {"l": 0, "a": 0, "c": 0}; self.lignes = []   # id counters; drawn lines (id, p, q)
        self.pts = [(0.0, 0.0)]; self.rayons = {}; self.texte_ = False   # exact geometry: points, radii by id
        o, u, v = plan
        piece.cmd("sketch.create", plane={"origin": pt(o), "x_dir": pt(u), "y_dir": pt(v)}, name=self.nom)

    def uv(self, p):
        """Part point (x, y, z) -> sketch coordinates (u, v)."""
        o, u, v = self.plan; d = sub(p, o)
        if abs(dot(d, cross(u, v))) > 1e-6: raise ValueError("%s : point %s hors du plan" % (self.nom, p))
        return (dot(d, u), dot(d, v))

    def _id(self, k):
        self.n[k] += 1; return "%s%d" % (k, self.n[k])

    def seg(self, p, q):
        self.piece.cmd("sketch.line", points=[pt(p), pt(q)])
        i = self._id("l"); self.lignes.append((i, p, q)); self.pts += [p, q]; return i

    def polyligne(self, pts, fermee=False):
        self.piece.cmd("sketch.line", points=[pt(p) for p in pts], closed=fermee)
        ids = []
        for k in range(len(pts) - (0 if fermee else 1)):
            i = self._id("l"); self.lignes.append((i, pts[k], pts[(k + 1) % len(pts)])); ids.append(i)
        self.pts += list(pts)
        return ids

    def polygone(self, pts):
        self.polyligne(pts, True)

    def rect(self, x0, y0, x1, y1):
        self.polygone([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

    def arc_par(self, p, q, c, m):
        """Arc from p to q around c, the one of the two that passes through the direction of point m (exact ends p and q)."""
        ang = lambda t: math.atan2(t[1] - c[1], t[0] - c[0])
        ap, aq, am = ang(p), ang(q), ang(m)
        tour = 2 * math.pi
        dans = (am - ap) % tour <= (aq - ap) % tour
        a0, a1 = (ap, aq) if dans else (aq, ap)       # counterclockwise from a0 to a1
        mil = a0 + ((a1 - a0) % tour) / 2
        r = math.hypot(p[0] - c[0], p[1] - c[1])
        self.piece.cmd("sketch.arc.three_point", start=pt(p), end=pt(q), through=pt((c[0] + r * math.cos(mil), c[1] + r * math.sin(mil))))
        i = self._id("a"); self.pts += [p, q, c]; self.rayons[i] = r; return i

    def arc(self, c, r, a0, a1):
        """Arc with center c, radius r, from a0 to a1 (degrees, counterclockwise)."""
        while a1 <= a0: a1 += 360
        p = (c[0] + r * math.cos(math.radians(a0)), c[1] + r * math.sin(math.radians(a0)))
        q = (c[0] + r * math.cos(math.radians(a1)), c[1] + r * math.sin(math.radians(a1)))
        am = math.radians((a0 + a1) / 2)
        self.piece.cmd("sketch.arc.three_point", start=pt(p), end=pt(q), through=pt((c[0] + r * math.cos(am), c[1] + r * math.sin(am))))
        i = self._id("a"); self.pts += [p, q, c]; self.rayons[i] = r; return i

    def cercle(self, c, r):
        self.piece.cmd("sketch.circle.center", center=pt(c), radius=num(r))
        i = self._id("c"); self.pts.append(c); self.rayons[i] = r; return i

    def arrondi(self, pts, r):
        """Convex polygon pts with corners rounded to radius r: segments and tangent arcs."""
        n = len(pts); coins = []
        for i in range(n):
            a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
            d1, d2 = unit(sub(a, b)), unit(sub(c, b))
            th = math.acos(max(-1, min(1, dot(d1, d2))))
            t = r / math.tan(th / 2); h = r / math.sin(th / 2)
            bis = unit(add(d1, d2))
            coins.append((add(b, mul(d1, t)), add(b, mul(d2, t)), add(b, mul(bis, h)), b))
        for i in range(n):
            p1, p2, cc, b = coins[i]
            self.arc_par(p1, p2, cc, b)
            self.seg(p2, coins[(i + 1) % n][0])

    def oblong(self, c1, c2, r):
        """Oblong: two half circles of radius r around c1 and c2, joined by two tangent lines."""
        dx, dy = c2[0] - c1[0], c2[1] - c1[1]; L = math.hypot(dx, dy)
        if L < 1e-9: return self.cercle(c1, r)
        nx, ny = -dy / L * r, dx / L * r
        a1, b1 = (c1[0] + nx, c1[1] + ny), (c1[0] - nx, c1[1] - ny)
        a2, b2 = (c2[0] + nx, c2[1] + ny), (c2[0] - nx, c2[1] - ny)
        self.arc_par(a1, b1, c1, (c1[0] - dx, c1[1] - dy)); self.seg(b1, b2)
        self.arc_par(b2, a2, c2, (c2[0] + dx, c2[1] + dy)); self.seg(a2, a1)

    def texte(self, texte, at, hauteur, police=None, **opt):
        p = dict(text=texte, at=pt(at), height=num(hauteur), **opt)
        if police: p["font"] = police
        self.piece.cmd("sketch.text", **p)
        self.n = None; self.texte_ = True             # text creates an unknown number of curves: no more ids

    def finir(self, profils=True, figer=False):
        """Automatic constraints, degrees of freedom check (construire.py), end of sketch.
        figer: all curves fixed as drawn (sketch.constraint.fix), without auto_constrain or dimensions:
        for a measured section (hundreds of points), where each dimension cost a solve of the whole sketch.
        Dimensions, for their part, are set at their exact value by construire.py (two passes, see cotes_exactes()).
        auto_constrain rounds its dimensions to 6 decimals (2.828427 for 2 sqrt 2): the points end up ~1e-7 off their
        place. A segment lying on a sketch axis (revolution profile) is therefore first tied to it by an
        exact collinear constraint, otherwise it may cross to the other side of the axis ("the profile crosses the revolve axis")."""
        if figer:
            ids = ["%s%d" % (k, i) for k in ("l", "a", "c") for i in range(1, self.n[k] + 1)]
            self.piece.cmd("sketch.constraint.fix", entities=ids)
            self.piece.cmd("sketch.solve", _controle="esquisse" if profils else "chemin")
            self.piece.cmd("sketch.finish")
            return self.nom
        for i, p, q in self.lignes:
            for ax, k in (("x", 1), ("y", 0)):
                if abs(p[k]) < 1e-12 and abs(q[k]) < 1e-12:
                    self.piece.cmd("sketch.constraint.collinear", a=i, b=ax)
        self.piece.cmd("sketch.auto_constrain", tolerance=1e-4, angle_tolerance=1e-5, _controle=("auto", self))
        self.piece.cmd("sketch.solve", _controle="esquisse" if profils else "chemin")
        self.piece.cmd("sketch.finish")
        return self.nom


class Piece:
    """A SolidCraft part: one body, built by a sequence of commands."""
    def __init__(self, nom, titre=None, couleur=None, qualite="finest"):
        self.nom, self.titre, self.couleur, self.qualite = nom, titre or nom, couleur, qualite
        self.cmds = []; self.premiere = True; self.noms = set(); self.autres_corps = []
        self.cible = None                             # body targeted by the following features (None: the titre body)

    def cmd(self, commande, **p):
        self.cmds.append({"command": commande, "params": p})

    def esquisse(self, nom, plan):
        return Esquisse(self, nom, plan)

    def _nom(self, nom):
        if nom in self.noms: raise ValueError("%s : nom de fonction en double %s" % (self.nom, nom))
        self.noms.add(nom); return nom

    def _op(self, enleve):
        if enleve: return "cut"
        if self.premiere: self.premiere = False; return "new"
        return "join"

    def _f(self, commande, enleve, nom, **p):
        op = self._op(enleve)
        p.update(operation=op, name=self._nom(nom))
        if op == "new": p["body_name"] = self.titre
        if op != "new": p["targets"] = [self.cible or self.titre]
        self.cmd(commande, _controle="fonction", **p)
        return nom

    # --- features ---
    # depouille: flank angle in degrees (positive: the end is larger, negative: smaller); coins: how
    # the draft closes a sharp corner that it opens, "round" (arc around the corner, like OpenSCAD offset(r)) or
    # "preserve_curvature" (each flank continues as a plane or cone up to its neighbour: mitre)
    def _depouille(self, p, depouille, coins):
        if depouille: p["taper"] = "%s deg" % num(depouille)
        if coins: p["corner"] = coins

    def protrusion(self, sk, L, sym=False, inverse=False, L2=None, depouille=None, coins=None, nom="Protrusion"):
        p = dict(sketch=sk, distance=num(L))
        if sym: p["direction"] = "symmetric"
        elif inverse: p["direction"] = "negative"
        if L2 is not None: p["distance2"] = num(L2)
        self._depouille(p, depouille, coins)
        return self._f("solid.extrude", False, nom, **p)

    def a_part(self, sk, L, nom, inverse=False):
        """One more body in the same part, named nom (separate, or touching along an edge: no join)."""
        p = dict(sketch=sk, distance=num(L), operation="new", name=self._nom(nom), body_name=nom)
        if inverse: p["direction"] = "negative"
        self.cmd("solid.extrude", _controle="fonction", **p)
        self.autres_corps.append(nom)
        return nom

    def cavite(self, sk, L=None, sym=False, inverse=False, traversant=False, depouille=None, coins=None, nom="Cavite"):
        p = dict(sketch=sk)
        if traversant: p["through_all"] = True
        else: p["distance"] = num(L)
        if sym: p["direction"] = "symmetric"
        elif not inverse: p["direction"] = "negative"        # against the normal, like a Pocket
        self._depouille(p, depouille, coins)
        return self._f("solid.extrude", True, nom, **p)

    def revolution(self, sk, axe="x", angle=360, sym=False, enleve=False, nom=None):
        p = dict(sketch=sk, axis=axe, angle="%s deg" % num(angle))
        if sym: p["direction"] = "symmetric"
        return self._f("solid.revolve", enleve, nom or ("Gorge" if enleve else "Revolution"), **p)

    def lissage(self, sections, enleve=False, nom=None):
        return self._f("solid.loft", enleve, nom or "Lissage", sections=[{"sketch": s} for s in sections])

    def balayage(self, profil, chemin, courbes, enleve=False, nom=None, **opt):
        return self._f("solid.sweep", enleve, nom or "Balayage", sketch=profil, path_sketch=chemin, path=courbes, **opt)

    def percage(self, sk, d, prof=None, pointe=None, lamage=None, fraisage=None, traversant=False, nom="Percage"):
        """Holes normal to the sketch, into the material, at the centers of the circles of sk.
        lamage: (diameter, depth); fraisage: (diameter, angle in degrees)."""
        p = dict(sketch=sk, diameter=num(d), targets=[self.cible or self.titre])
        if not traversant: p["depth"] = num(prof)
        if lamage: p.update(type="counterbore", cb_diameter=num(lamage[0]), cb_depth=num(lamage[1]))
        elif fraisage: p.update(type="countersink", cs_diameter=num(fraisage[0]), cs_angle="%s deg" % num(fraisage[1]))
        elif pointe: p.update(type="drilled", tip_angle="%s deg" % num(pointe))
        else: p["type"] = "simple"
        self.cmd("solid.hole", _controle="fonction", name=self._nom(nom), **p)
        return nom

    def chanfrein(self, aretes, d, d2=None, nom="Chanfrein"):
        """Chamfer of distance d (d2: on the second face) of the edges picked by one point each; an edge
        takes its whole tangent chain (a rounded outline: a single point)."""
        p = dict(edges=[pt(a) for a in aretes], distance=num(d), body=self.cible or self.titre)
        if d2 is not None: p["distance2"] = num(d2)
        self.cmd("solid.chamfer", _controle="fonction", name=self._nom(nom), **p)
        return nom

    def conge(self, aretes, r, chaine=False, nom="Conge"):
        """Fillet of radius r on the edges picked by one point each (chaine: with their tangent chain). Where three
        rounded edges meet, the corner is a piece of the rolling ball sphere (OpenSCAD rounded_cube)."""
        self.cmd("solid.fillet", _controle="fonction", name=self._nom(nom), edges=[pt(a) for a in aretes], radius=num(r),
                 body=self.cible or self.titre, tangent_chain=chaine)
        return nom

    def polaire(self, originaux, n, angle=360, axe=None, nom="Repetition_polaire"):
        p = dict(features=list(originaux), count=n, angle="%s deg" % num(angle), axis=axe or {"origin": [0, 0, 0], "dir": [1, 0, 0]})
        self.cmd("solid.pattern.circular", _controle="fonction", name=self._nom(nom), **p)
        return nom

    def symetrie(self, originaux, plan, nom="Symetrie"):
        self.cmd("solid.mirror", _controle="fonction", features=list(originaux), plane=plan, name=self._nom(nom))
        return nom

    # --- tool bodies: built separately (outil, then features with cible = its name, garder), then combined ---
    def outil(self, sk, L, nom, sym=False, inverse=False, depouille=None, coins=None):
        """Tool body named nom (feature of the same name), to be consumed by combiner(): it is not a body of the part."""
        p = dict(sketch=sk, distance=num(L), operation="new", name=self._nom(nom), body_name=nom)
        if sym: p["direction"] = "symmetric"
        elif inverse: p["direction"] = "negative"
        self._depouille(p, depouille, coins)
        self.cmd("solid.extrude", _controle="fonction", **p)
        return nom

    def garder(self, sk, L, sym=False, inverse=False, nom="Intersection"):
        """Keeps only the part of the target inside the extrusion of sk (intersection, OpenSCAD intersection())."""
        p = dict(sketch=sk, distance=num(L), operation="intersect", name=self._nom(nom), targets=[self.cible or self.titre])
        if sym: p["direction"] = "symmetric"
        elif inverse: p["direction"] = "negative"
        self.cmd("solid.extrude", _controle="fonction", **p)
        return nom

    def combiner(self, outils, operation="join", nom="Combinaison"):
        """Joins (join), subtracts (cut) or intersects (intersect) the tool bodies with the target, which consumes them."""
        self.cmd("solid.combine", _controle="fonction", name=self._nom(nom), target=self.cible or self.titre,
                 tools=list(outils), operation=operation)
        return nom

    def filet(self, corps, point, designation, depuis, longueur=None, nom="Filet"):
        """Modelled thread (solid.thread) on the cylindrical face of the body through point, starting from its free
        end near depuis (a tapered thread has its standard diameter there: E0 at the end of a male NPT thread)."""
        p = {"faces": [{"body": corps, "point": pt(point)}], "designation": designation, "modeled": True, "from": pt(depuis)}
        if longueur is not None: p["length"] = num(longueur)
        self.cmd("solid.thread", _controle="fonction", name=self._nom(nom), **p)
        return nom

    def deplacer(self, corps, angle=None, axe=(0, 0, 1), origine=(0, 0, 0), translation=None, copie=None, nom="Deplacement"):
        """Rotates (angle in degrees around axe through origine) then translates the bodies; copie: name of the copied body
        (the originals stay)."""
        p = dict(bodies=list(corps), axis=pt(axe), origin=pt(origine))
        if angle: p["angle"] = "%s deg" % num(angle)
        if translation: p["translate"] = pt(translation)
        if copie: p.update(copy=True, body_name=copie)
        self.cmd("solid.move", _controle="fonction", name=self._nom(nom), **p)
        return nom

    def script(self):
        """Commands for solidcraft-cli run (without the check keys, kept separately, same index)."""
        cmds, ctl = [], []
        for c in self.cmds:
            p = dict(c["params"]); ctl.append(p.pop("_controle", None))
            cmds.append({"command": c["command"], "params": p})
        if self.couleur:
            cmds.append({"command": "appearance.assign", "params": {"bodies": [self.titre] + self.autres_corps, "color": self.couleur}}); ctl.append(None)
        cmds.append({"command": "inspect.measure", "params": {}}); ctl.append("mesure")
        return cmds, ctl


def mesurer_textes(lettres, police, hauteur=3):
    """Bounding box of each letter written alone by SolidCraft (sketch.text at (0, 0), left-aligned on the
    baseline, extruded): {letter: (xmin, ymin, xmax, ymax)}. One solidcraft-cli run, separate from the part."""
    import json, subprocess, tempfile, os
    cmds = []
    for i, l in enumerate(lettres):
        cmds += [{"command": "sketch.create", "params": {"plane": {"origin": [0, 0, 10 * i], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}, "name": "T%d" % i}},
                 {"command": "sketch.text", "params": {"text": l, "at": [0, 0], "height": hauteur, "font": police}},
                 {"command": "sketch.finish", "params": {}},
                 {"command": "solid.extrude", "params": {"distance": 1, "operation": "new", "name": "E%d" % i, "body_name": "L%d" % i}}]
    cmds.append({"command": "inspect.measure", "params": {}})
    with tempfile.TemporaryDirectory() as d:
        js, res = os.path.join(d, "t.json"), os.path.join(d, "r.json")
        json.dump({"commands": cmds}, open(js, "w"))
        subprocess.run(["solidcraft-cli", "run", js, "--results", "--json-out", res], check=True, capture_output=True)
        corps = json.load(open(res))[-1]["bodies"]
    out = {}
    for i, l in enumerate(lettres):
        bb = [b["bbox"] for b in corps if abs(b["bbox"]["min"][2] - 10 * i) < 1e-6]
        out[l] = (min(b["min"][0] for b in bb), min(b["min"][1] for b in bb), max(b["max"][0] for b in bb), max(b["max"][1] for b in bb))
    return out
