# Curves of the fillet centres of the stage, translated from tour.scad (sp_TA, sp_TB, sp_chA, sp_chB and their functions):
# same formulas, same steps, same bisections. Frame of a pocket (w, t, z). Each slice: [centre, towards
# surface 1, towards surface 2] (unit directions), as for boule_roulante.
import math
import numpy as np
import param as P
from param import sin, cos, tan, asin, acos, atan2

def V(*a): return np.array(a, dtype=float)
def nrm(v): return float(np.linalg.norm(v))
def sign(x): x = float(x); return (x > 0) - (x < 0)
def rng(a, s, b):
    """OpenSCAD [a:s:b] (b included when it falls on the step)."""
    n = int(math.floor((b - a) / s + 1e-9)); return [a + i * s for i in range(n + 1)]

def biss(f, a, b, k=44):
    while k > 0:
        m = (a + b) / 2
        if sign(f(a)) == sign(f(m)): a = m
        else: b = m
        k -= 1
    return (a + b) / 2

SP_C = P.sp_c; WF, WB, W2 = P.sp_w
def sp_rad(p):
    q = p - V(0, SP_C, 0); u = V(1, 1, 0) / math.sqrt(2)
    return q - np.dot(q, u) * u
def sp_rpot(p): return nrm(sp_rad(p))

# A: pocket / stage, centres on R75
def spA_cone(f):
    k = 10 / cos(10)
    g = lambda w: sp_rpot(V(w, (P.sp_Ro(w) + k) * cos(f), (P.sp_Ro(w) + k) * sin(f))) - 75
    w = biss(g, -30, 60); r = P.sp_Ro(w) + k; p = V(w, r * cos(f), r * sin(f))
    return [p, -V(sin(10), cos(10) * cos(f), cos(10) * sin(f)), -sp_rad(p) / sp_rpot(p)]
def spA_flanc(w, s):
    n = V(sin(10), cos(10) * cos(105), s * cos(10) * sin(105))
    z = lambda t: (P.sp_dflanc + 10 - n[0] * w - n[1] * t) / n[2]
    g = lambda t: sp_rpot(V(w, t, z(t))) - 75
    t0 = (P.sp_Ro(w) + 10 / cos(10)) * cos(105); t = biss(g, t0, t0 + 80); p = V(w, t, z(t))
    return [p, -n, -sp_rad(p) / sp_rpot(p)]
WA0 = spA_cone(105)[0][0]
WA = rng(math.ceil(WA0 + 0.5), 1, 44) + rng(44.5, 0.5, 50) + rng(50.25, 0.25, 64)
TA = [spA_flanc(w, -1) for w in reversed(WA)] + [spA_cone(255 - 2.5 * i) for i in range(61)] + [spA_flanc(w, 1) for w in WA]

# B: roof / stage, centres on R55
def spB(p):
    k = 10 / cos(15)
    g = lambda w: sp_rpot(V(w, P.sp_tr + (P.sp_Rto(w) + k) * cos(p), (P.sp_Rto(w) + k) * sin(p))) - 55
    w = biss(g, 15, 130); r = P.sp_Rto(w) + k; q = V(w, P.sp_tr + r * cos(p), r * sin(p))
    return [q, V(sin(15), -cos(15) * cos(p), -cos(15) * sin(p)), sp_rad(q) / sp_rpot(q)]
def spB_w(w, s):
    k = 10 / cos(15); r = P.sp_Rto(w) + k
    g = lambda p: sp_rpot(V(w, P.sp_tr + r * cos(p), r * sin(p))) - 55
    p = s * biss(g, 0, 15); q = V(w, P.sp_tr + r * cos(p), r * sin(p))
    return [q, V(sin(15), -cos(15) * cos(p), -cos(15) * sin(p)), sp_rad(q) / sp_rpot(q)]
WB_ = rng(40, 1, 47) + rng(47.5, 0.05, 51.5) + rng(52, 0.5, spB(6)[0][0] - 0.5)
TB = [spB_w(w, -1) for w in reversed(WB_)] + [spB(-6 + 0.25 * i) for i in range(49)] + [spB_w(w, 1) for w in WB_]

def sp_K(T, wp):
    out = []
    for S, d1, d2 in T:
        c = (wp - S[0]) / 12; th = acos(float(np.dot(d1, d2)))
        e = d2 - np.dot(d1, d2) * d1; e = e / nrm(e)
        f = lambda a: cos(a) * d1[0] + sin(a) * e[0] - c
        if sign(f(0)) != sign(f(th)):
            a = biss(f, 0, th); m = cos(a) * d1 + sin(a) * e
            out.append([S + 12 * m, -m])
    return out
nA, nB = len(WA), len(WB_)
KA = [sp_K(TA[:nA], WF - 2), sp_K(TA[len(TA) - nA:], WF - 2)]
KB = [sp_K(TB[:nB], WF + 2), sp_K(TB[len(TB) - nB:], WF + 2)]
def sp_Kt(K, dp): return [[k[0], np.array(dp, float), k[1]] for k in K]
Rk = P.sp_Rto(WF + 2) - 2 / cos(15)
PJ = asin(KB[1][-1][0][2] / Rk)
def sp_tourB(k):
    Se = k[0] + 12 * k[1]; m0 = -k[1]; d2 = sp_rad(Se) / sp_rpot(Se); rho = math.sqrt(1 - m0[0] ** 2)
    p0, p1 = atan2(m0[2], m0[1]), atan2(d2[2], d2[1]); n = math.ceil(abs(p1 - p0))
    out = []
    for i in range(1, n + 1):
        p = p0 + (p1 - p0) * i / n; m = V(m0[0], rho * cos(p), rho * sin(p))
        out.append([Se + 12 * m, V(-1, 0, 0), -m])
    return out
