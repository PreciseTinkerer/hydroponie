# Reading a STEP with SolidCraft (solidcraft-cli, without FreeCAD): tree and placements, meshes of the parts in their
# own frame, faces and edges, plane sections. Replaces the FreeCAD tools of the reworks (inventaire, extraire, analyse,
# faces, placements, coupe), 20/11/2026.
# The STEP is inserted as is (file.insert_step, product names, file axes kept): one component per product,
# one occurrence per placement, one body per solid ("panier", "panier (2)"... when a product has several).
# Own frame of a body: the one of its product in the file, like the FreeCAD Placement reset to zero. SolidCraft
# returns the geometry at the position of the first occurrence of the product: step.py brings it back by the inverse of that placement
# (check: box of the exported mesh = box of the body according to eval).
#   python3 step.py inventaire <file.step> [output.txt]       tree, placements, bodies (volume, area, faces, types)
#   python3 step.py placements <file.step> [output.json]      3 x 4 matrix of each occurrence in the assembly
#   python3 step.py extraire <file.step> <output.stl|.3mf> <body>... [--fleche F] [--decalage dx,dy,dz] [--assemblage]
#       bodies merged in the own frame of the first one (--assemblage: at the position of the first occurrence of each);
#       <body>: name of a body, or of a product followed by "/" for all its bodies; fleche (chordal deviation) 0.05 by default
#   python3 step.py faces <file.step> <folder> <body>...    faces_<body>.txt: each face, then its edges
#   python3 step.py analyse <file.step> <folder> <body>...  analyse_<body>.txt: faces grouped by type
#   python3 step.py coupe <file.step> <body> <x|y|z> <value> <output.json>   section outlines (polylines)
# As a module (extraire.py of the reworks): S = step.Step(fichier); S.maillages({sortie: (corps, fleche, decalage)});
#   S.coupe(corps, "y", valeur), S.faces(corps).
# Chordal deviation (mm): model.mesh respects it up to 16 384 triangles; beyond that, file.export_stl at the
# coarsest quality whose chord (2e-4, 5e-5 or 1e-5 of the body size) does not exceed it, finest at best:
# the meshes of large parts are finer, so heavier, than with FreeCAD.
# Faces: types and parameters taken from the tagged mesh (3MF "tagged", each triangle carries its face): plane and
# cylinder given by SolidCraft (model.faces), cone, sphere and torus fitted on the meridian of the vertices; edges (model.edges):
# segment, arc or circle from their ends, their midpoint and their length.
# Under borne (BORNE_MAX, 8G by default: construction.cli). Working folder: STEP_TRAVAIL, else a temporary folder.
import os, sys, re, io, json, math, struct, zipfile, tempfile
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI); sys.path.insert(1, os.path.join(ICI, ".."))
from construction import cli
import maillages

CORDE = (("standard", 2e-4), ("fine", 5e-5), ("finest", 1e-5))

def r3(v): return round(float(v), 3) + 0.0
def vec(v): return "(%g, %g, %g)" % tuple(r3(x) for x in v)
def appliquer(M, P):                          # points (n, 3), 4 x 4 matrix as row vector (the SolidCraft one)
    return np.c_[P, np.ones(len(P))] @ M[:, :3]

