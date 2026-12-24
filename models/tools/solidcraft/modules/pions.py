# Pin standoffs under a drilled board (OpenSCAD pion_plot, type "cotes" (ribbed) or "lisse" (smooth)): standoff from the bottom up
# to under the board, pin in the hole with its tip chamfered at 45 deg, and for "cotes" 3 ribs that grip the board by serrage
# per rib, sloped entry. Adafruit 6318 boards (c6318.py: pump v2 and valve boxes) and i4 InterLink (measuring
# box). Board frame (R): u, v in its plane (holes at (u, v)), w = 0 under the PCB, toward its back.
import math
from sc import *

NOMS_6318 = ("Plots_6318", "Pions_6318", "Pointes_pions", "Cotes_pions", "Entrees_cotes")

def plots(pc, R, trous, trou_d, ep, plot_h, plot_d, serrage, sail, noms, cotes=True, s=""):
    """trous [(u, v)]; ep: board thickness; sail: pin above its back; names of the 5 features."""
    zt = ep + sail                                              # pin tip
    dp = trou_d - (0.3 if cotes else 0.2)
    rc = trou_d/2 + serrage - 0.3                               # rib axis
    pos = [(u + rc * math.cos(math.radians(a)), v + rc * math.sin(math.radians(a))) for u, v in trous for a in (0, 120, 240)]
    etapes = [(noms[0], -plot_h, trous, plot_d/2, plot_h, None), (noms[1], 0, trous, dp/2, zt - 0.6, None),
              (noms[2], zt - 0.6, trous, dp/2, 0.6, -45)]
    if cotes: etapes += [(noms[3], 0, pos, 0.3, ep, None), (noms[4], ep, pos, 0.3, 0.6, -math.degrees(math.atan(0.25 / 0.6)))]
    for nom, w0, pts, r, h, dep in etapes:
        e = pc.esquisse(nom + s, R.plan((0, 0, w0)))
        for c in pts: e.cercle(c, r)
        pc.protrusion(e.finir(), h, depouille=dep, nom=nom + s)
