# Builds the SolidCraft parts of the level box v2: for each part, the command script sc/<part>.json,
# the part sc/<part>.sc, its STEP sc/<part>.step, its 3MF ../travail/solidcraft/<part>.3mf (3D view) and its check
# mesh ../travail/solidcraft/sc/<part>.stl. Shared tools: ../../tools/solidcraft (sc.py, construction.py).
#   python3 solidcraft/construire.py [part...]          (no argument: all, in PIECES order; under borne, 8G)
import os, sys, importlib

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI); sys.path.insert(1, os.path.join(ICI, "..", "..", "tools", "solidcraft"))
import construction                                           # ../../tools/solidcraft/construction.py
SORTIE = os.path.join(ICI, "sc")                              # not under version control
TRAVAIL = os.path.join(ICI, "..", "travail", "solidcraft")
PIECES = ["corps", "couvercle", "achats"]

if __name__ == "__main__":
    for nom in sys.argv[1:] or PIECES:
        for piece in importlib.import_module("pieces." + nom).construire():
            construction.executer(piece, SORTIE, os.path.join(TRAVAIL, "sc"), [os.path.join(TRAVAIL, piece.nom + ".3mf")])
