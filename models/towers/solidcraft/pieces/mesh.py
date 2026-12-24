# Filter ("mesh"): foam disc dia. 125 x 20, dia. 23 hole in the centre. Frame: Y axis, middle of the thickness at y = 0.
from sc import *
import param as P
from pieces.commun import revolution_y

def construire():
    pc = Piece("mesh", "Filtre", "#c3b091")
    h = P.mesh_h / 2
    revolution_y(pc, "Disque", [(P.mesh_trou, -h), (P.mesh_r, -h), (P.mesh_r, h), (P.mesh_trou, h)])
    return [pc]
