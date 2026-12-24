# Cover (v1 without its ears, wall raised by cover_rh): clips onto the dripper ring. Male bayonet with lugs
# overhanging below. Frame: Y axis, shoulder of the bayonet at y = -7.5.
from sc import *
import param as P
from pieces.commun import revolution_y, baionnette_m

def construire():
    pc = Piece("cover", "Couvercle", "#d3d3d3")
    revolution_y(pc, "Profil", P.cover_prof)
    baionnette_m(pc, "Baionnette", P.cover_ergots_m, P.cover_ergots_bas)
    return [pc]