class Step:
    def __init__(self, chemin, travail=None):
        self.chemin = os.path.abspath(chemin)
        self.dir = travail or os.environ.get("STEP_TRAVAIL") or tempfile.mkdtemp(prefix="step_")
        os.makedirs(self.dir, exist_ok=True)
        self.sc = os.path.join(self.dir, "step.sc")
        ins = {"command": "file.insert_step", "params": {"path": self.chemin, "names": "product"}}
        r = cli([ins, {"command": "component.list", "params": {}}], self._f("lecture.json"), self._f("lecture.resultats.json"),
                "--save", self.sc)
        self.insertion = r[0]
        comps = {c["id"]: c for c in r[1]["components"]}
        self.composants = comps
        self.occurrences = []                 # (path, component, matrix in the assembly)
        W = {}
        def descendre(cid, Mp, chemin):
            for o in comps[cid]["children"]:
                M = np.array(o["transform"], float) @ Mp
                self.occurrences.append((chemin + [o["name"]], o["component"], M))
                W.setdefault(o["component"], M)
                descendre(o["component"], M, chemin + [o["name"]])
        descendre(0, np.eye(4), [])
        self.corps = {}                       # name -> component, product, M (first occurrence), eval measurements
        for cid, c in comps.items():
            for b in c["bodies"]:
                self.corps[b] = {"composant": cid, "produit": c["name"], "M": W.get(cid, np.eye(4))}
        ev = self._f("eval.json")
        e = cli_eval(self.sc, ev)
        for b in e["bodies"]:
            if b["name"] in self.corps: self.corps[b["name"]]["eval"] = b

    def _f(self, n): return os.path.join(self.dir, n)

    def run(self, cmds, nom):
        return cli(cmds, self._f(nom + ".json"), self._f(nom + ".resultats.json"), "--in", self.sc)

    def noms(self, corps):
        """Body names: "product/" gives all the bodies of the product."""
        out = []
        for c in corps:
            if c.endswith("/"):
                L = [b for b, d in self.corps.items() if d["produit"] == c[:-1]]
                if not L: raise KeyError("produit inconnu : %s" % c[:-1])
                out += sorted(L, key=lambda b: (len(b), b))
            elif c in self.corps: out.append(c)
            else: raise KeyError("corps inconnu : %s (corps : %s)" % (c, ", ".join(self.corps)))
        return out

    def taille(self, b):
        bb = self.corps[b]["eval"]["bbox"]; return float(np.linalg.norm(np.subtract(bb["max"], bb["min"])))

    def local(self, b, P, direction=False):
        """Assembly coordinates (first occurrence) -> own frame of body b."""
        Mi = np.linalg.inv(self.corps[b]["M"])
        return np.asarray(P, float) @ Mi[:3, :3] if direction else appliquer(Mi, np.asarray(P, float))

    def maillage_corps(self, liste):
        """list of (body, fleche) -> {(body, fleche): (V, F) in its own frame}. Exports in a single pass."""
        out, exports = {}, []
        def ranger(b, f, V, F):               # V: at the position of the first occurrence (model.mesh too, despite its
            bb = self.corps[b]["eval"]["bbox"]  # "component-local-mm"), checked against the eval box
            if np.abs(V.min(0) - bb["min"]).max() > 0.05 or np.abs(V.max(0) - bb["max"]).max() > 0.05:
                raise RuntimeError("%s : maillage hors de la boite d'eval (occurrence inattendue)" % b)
            out[(b, f)] = (self.local(b, V), F)
        for b, f in liste:
            try:
                r = self.run([{"command": "model.mesh", "params": {"body": b, "tolerance": f}}], "mesh")
                ranger(b, f, np.array(r[0]["positions"], float).reshape(-1, 3), np.array(r[0]["triangles"], np.int64).reshape(-1, 3))
            except RuntimeError as e:
                if "budget" not in str(e): raise
                q = next((n for n, k in CORDE if k * self.taille(b) <= f), "finest")
                exports.append((b, f, q, self._f("export_%d.stl" % len(exports))))
        if exports:
            self.run([{"command": "file.export_stl", "params": {"path": p, "bodies": [b], "quality": q}} for b, f, q, p in exports], "export")
            for b, f, q, p in exports: ranger(b, f, *maillages.lire(p))
        return out

    def maillages(self, sorties):
        """{file: (bodies, fleche, offset[, "assemblage"])} -> .stl / .3mf files; report lines.
        Bodies in the own frame of the first one, or with "assemblage" at the position of the first occurrence of each."""
        demandes = {}
        for f, (corps, fl, *_) in sorties.items():
            for b in self.noms(corps): demandes[(b, fl)] = 1
        M = self.maillage_corps(list(demandes))
        log = []
        for f, (corps, fl, dec, *rep) in sorties.items():
            noms = self.noms(corps); ref = noms[0]; Vs, Fs, n = [], [], 0
            for b in noms:
                V, F = M[(b, fl)]
                if rep == ["assemblage"]: V = appliquer(self.corps[b]["M"], V)
                elif b != ref:                # same placement as the first: own frame of the first
                    V = self.local(ref, appliquer(self.corps[b]["M"], V))
                Vs.append(V); Fs.append(F + n); n += len(V)
            V = np.vstack(Vs) + (dec or (0, 0, 0)); F = np.vstack(Fs)
            os.makedirs(os.path.dirname(os.path.abspath(f)), exist_ok=True)
            (ecrire_3mf if f.lower().endswith(".3mf") else ecrire_stl)(f, V, F, os.path.splitext(os.path.basename(f))[0])
            T = V[F]; vol = np.einsum("ij,ij->i", T[:, 0], np.cross(T[:, 1], T[:, 2])).sum() / 6
            log.append("%-36s %8d facettes  %11.2f mm3  %9d octets" % (os.path.relpath(f), len(F), vol, os.path.getsize(f)))
        return log

    # ---------- faces and edges ----------
    def faces(self, b):
        """Faces of body b in its own frame: list of dicts (type, parameters, area, box, edges)."""
        p = self._f("faces.3mf")
        r = self.run([{"command": "file.save_mesh", "params": {"path": p, "format": "3mf-tagged", "bodies": [b], "quality": "fine"}},
                      {"command": "model.faces", "params": {"body": b}},
                      {"command": "model.edges", "params": {"body": b}}], "faces")
        V, F, tag = lire_tags(p)
        V = self.local(b, V); T = V[F]
        N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(N, axis=1) / 2
        N = N / np.maximum(2 * A, 1e-300)[:, None]; C = T.mean(1)
        faces, par_nom = [], {}
        for f in r[1]["faces"]:
            k = tag == f["index"]; d = {"index": f["index"], "aire": float(A[k].sum()), "aretes": []}   # fine mesh
            Vf = T[k].reshape(-1, 3)
            d["boite"] = (Vf.min(0), Vf.max(0)) if len(Vf) else (np.zeros(3), np.zeros(3))
            if f.get("plane_normal") is not None:
                n = self.local(b, [f["plane_normal"]], True)[0]; c = self.local(b, [f["centroid"]])[0]
                d.update(type="Plan", n=n, d=float(c @ n))
            elif f.get("cylinder"):
                cy = f["cylinder"]; a = self.local(b, [cy["axis"]], True)[0]; o = self.local(b, [cy["origin"]])[0]
                d.update(type="Cylindre", R=cy["radius"], axe=a, c0=o - a * (o @ a),
                         sens=sens(C[k], N[k], A[k], o, a))
            else:
                d.update(type="Autre")
            d["k"] = k; d["voisines"] = []
            faces.append(d); par_nom[f["name"]] = d
        for e in r[2]["edges"]:
            voisines = [par_nom.get(re.sub(r"~\d+$", "", n)) for n in (e["name"] or "").split("|")]
            texte, cercle = arete(self, b, e, voisines)
            for d in voisines:
                if d is not None:
                    d["aretes"].append(texte)
                    d.setdefault("voisines", []).extend(v for v in voisines if v is not None and v is not d)
                    if cercle: d.setdefault("cercles", []).append(cercle)
        for d in faces:
            if d["type"] == "Autre":
                d.update(ajuster(T[d["k"]].reshape(-1, 3), C[d["k"]], N[d["k"]], A[d["k"]], d.get("cercles", [])))
        for d in faces:                        # small pieces still unknown: surface of a neighbouring face?
            if d["type"] == "Autre":
                for v in d["voisines"]:
                    if v["type"] in ("Cone", "Sphere", "Tore") and sur_surface(v, T[d["k"]].reshape(-1, 3)):
                        k = d["k"]; d.update({x: y for x, y in v.items() if x not in ("index", "aire", "aretes", "boite", "k", "voisines", "cercles")})
                        if v["type"] == "Cone":
                            d["sens"] = sens(C[k], N[k], A[k], v["apex"], v["axe"])
                            rr = meridienne(T[k].reshape(-1, 3), v["apex"], v["axe"])[1]; d["R"] = (rr.min(), rr.max())
                        break
        for d in faces: d.pop("k", None); d.pop("voisines", None)
        return faces

    def coupe(self, b, axe, valeur, fleche=0.002):
        """Outlines of the section of body b by the plane axe = valeur (own frame), as closed polylines in the
        two other axes (y: (x, z), like the former coupe_y.py of the tower), material on the left (positive signed area:
        solid, negative: hole; the reverse of the FreeCAD direction)."""
        V, F = self.maillage_corps([(b, fleche)])[(b, fleche)]
        i = "xyz".index(axe); u, v = [j for j in range(3) if j != i]
        if i == 1: u, v = 0, 2
        return trancher(V, F, i, valeur, u, v)

