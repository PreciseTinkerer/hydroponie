# Clearances and interferences between meshes (STL or 3MF), numpy only: shared by the part checks of mecanique/,
# without FreeCAD or OpenSCAD (taken on 19/11/2026 from the outils/jeux.py of the pumps, which ran inside FreeCAD).
#   import sys; sys.path.insert(0, "../tools"); import jeux as J
#   corps = J.charge("corps", "travail/vue3d/corps.3mf")            # 3MF: objects, components, transforms
#   xiao = J.charge("xiao", "ref/xiao.3mf", M=[...12 numbers...])    # extra 3MF matrix (row vector)
#   J.journal("travail/controles.txt"); J.log(J.couple(xiao, corps))
#  - clearance = minimum distance between the two surfaces: vertices, triangle centers and points every PAS mm along
#    the edges of each, toward the triangles of the other; searched up to CAP mm, beyond that "> CAP"
#  - interference = points of one mesh INSIDE the other (parity of a slightly tilted +X ray) and their depth
#    (distance to the surface): an intended contact (flange resting on the wall) gives 0, a real collision > 0
#  - couple(X, Y, filtre): clearance limited to the points of X kept by the filter (zone), since an intended contact
#    would otherwise hide the minimum clearance of the pair
#  - groupe(X, G): same thing with a part made of convex pieces (prism, block: board and components, sweeps)
# The ray is only meaningful in a closed mesh (maillages.est_ferme): an OPEN mesh (STEP) is not tested
# as a container. Reading of STL and 3MF: maillages.py.
# Memory: a few GB for fine meshes of 1 million triangles; run under borne.
import numpy as np
from maillages import lire, est_ferme

CAP = 6.0; TOL = 0.01; PAS = 0.5
BASE = 1 << 20; OFF = 1 << 19
_journal = None; _lignes = []

def regler(cap=None, tol=None, pas=None):
    global CAP, TOL, PAS
    if cap is not None: CAP = float(cap)          # an integer would make integer distance arrays (dist)
    if tol is not None: TOL = tol
    if pas is not None: PAS = pas

def journal(chemin):
    """File where log() rewrites the whole report at each line (readable during the computation)."""
    global _journal, _lignes
    _journal, _lignes = chemin, []

def log(s):
    _lignes.append(s); print(s, flush=True)
    if _journal: open(_journal, "w").write("\n".join(_lignes) + "\n")

# --- check meshes ---
def maillage(nom, Pts, F, ferme):
    T = Pts[F]
    E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0)
    a, b = Pts[E[:, 0]], Pts[E[:, 1]]
    s = np.maximum(np.ceil(np.linalg.norm(b - a, axis=1) / PAS).astype(np.int64), 1); n = s - 1
    r = np.repeat(np.arange(len(E)), n); j = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
    S = np.concatenate([Pts, T.mean(1), a[r] + (b - a)[r] * ((j + 1) / s[r])[:, None]])
    return {"nom": nom, "V": Pts, "T": T, "S": S, "ferme": ferme}
def charge(nom, path, dx=(0, 0, 0), M=None):
    V, F = lire(path, M)
    return maillage(nom, V + np.array(dx, float), F, est_ferme(F))
def deplace(M, nom, dx):
    return {"nom": nom, "V": M["V"] + dx, "T": M["T"] + dx, "S": M["S"] + dx, "ferme": M["ferme"]}
def boites(nom, centres, t):
    c8 = np.array([[sx, sy, sz] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]) * np.array(t, float) / 2
    f = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1],
                  [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])
    P = np.concatenate([c8 + c for c in np.array(centres, float)]); F = np.concatenate([f + 8 * i for i in range(len(centres))])
    return maillage(nom, P, F, True)
