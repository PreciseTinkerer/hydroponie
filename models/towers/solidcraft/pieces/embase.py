# Outlet base (v2): clipped under the bottom stage, 45 deg funnel and dia. 50 male spigot. Frame: Y axis, top at y = 0.
from sc import *
import param as P
from pieces.commun import revolution_y, ergot_f

def construire():
    pc = Piece("embase", "Embase", "#708090")
    revolution_y(pc, "Paroi", P.emb_section)
    ergot_f(pc, "Baionnette", P.emb_ergots_f)
    return [pc]