def cli_eval(sc, sortie):
    import subprocess
    env = dict(os.environ); env.setdefault("BORNE_MAX", "8G")
    r = subprocess.run(["borne", "solidcraft-cli", "eval", "--in", sc, "--json-out", sortie], env=env, capture_output=True, text=True)
    if r.returncode != 0: raise RuntimeError("eval en echec : %s" % (r.stderr or r.stdout)[-2000:])
    return json.load(open(sortie))

# ---------- meshes: tagged reading, writing ----------
def lire_tags(p):
    x = zipfile.ZipFile(p).read("3D/3dmodel.model").decode()
    V = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', x), float)
    t = re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"[^>]*?ft:face="(\d+)"', x)
    a = np.array(t, np.int64).reshape(-1, 4)
    return V, a[:, :3], a[:, 3]

def ecrire_stl(f, V, F, nom=""):
    T = V[F].astype("<f4"); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    N /= np.maximum(np.linalg.norm(N, axis=1), 1e-30)[:, None]
    a = np.zeros(len(F), np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])); a["n"] = N; a["v"] = T
    with open(f, "wb") as o:
        o.write(nom.encode()[:80].ljust(80, b" ")); o.write(struct.pack("<I", len(F))); o.write(a.tobytes())

def ecrire_3mf(f, V, F, nom):
    """One object, vertices by index, degenerate triangles omitted; fixed date (same mesh, same file)."""
    from xml.sax.saxutils import quoteattr
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    s = "\n".join('<vertex x="%.6g" y="%.6g" z="%.6g"/>' % tuple(p) for p in V)
    t = "\n".join('<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(q) for q in F)
    modele = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="fr-CH" '
              'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">\n<resources><object id="1" type="model" '
              'name=%s><mesh>\n<vertices>\n%s\n</vertices>\n<triangles>\n%s\n</triangles>\n</mesh></object></resources>\n'
              '<build><item objectid="1"/></build>\n</model>\n' % (quoteattr(nom), s, t))
    parts = [("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/'
              'package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.'
              'relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-'
              '3dmodel+xml"/></Types>\n'),
             ("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/'
              'package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.'
              'microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>\n'),
             ("3D/3dmodel.model", modele)]
    with zipfile.ZipFile(f, "w") as z:
        for c, x in parts: z.writestr(zipfile.ZipInfo(c, (1980, 1, 1, 0, 0, 0)), x.encode(), zipfile.ZIP_DEFLATED, 9)