def resume(M):
    return "%-9s %7d triangles %7d points  %-7s [%.1f..%.1f, %.1f..%.1f, %.1f..%.1f]" % (M["nom"], len(M["T"]), len(M["S"]),
        "ferme" if M["ferme"] else "OUVERT", *[f(M["V"][:, k]) for k in range(3) for f in (np.min, np.max)])

# --- sparse grid: each box [B0, B1] (one per triangle) registered in the cells of side c that it touches ---
def grille(B0, B1, c):
    lo = np.floor(B0 / c).astype(np.int64); n = np.floor(B1 / c).astype(np.int64) - lo + 1; tot = n.prod(1)
    ind = np.repeat(np.arange(len(B0)), tot); r = np.arange(tot.sum()) - np.repeat(np.cumsum(tot) - tot, tot)
    cle = np.zeros(len(ind), np.int64)
    for k in range(B0.shape[1]):
        nk = n[ind, k]; cle = cle * BASE + lo[ind, k] + r % nk + OFF; r = r // nk
    o = np.argsort(cle, kind="stable"); u, deb = np.unique(cle[o], return_index=True)
    return u, deb, np.append(deb[1:], len(o)), ind[o]
def cellules(P, c, G):
    # for each cell occupied by points: (point indices, indices of the boxes of grid G)
    q = np.floor(P / c).astype(np.int64); cle = np.zeros(len(P), np.int64)
    for k in range(P.shape[1]): cle = cle * BASE + q[:, k] + OFF
    o = np.argsort(cle, kind="stable"); cu, deb = np.unique(cle[o], return_index=True); fin = np.append(deb[1:], len(o))
    u, gdeb, gfin, gind = G; pos = np.minimum(np.searchsorted(u, cu), len(u) - 1)
    for a in range(len(cu)):
        if u[pos[a]] == cu[a]:
            yield o[deb[a]:fin[a]], gind[gdeb[pos[a]]:gfin[pos[a]]]

