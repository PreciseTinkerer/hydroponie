# Purchased components of the boxes (3D view parts, never printed), drawn in their local frame like the
# OpenSCAD modules c6318_modele, mini_modele_local, jack and xiao_carte (identical in the pump v2,
# level v1 and valve boxes). Each function returns a Piece placed in the box by its frame R.
import math
from sc import *

def c6318(P, R, nom="carte", titre="Carte_6318", pc=None, s=""):
    """Adafruit 6318 board, simplified model to the dimensions of the Adafruit STEP: PCB with R2.54 rounded corners and its
    4 holes, terminal blocks, STEMMA QT, MCP23017, terminal block pins under the PCB, capacitor. R: c6318_frame.
    pc: existing part where the board becomes one more body, named titre (feature names suffixed with s)."""
    t = P.c6318_t
    pc = pc or Piece(nom, titre, "#2E8B57", qualite="standard")
    e = pc.esquisse("Circuit" + s, R.plan())
    e.arrondi([(0, 0), (t[0], 0), (t[0], t[1]), (0, t[1])], 2.54)
    if pc.premiere: pc.protrusion(e.finir(), t[2], nom="Circuit" + s)
    else: pc.a_part(e.finir(), t[2], titre); pc.cible = titre
    e = pc.esquisse("Trous" + s, R.plan((0, 0, -1)))
    for u, v in P.c6318_trous: e.cercle((u, v), P.c6318_trou_d/2)
    pc.cavite(e.finir(), t[2] + 2, inverse=True, nom="Trous" + s)
    hauteurs = {}
    for b in P.c6318_blocs: hauteurs.setdefault((b[2], b[5]), []).append(b)
    for k, ((z0, z1), blocs) in enumerate(sorted(hauteurs.items())):
        e = pc.esquisse("Blocs%d%s" % (k + 1, s), R.plan((0, 0, z0)))
        for b in blocs: e.rect(b[0], b[1], b[3], b[4])
        pc.protrusion(e.finir(), z1 - z0, nom="Blocs%d%s" % (k + 1, s))
    e = pc.esquisse("Condensateur" + s, R.plan((0, 0, t[2])))
    e.cercle((12.185, 8.255), 5.33/2)
    pc.protrusion(e.finir(), 6.69 - t[2], nom="Condensateur" + s)
    pc.cible = None
    return pc

def mini560(P, R, nom="mini", titre="MINI560"):
    """MINI560 PRO resting on its rails: PCB at measured dimensions, indicative inductor and regulator. R: mini_frame."""
    pc = Piece(nom, titre, "#3A6FB0", qualite="standard")
    mt = P.mini_t; w = P.mini_rail
    for n, (u0, v0, w0, du, dv, dw) in enumerate(((0, 0, w, mt[0], mt[1], mt[2]),
                                                  (mt[0]/2 - 5.5, mt[1]/2 - 5.5, w + mt[2], 11, 11, 3.8),
                                                  (mt[0]/2 + 7, mt[1]/2 - 1.5, w + mt[2], 3, 3, 1))):
        nm = ("Circuit", "Bobine", "Regulateur")[n]
        e = pc.esquisse(nm, R.plan((0, 0, w0)))
        e.rect(u0, v0, u0 + du, v0 + dv)
        pc.protrusion(e.finir(), dw, nom=nm)
    return pc

def jack(P, R, nom="jack", titre="Jack_DC022B"):
    """DC-022B jack: flange outside, barrel through the wall, rear body, socket and pin, nut inside, 3 solder lugs.
    R: local z axis pointing inward, z = 0 on the outer face of the wall (the translate/rotate of jack())."""
    pc = Piece(nom, titre, "#2B2B2B", qualite="standard")
    col, fil, dos, ecrou, cosse = P.jack_col, P.jack_fil, P.jack_dos, P.jack_ecrou, P.jack_cosse
    for nm, z0, d, h in (("Collerette", -col[1], col[0], col[1]), ("Fut", 0, fil[0], fil[1]), ("Corps", fil[1], dos[0], dos[1])):
        e = pc.esquisse(nm, R.plan((0, 0, z0))); e.cercle((0, 0), d/2)
        pc.protrusion(e.finir(), h, nom=nm)
    e = pc.esquisse("Douille", R.plan((0, 0, -col[1] - 1))); e.cercle((0, 0), 5.5/2)
    pc.cavite(e.finir(), col[1] + fil[1], inverse=True, nom="Douille")
    e = pc.esquisse("Broche", R.plan((0, 0, -col[1]))); e.cercle((0, 0), 2.1/2)
    pc.protrusion(e.finir(), col[1] + fil[1] - 1, nom="Broche")
    r = ecrou[0]/math.cos(math.radians(30))/2                   # cylinder(d = ecrou/cos 30, $fn = 6): vertices on x
    e = pc.esquisse("Ecrou", R.plan((0, 0, P.t_par)))
    e.polygone([(r * math.cos(math.radians(60 * k)), r * math.sin(math.radians(60 * k))) for k in range(6)])
    pc.protrusion(e.finir(), ecrou[1], nom="Ecrou")
    e = pc.esquisse("Cosses", R.plan((0, 0, fil[1] + dos[1])))
    for a in (0, 120, 240):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        coin = [(2.5, -cosse[1]/2), (2.5 + cosse[0], -cosse[1]/2), (2.5 + cosse[0], cosse[1]/2), (2.5, cosse[1]/2)]
        e.polygone([(x * c - y * s, x * s + y * c) for x, y in coin])
    pc.protrusion(e.finir(), cosse[2], nom="Cosses")
    return pc

def xiao_carte(P, R):
    """3MF matrix that places ref/xiao.3mf (XIAO mesh, frame of the measuring box STEP) in the box:
    OpenSCAD xiao_carte, multmatrix([[0, 0, -1, 23], [-1, 0, 0, -49.5], [0, 1, 0, xiao_bed + 5.86]]) in R."""
    return Repere(R.p(23, -49.5, P.xiao_bed + 5.86), R.d((0, -1, 0)), R.d((0, 0, 1)), R.d((-1, 0, 0))).matrice()