# ---------- face types ----------
def sens(C, N, A, o, a):
    """creux (hollow, normal toward the axis) or plein (solid), over the triangles of the face."""
    R = (C - o) - np.outer((C - o) @ a, a)
    return "creux" if (np.einsum("ij,ij->i", R, N) * A).sum() < 0 else "plein"

def meridienne(P, p, a):
    h = (P - p) @ a; return h, np.linalg.norm((P - p) - np.outer(h, a), axis=1)

def ecarts(P, p, a, modele):
    """Deviations of vertices P from the best line (cone) or best circle (sphere, torus) of their meridian around
    the axis (p, a), and the parameters of that line or circle."""
    h, rr = meridienne(P, p, a)
    if modele == "droite":
        M = np.c_[h, np.ones_like(h)]; x = np.linalg.lstsq(M, rr, rcond=None)[0]; return rr - M @ x, x
    M = np.c_[2 * h, 2 * rr, np.ones_like(h)]; h0, R0, k = np.linalg.lstsq(M, h ** 2 + rr ** 2, rcond=None)[0]
    rt = math.sqrt(max(k + h0 ** 2 + R0 ** 2, 0)); return np.hypot(h - h0, rr - R0) - rt, (h0, R0, rt)

def recaler(P, p0, a0, modele):
    """Axis refined by least squares (4 parameters: direction and position, normal to the starting axis)."""
    from scipy.optimize import least_squares
    a0 = a0 / np.linalg.norm(a0); e1 = np.cross(a0, [1, 0, 0] if abs(a0[0]) < 0.9 else [0, 1, 0]); e1 /= np.linalg.norm(e1)
    e2 = np.cross(a0, e1)
    def axe(x):
        a = a0 + x[0] * e1 + x[1] * e2; return p0 + x[2] * e1 + x[3] * e2, a / np.linalg.norm(a)
    sol = least_squares(lambda x: ecarts(P, *axe(x), modele)[0], np.zeros(4), x_scale=[1e-2, 1e-2, 1, 1])
    p, a = axe(sol.x); e, prm = ecarts(P, p, a, modele); return np.abs(e).max(), p, a, prm

