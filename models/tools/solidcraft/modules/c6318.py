# Ribbed pin standoffs of the Adafruit 6318 board (OpenSCAD c6318_plots_local, c6318_pion and pion_bout, identical in
# the pump v2 and valve boxes): module pions.py. Board frame (c6318_frame, the one of the Adafruit STEP):
# u lengthwise, v across, w = 0 under the PCB. Parameters P: c6318_t, c6318_trous, c6318_trou_d, plot_h, plot_d,
# pion_serrage, pion_sail.
from modules import pions

def plots(pc, P, R, s=""):
    """Standoffs on the bottom, pins in the holes (tip chamfered at 45 deg) and their 3 ribs that grip by pion_serrage."""
    pions.plots(pc, R, P.c6318_trous, P.c6318_trou_d, P.c6318_t[2], P.plot_h, P.plot_d, P.pion_serrage, P.pion_sail,
                pions.NOMS_6318, s=s)