def pt_tri(P, A, B, C):
    # distance from each point to the nearest of the triangles (A, B, C), in chunks
    best = np.full(len(P), np.inf); nb = max(1, 300000 // max(len(A), 1))
    ab, ac, bc = B - A, C - A, C - B
    nrm = np.cross(ab, ac); n2 = (nrm * nrm).sum(-1); ok = n2 > 1e-16
    def seg(p, u, e):
        t = np.clip(((p - u) * e).sum(-1) / np.maximum((e * e).sum(-1), 1e-18), 0, 1)
        return np.linalg.norm(p - (u + e * t[..., None]), axis=-1)
    for j in range(0, len(P), nb):
        p = P[j:j+nb][:, None, :]
        ap = p - A
        h = (ap * nrm).sum(-1) / np.where(ok, n2, 1)                       # projection onto the plane
        q = p - nrm * h[..., None]
        c1 = (np.cross(ab, q - A) * nrm).sum(-1); c2 = (np.cross(bc, q - B) * nrm).sum(-1); c3 = (np.cross(A - C, q - C) * nrm).sum(-1)
        dint = np.where(ok & (c1 >= 0) & (c2 >= 0) & (c3 >= 0), np.abs(h) * np.sqrt(n2), np.inf)
        d = np.minimum(np.minimum(dint, seg(p, A, ab)), np.minimum(seg(p, A, ac), seg(p, B, bc)))
        best[j:j+nb] = d.min(1)
    return best
def dist(P, T, cap=None):
    cap = CAP if cap is None else cap
    d = np.full(len(P), cap)
    if not len(P) or not len(T): return d
    G = grille(T.min(1) - cap, T.max(1) + cap, cap)
    for ip, it in cellules(P, cap, G):
        d[ip] = np.minimum(d[ip], pt_tri(P[ip], T[it, 0], T[it, 1], T[it, 2]))
    return d
def dedans(P, T):
    # parity of the intersections of ray D starting at each point; triangles sorted into (y, z) columns of 4 mm
    res = np.zeros(len(P), bool)
    if not len(P): return res
    D = np.array([1.0, 0.000123, 0.000317]); D /= np.linalg.norm(D); m = 0.5   # ray drift over 1 m: 0.34
    G = grille(T.min(1)[:, 1:] - m, T.max(1)[:, 1:] + m, 4.0)
    for ip, it in cellules(P[:, 1:], 4.0, G):
        Pp = P[ip]; Tt = T[it]; Tt = Tt[Tt[:, :, 0].max(1) >= Pp[:, 0].min() - m]
        if not len(Tt): continue
        A = Tt[:, 0]; e1 = Tt[:, 1] - A; e2 = Tt[:, 2] - A
        h = np.cross(D, e2); det = (e1 * h).sum(-1); k = np.abs(det) > 1e-12
        A, e1, e2, h, det = A[k], e1[k], e2[k], h[k], det[k]
        nb = max(1, 300000 // max(len(A), 1)); cnt = np.zeros(len(ip), np.int64)
        for j in range(0, len(ip), nb):
            s = Pp[j:j+nb][:, None, :] - A; u = (s * h).sum(-1) / det
            q = np.cross(s, e1); v = (q * D).sum(-1) / det; t = (q * e2).sum(-1) / det
            cnt[j:j+nb] = ((u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-9)).sum(1)
        res[ip] = cnt % 2 == 1
    return res

def pt(x): return "(%.2f, %.2f, %.2f)" % tuple(x)
def cote(X, Y, lo, hi, filtre=None):
    # points of X in the zone [lo, hi] (and the filter): distance to the surface of Y, and those inside it
    S = X["S"]; k = np.all((S >= lo) & (S <= hi), 1)
    if filtre is not None: k &= filtre(S)
    S = S[k]; T = Y["T"]; kt = np.all((T.max(1) >= lo - CAP) & (T.min(1) <= hi + CAP), 1)
    d = dist(S, T[kt])
    ins = dedans(S, T) & (d > TOL) if Y["ferme"] else None
    return S, d, ins
def cotes(X, Y, filtre=None):
    """cote() in both directions (points of X / surface of Y, then the reverse without filter), in the common zone of
    the boxes grown by CAP; None if the boxes are more than CAP apart."""
    lo = np.maximum(X["V"].min(0), Y["V"].min(0)) - CAP; hi = np.minimum(X["V"].max(0), Y["V"].max(0)) + CAP
    if np.any(lo > hi): return None
    return cote(X, Y, lo, hi, filtre), cote(Y, X, lo, hi) if filtre is None else (np.zeros((0, 3)), np.zeros(0), None)
def couple(X, Y, filtre=None, interf=True):
    """Clearance between X and Y (and interferences); with filter: only the points of X it keeps. None if the boxes
    of the two meshes are more than CAP apart."""
    r = cotes(X, Y, filtre)
    if r is None: return None
    r1, r2 = r
    S, d, x = min((r for r in (r1, r2) if len(r[1])), key=lambda r: r[1].min(), default=(None, None, None))
    if S is None: return "aucun point dans la zone"
    i = d.argmin(); s = ("jeu %.3f mm pres de %s" % (d[i], pt(S[i]))) if d[i] < CAP else "jeu > %g mm" % CAP
    if not interf: return s
    for (S, d, ins), A, B in ((r1, X, Y), (r2, Y, X)):
        if filtre is not None and A is Y: continue
        if ins is None: s += " ; %s OUVERT : %s non teste dedans" % (B["nom"], A["nom"])
        elif ins.any():
            j = np.argmax(np.where(ins, d, -1))
            s += " ; INTERFERENCE %d pts de %s dans %s, %.3f mm au plus pres de %s" % (ins.sum(), A["nom"], B["nom"], d[j], pt(S[j]))
    return s

def couples(A, B=None, entete=None):
    """log() of couple() for each pair of A x B (or of A among themselves), skipping distant pairs."""
    if entete: log(entete)
    paires = [(X, Y) for X in A for Y in B] if B is not None else [(A[i], Y) for i in range(len(A)) for Y in A[i + 1:]]
    for X, Y in paires:
        r = couple(X, Y)
        if r: log("%-9s / %-9s : %s" % (X["nom"], Y["nom"], r))

# --- parts made of convex pieces: board and its components, sweeps ---
# The ray of dedans() only works in a closed mesh WITHOUT overlap: a part made of overlapping blocks
# (PCB and components, hulls of a sweep) is given as a list of convex pieces, one mesh each.
def prisme(nom, poly, z0, z1):
    """Closed right prism: convex polygon poly [(x, y)...] extruded from z0 to z1."""
    p = np.array(poly, float); n = len(p)
    V = np.concatenate([np.column_stack([p, np.full(n, z0)]), np.column_stack([p, np.full(n, z1)])])
    F = [[0, i + 1, i] for i in range(1, n - 1)] + [[n, n + i, n + i + 1] for i in range(1, n - 1)]
    F += [f for i in range(n) for f in ([i, (i + 1) % n, n + (i + 1) % n], [i, n + (i + 1) % n, n + i])]
    return maillage(nom, V, np.array(F), True)
def pave(nom, a, b):
    """Block with corners a and b (x, y, z)."""
    return prisme(nom, [(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])], a[2], b[2])
def poly_arrondi(x0, y0, x1, y1, r, n=48):
    """Rectangle with corners R r (n segments per quarter circle, vertices on the arc)."""
    pts = []
    for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        pts += [(cx + r * np.cos(np.radians(a + 90 * k / n)), cy + r * np.sin(np.radians(a + 90 * k / n))) for k in range(n + 1)]
    return pts
def poly_oblong(c1, c2, r, n=96):
    """Hull of two circles of radius r (n segments per half turn, vertices on the circles); one circle if c1 = c2."""
    d = np.subtract(c2, c1, dtype=float); L = np.hypot(*d)
    a0 = np.degrees(np.arctan2(d[1], d[0])) if L > 1e-12 else 0
    pts = [(c2[0] + r * np.cos(np.radians(a0 - 90 + 180 * k / n)), c2[1] + r * np.sin(np.radians(a0 - 90 + 180 * k / n))) for k in range(n + 1)]
    pts += [(c1[0] + r * np.cos(np.radians(a0 + 90 + 180 * k / n)), c1[1] + r * np.sin(np.radians(a0 + 90 + 180 * k / n))) for k in range(n + 1)]
    return pts if L > 1e-12 else pts[:2 * n]
def groupe(X, G, filtre=None):
    """couple() of X with a part G given as convex pieces (list of closed meshes): minimum clearance over all
    the pieces (and the piece), pieces in interference (points, greatest depth). None if all are far away."""
    best = (np.inf, None, None); inter = []; vus = False
    for Y in G:
        r = cotes(X, Y, filtre)
        if r is None: continue
        for k, (S, d, ins) in enumerate(r):
            if not len(d): continue
            vus = True; i = d.argmin()
            if d[i] < best[0]: best = (d[i], S[i], Y["nom"])
            if ins is not None and ins.any():
                j = np.argmax(np.where(ins, d, -1)); A, B = (X, Y) if k == 0 else (Y, X)
                inter.append((A["nom"], B["nom"], ins.sum(), d[j], S[j]))
    if not vus: return None
    s = ("jeu %.3f mm pres de %s (%s)" % (best[0], pt(best[1]), best[2])) if best[0] < CAP else "jeu > %g mm" % CAP
    if inter:
        pire = max(inter, key=lambda t: t[3])
        s += " ; INTERFERENCE %d morceau(x), %d pts, %.3f mm au plus profond (%s dans %s pres de %s)" % (
            len(inter), sum(t[2] for t in inter), pire[3], pire[0], pire[1], pt(pire[4]))
    return s