def surface(modele, p, a, prm, P, C, N, A, tol):
    """Cone, sphere or torus with meridian prm around the axis (p, a)."""
    if modele == "droite":
        m, q = prm
        if abs(m) < 1e-6: return None
        apex = p + a * (-q / m)               # rr = 0
        if m < 0: a, m = -a, -m               # axis in the direction where the cone opens
        rr = meridienne(P, apex, a)[1]
        return {"type": "Cone", "demi_angle": math.degrees(math.atan(m)), "R": (rr.min(), rr.max()), "axe": a, "apex": apex,
                "sens": sens(C, N, A, apex, a)}
    h0, R0, rt = prm; centre = p + a * h0
    if abs(R0) < tol:
        return {"type": "Sphere", "R": rt, "centre": centre,
                "sens": "creux" if (np.einsum("ij,ij->i", C - centre, N) * A).sum() < 0 else "plein"}
    rad = (C - centre) - np.outer((C - centre) @ a, a); rad /= np.maximum(np.linalg.norm(rad, axis=1), 1e-30)[:, None]
    tube = centre + R0 * rad
    return {"type": "Tore", "R": R0, "r": rt, "axe": a, "centre": centre,
            "sens": "creux" if (np.einsum("ij,ij->i", C - tube, N) * A).sum() < 0 else "plein"}

def tolerance(P): return max(5e-3, 1e-4 * float(np.linalg.norm(P.max(0) - P.min(0))))

def ajuster(Vf, C, N, A, cercles):
    """Face that is neither plane nor cylinder: cone, sphere or torus, else freeform. The mesh vertices lie on the
    surface (within the STEP edge tolerance, up to 2.5e-3 from the original drawing: allowed deviation 5e-3); their
    meridian around the axis is a line (cone) or a circle (sphere, center on the axis; torus). Axis refined by
    least squares, starting from each border circle (edge arcs, sometimes splines that approximate them within
    0.03) and from the axis derived from the normals. The cone goes before the sphere: a narrow band whose vertices are
    only on its two border circles (chamfer) has only two meridian points, through which spheres also pass."""
    P = np.unique(np.round(Vf, 9), axis=0)
    if len(P) < 4: return {"type": "Autre"}
    tol = tolerance(P); departs = [(c["c"], c["ax"]) for c in cercles]
    w = A / A.sum(); m = (w[:, None] * N).sum(0); Q = (w[:, None, None] * np.einsum("ij,ik->ijk", N - m, N - m)).sum(0)
    a = np.linalg.eigh(Q)[1][:, 0]; Pl = np.eye(3)[None] - N[:, :, None] * N[:, None, :]
    p = np.linalg.lstsq((w[:, None, None] * Pl).sum(0), np.einsum("i,ijk,ik->j", w, Pl, C), rcond=None)[0]
    departs.append((p, a))
    for modele in ("droite", "cercle"):
        best = None
        for p0, a0 in departs:
            r = recaler(P, np.asarray(p0, float), np.asarray(a0, float), modele)
            if best is None or r[0] < best[0]: best = r
        if best[0] < tol and (modele == "droite" or len(P) > 4):
            d = surface(modele, *best[1:], P, C, N, A, tol)
            if d: return d
    return {"type": "Autre"}