nj = math.ceil(PJ / 0.125)
chB = list(reversed(sp_tourB(KB[0][-1]))) + sp_Kt(list(reversed(KB[0])), [-1, 0, 0]) + \
      [[V(WF + 2, P.sp_tr + Rk * cos(p), Rk * sin(p)), V(-1, 0, 0), V(-sin(15), cos(15) * cos(p), cos(15) * sin(p))]
       for p in [-PJ + i * PJ / nj for i in range(1, nj * 2)]] + \
      sp_Kt(list(reversed(KB[1])), [-1, 0, 0]) + sp_tourB(KB[1][0])

def sp_dseg(p, a, b):
    u = b - a; k = max(0, min(1, np.dot(p - a, u) / np.dot(u, u))); return nrm(p - a - k * u)
epB = [q[0] for q in chB]
def sp_proche(c, T):
    D = [sp_dseg(c, T[i][0], T[i + 1][0]) for i in range(len(T) - 1)]; i = int(np.argmin(D))
    A = T[i][0]; u = T[i + 1][0] - A; k = max(0, min(1, np.dot(c - A, u) / np.dot(u, u)))
    d1 = T[i][1] + k * (T[i + 1][1] - T[i][1]); d2 = T[i][2] + k * (T[i + 1][2] - T[i][2])
    return [A + k * u, d1 / nrm(d1), d2 / nrm(d2)]
def sp_cote(p, L):
    D = [sp_dseg(p, L[i], L[i + 1]) for i in range(len(L) - 1)]; i = int(np.argmin(D))
    d = L[i + 1] - L[i]; v = p - L[i]; return d[1] * v[2] - d[2] * v[1]
def sp_chA(s):
    wp = WF - 2; n = V(sin(10), cos(10) * cos(105), s * cos(10) * sin(105))
    K0 = KA[1] if s > 0 else list(reversed(KA[0]))
    K = [k for k in K0 if sp_cote(k[0], epB) > 0]; tj = K[0][0][1]
    zf = lambda t: (P.sp_dflanc - 2 - n[0] * wp - n[1] * t) / n[2]
    TA_ = TA[len(TA) - nA:] if s > 0 else TA[:nA]
    def h(c):
        q = sp_proche(c, TA_); d1, d2 = q[1], q[2]; u = c - q[0]
        e = d2 - np.dot(d1, d2) * d1; e = e / nrm(e)
        return nrm(u) - 12 if atan2(np.dot(u, e), np.dot(u, d1)) <= acos(float(np.dot(d1, d2))) else 63 - sp_rpot(c)
    ne = len(epB)
    js = range(ne // 2, ne - 1) if s > 0 else range(math.ceil(ne / 2) - 1, 0, -1)
    J = [j for j in js if 43 < abs(epB[j][2]) < 53]
    R = []
    for j in J:
        C = epB[j]; T = epB[j + 1] - epB[j - 1]; e2a = np.cross(T, V(1, 0, 0))
        e2 = e2a / nrm(e2a) * sign(np.dot(e2a, sp_rad(C - V(4, 0, 0))))
        nn = lambda f: cos(f) * V(1, 0, 0) + sin(f) * e2
        g = lambda f: h(C - 4 * nn(f))
        F = [f for f in rng(0, 2.5, 80) if sign(g(f)) != sign(g(0))]
        if F:
            f = biss(g, F[0] - 2.5, F[0]); c = C - 4 * nn(f); q = sp_proche(c, TA_)
            d2 = (q[0] - c) / 12 if abs(nrm(c - q[0]) - 12) < 1e-6 else sp_rad(c) / sp_rpot(c)
            R.append([c, nn(f), d2, float(np.dot(np.cross(nn(f), d2), T))])
    return [[V(wp, t, zf(t)), V(1, 0, 0), n] for t in rng(tj - 4, 0.5, tj - 0.25)] + sp_Kt(K, [1, 0, 0]) + \
           [[r[0], r[1], r[2]] for r in R if sign(r[3]) == sign(R[0][3])]

def tri(t, r, h):
    """Section of the web of a ball of radius r (boule_roulante): corner, contacts at r + 0.01, then at r + h."""
    c, d1, d2 = t; s = d1 + d2
    return [c + r * s / (1 + np.dot(d1, d2)) + (0.1 + h) * s / nrm(s), c + (r + 0.01) * d1, c + (r + 0.01) * d2,
            c + (r + h) * d1, c + (r + h) * d2]

# sp_TB in path order (tour.scad lists its two arms backwards: two 32 mm jumps that boule_roulante
# steps over without harm, 0.03 mm deviation at most, but that a spline through the centres cannot follow)
TBo = TB[:nB][::-1] + TB[nB:len(TB) - nB] + TB[len(TB) - nB:][::-1]
