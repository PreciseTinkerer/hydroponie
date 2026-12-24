# Snap-fit cradle of the MINI560 PRO (OpenSCAD mini_berceau_local, identical in the pump v2, level v1
# and valve boxes): the shared cradle (berceau.py) at the MINI560 dimensions. Cradle frame (mini_frame): u along the
# PCB, v across, w from the top of the bottom. Parameters P: mini_t, mini_rail, mini_jeu, mini_paroi, mini_levre.
from modules.berceau import berceau as _berceau

def berceau(pc, P, R, s=""):
    """Rails under the PCB, two lipped walls (45 deg entry), end stops; short sides open (wires)."""
    mt = P.mini_t
    _berceau(pc, R, "MINI560", mt, P.mini_rail, (4, mt[0] - 4, 2.5), P.mini_jeu, P.mini_paroi, P.mini_levre,
             [(3, mt[0] - 3)], 4, s)