def sur_surface(d, Vf):
    """Are the vertices Vf on the surface (cone, sphere, torus) described by d?"""
    P = np.unique(np.round(Vf, 9), axis=0); tol = tolerance(P)
    if d["type"] == "Sphere": e = np.linalg.norm(P - d["centre"], axis=1) - d["R"]
    elif d["type"] == "Cone":
        h, rr = meridienne(P, d["apex"], d["axe"]); e = rr - h * math.tan(math.radians(d["demi_angle"]))
    elif d["type"] == "Tore":
        h, rr = meridienne(P, d["centre"], d["axe"]); e = np.hypot(h, rr - d["R"]) - d["r"]
    else: return False
    return np.abs(e).max() < tol

def arete(S, b, e, faces):
    """Segment, arc or circle (axis: that of a neighbouring face for a full circle), else curve: (text, circle),
    circle = {c, ax, R} or None. The length returned by SolidCraft is that of a polyline (two segments at least:
    -10 % on a half circle of 1.25): an arc is the circle through the three (exact) points, kept if that length falls
    between the start-mid-end polyline and the arc length."""
    p0, pm, p1 = (S.local(b, [e[k]])[0] if e.get(k) is not None else None for k in ("start", "mid", "end"))
    L = e["length"]
    if p0 is None: return "? (long %g)" % r3(L), None
    corde = np.linalg.norm(p1 - p0)
    if abs(corde - L) < 1e-6 * max(1, L): return "L %s -> %s" % (vec(p0), vec(p1)), None
    if corde < 1e-7 * max(1, L):              # closed: full circle?
        R = np.linalg.norm(pm - p0) / 2; c = (p0 + pm) / 2
        if 4 * R * (1 - 1e-6) <= L <= 2 * math.pi * R * (1 + 1e-6):
            ax = next((f["axe"] for f in faces if f is not None and "axe" in f), None)
            if ax is None: ax = next((f["n"] for f in faces if f is not None and "n" in f), None)
            return ("C centre %s axe %s R %g : ferme en %s" % (vec(c), vec(ax) if ax is not None else "?", r3(R), vec(p0)),
                    {"c": c, "ax": ax, "R": R} if ax is not None else None)
        return "courbe fermee en %s (long %g)" % (vec(p0), r3(L)), None
    u, v = p0 - pm, p1 - pm; n = np.cross(u, v)
    if np.linalg.norm(n) > 1e-12:             # circle through the three points
        c = pm + (np.dot(u, u) * np.cross(v, n) + np.dot(v, v) * np.cross(n, u)) / (2 * np.dot(n, n))
        R = np.linalg.norm(p0 - c); t = 2 * math.asin(min(1, np.linalg.norm(p0 - pm) / (2 * R))) * 2
        if (np.linalg.norm(u) + np.linalg.norm(v)) * (1 - 1e-6) <= L <= R * t * (1 + 1e-6):
            ax = n / np.linalg.norm(n)
            return "C centre %s axe %s R %g : %s -> %s" % (vec(c), vec(ax), r3(R), vec(p0), vec(p1)), {"c": c, "ax": ax, "R": R}
    return "courbe %s -> %s (long %g)" % (vec(p0), vec(p1), r3(L)), None

def description(d):
    t = d["type"]
    if t == "Plan": return "Plan n%s d=%g" % (vec(d["n"]), r3(d["d"]))
    if t == "Cylindre": return "Cylindre R=%g %s axe%s passe par%s" % (r3(d["R"]), d["sens"], vec(d["axe"]), vec(d["c0"]))
    if t == "Cone": return "Cone demi-angle=%g R=%g..%g %s axe%s apex%s" % (r3(d["demi_angle"]), r3(d["R"][0]), r3(d["R"][1]), d["sens"], vec(d["axe"]), vec(d["apex"]))
    if t == "Sphere": return "Sphere R=%g %s centre%s" % (r3(d["R"]), d["sens"], vec(d["centre"]))
    if t == "Tore": return "Tore R=%g r=%g %s axe%s centre%s" % (r3(d["R"]), r3(d["r"]), d["sens"], vec(d["axe"]), vec(d["centre"]))
    return "Autre (forme libre)"

def cle(d):
    """Grouping key (analyse): like the former analyse.py (FreeCAD), without the extent of each face; cone by its
    apex (FreeCAD: by the radius R0 at the STEP reference point, which SolidCraft does not return)."""
    t = d["type"]
    if t == "Plan": return (t, vec(d["n"]), r3(d["d"]))
    if t == "Cylindre": return (t, "R=%g" % r3(d["R"]), d["sens"], "axe" + vec(d["axe"]), "passe par" + vec(d["c0"]))
    if t == "Cone":
        return (t, "demi-angle=%g" % round(d["demi_angle"], 2), d["sens"], "axe" + vec(d["axe"]),   # fitted: within 1e-3
                "apex(%g, %g, %g)" % tuple(round(float(x), 2) + 0.0 for x in d["apex"]))
    if t in ("Sphere", "Tore"): return (description(d),)
    return (t,)

# ---------- section ----------
def trancher(V, F, i, val, u, v):
    """Section of the mesh (V, F) by the plane x_i = val: polylines in (u, v), material on the left, closed (first point
    repeated). Welded vertices, points taken on the mesh edges and outlines chained by edge: two neighbouring
    triangles give exactly the same point."""
    _, j, inv = np.unique(np.round(V, 7), axis=0, return_index=True, return_inverse=True)
    V = V[j]; F = inv.reshape(-1)[F]
    s = V[:, i] - val
    s[np.abs(s) < 1e-9] = 1e-9                # vertex in the plane: nudged by a hair
    S = s[F]; F = F[(S.min(1) < 0) & (S.max(1) > 0)]
    T = V[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    e = np.zeros(3); e[i] = 1
    def point(a, b):
        a, b = min(a, b), max(a, b); return (a, b), V[a] + (V[b] - V[a]) * (s[a] / (s[a] - s[b]))
    suite = {}                                # entry edge -> (exit edge, entry point)
    for f, nn in zip(F, n):
        (ka, p), (kb, q) = [point(f[a], f[b]) for a, b in ((0, 1), (1, 2), (2, 0)) if (s[f[a]] < 0) != (s[f[b]] < 0)]
        if ((q - p) @ np.cross(e, nn) < 0) != ((u, v) == (0, 2)):   # (x, z) seen from -y: reversed direction
            (ka, p), (kb, q) = (kb, q), (ka, p)
        suite[ka] = (kb, p)
    out, vus = [], set()
    for k0 in list(suite):
        if k0 in vus: continue
        c, k = [], k0
        while k in suite and k not in vus:
            vus.add(k); k, p = suite[k]; c.append(p[[u, v]])
        if k == k0: c.append(c[0])
        out.append([[round(float(x), 4), round(float(y), 4)] for x, y in c])
    return out

# ---------- text outputs ----------
def inventaire(S):
    L = ["%s : %s, %d produits, %d occurrences, %d corps" % (os.path.basename(S.chemin), S.insertion.get("system", "?"),
         len(S.composants) - 1, len(S.occurrences), len(S.corps))]
    for chemin, cid, M in S.occurrences:
        R = M[:3, :3].T; ang = math.degrees(math.acos(max(-1, min(1, (np.trace(R) - 1) / 2))))
        w = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])
        ax = w / np.linalg.norm(w) if np.linalg.norm(w) > 1e-9 else np.array([0, 0, 1.0])
        L.append("  " * (len(chemin) - 1) + "%s  pos=%s rot=%s %.2f°" % (chemin[-1], vec(M[3, :3]), vec(ax), ang))
        if chemin[-1].endswith(":1"):
            for b, d in S.corps.items():
                if d["composant"] != cid or "eval" not in d: continue
                e = d["eval"]; bb = e["bbox"]
                L.append("  " * len(chemin) + "corps '%s' : vol %.1f aire %.1f faces %d %s ferme %s" % (
                    b, e["volume_mm3"], e["area_mm2"], e["faces"], json.dumps(e["face_types"]), e["closed"]))
                L.append("  " * len(chemin) + "   boite (assemblage) X %.3f..%.3f  Y %.3f..%.3f  Z %.3f..%.3f" % (
                    bb["min"][0], bb["max"][0], bb["min"][1], bb["max"][1], bb["min"][2], bb["max"][2]))
    return "\n".join(L) + "\n"

def placements(S):
    return [{"nom": c[-1], "chemin": "/".join(c), "m": [list(map(float, l)) for l in M.T[:3]]} for c, cid, M in S.occurrences]

def texte_faces(S, b, F):
    L = ["%s  (repere propre ; placement de la premiere occurrence : pos %s)" % (b, vec(S.corps[b]["M"][3, :3]))]
    for d in F:
        lo, hi = d["boite"]
        L.append("F%d %s  aire %.2f  boite X %.3f..%.3f Y %.3f..%.3f Z %.3f..%.3f" % (
            d["index"], description(d), d["aire"], lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
        L += ["      " + a for a in d["aretes"]]
    return "\n".join(L) + "\n"

def texte_analyse(S, b, F):
    e = S.corps[b]["eval"]
    L = ["%s  (repere propre)" % b, "vol %.2f  aire %.1f  faces %d %s" % (e["volume_mm3"], e["area_mm2"], e["faces"], json.dumps(e["face_types"]))]
    g = {}
    for d in F: g.setdefault(cle(d), []).append(d)
    for k in sorted(g, key=lambda k: (k[0], str(k[1:]))):
        fs = g[k]; lo = np.min([d["boite"][0] for d in fs], 0); hi = np.max([d["boite"][1] for d in fs], 0)
        L.append("%-80s n=%-4d aire %9.1f  X %.2f..%.2f Y %.2f..%.2f Z %.2f..%.2f" % (" ".join(map(str, k)), len(fs),
                 sum(d["aire"] for d in fs), lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
    return "\n".join(L) + "\n"

def fichier(nom): return re.sub(r"[^\w.-]+", "_", nom).strip("_")

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2: sys.exit(__doc__ or "voir l'en-tete de step.py")
    cmd, S = a[0], Step(a[1])
    if cmd == "inventaire":
        t = inventaire(S); open(a[2], "w", encoding="utf-8").write(t) if len(a) > 2 else sys.stdout.write(t)
    elif cmd == "placements":
        t = json.dumps(placements(S), indent=1, ensure_ascii=False); open(a[2], "w", encoding="utf-8").write(t) if len(a) > 2 else print(t)
    elif cmd == "extraire":
        fl, dec, rep, corps, i = 0.05, None, [], [], 3
        while i < len(a):
            if a[i] == "--fleche": fl = float(a[i + 1]); i += 2
            elif a[i] == "--decalage": dec = tuple(float(x) for x in a[i + 1].split(",")); i += 2
            elif a[i] == "--assemblage": rep = ["assemblage"]; i += 1
            else: corps.append(a[i]); i += 1
        print("\n".join(S.maillages({a[2]: (corps, fl, dec, *rep)})))
    elif cmd in ("faces", "analyse"):
        os.makedirs(a[2], exist_ok=True)
        for b in S.noms(a[3:]):
            t = (texte_faces if cmd == "faces" else texte_analyse)(S, b, S.faces(b))
            p = os.path.join(a[2], "%s_%s.txt" % (cmd, fichier(b))); open(p, "w", encoding="utf-8").write(t); print(p)
    elif cmd == "coupe":
        b = S.noms([a[2]])[0]; c = S.coupe(b, a[3], float(a[4]))
        json.dump(c, open(a[5], "w")); print(len(c), "contours")
    else:
        sys.exit("commande inconnue : %s" % cmd)
