# Counter-test of the fitting sweep (90 x 50 board): body WITHOUT the cutout chamfers, built separately in
# travail/contre_essai/; body / glisse must show INTERFERENCE there (the diagonal fitting works only thanks to them).
#   borne python3 -I solidcraft/contre_essai.py     from boite-niveau-v2/  -> travail/contre_essai/resultat.txt (16 min)
import os, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path[:0] = ["solidcraft", "../tools/solidcraft", "../tools"]
import sc, construction
orig = sc.Piece.cavite
sc.Piece.cavite = lambda self, sk, *a, nom="Cavite", **k: nom if nom.startswith("Chanfrein_") else orig(self, sk, *a, nom=nom, **k)
from pieces import corps
D = "travail/contre_essai"
pc = corps.construire()[0]; pc.qualite = "fine"                 # finest: hours of computing (engraved names)
construction.executer(pc, D + "/sc", D, [])
src = open("solidcraft/controles.py").read()
exec(compile(src[:src.index("t0 = time.time()")], "controles.py", "exec"))
J.journal(D + "/resultat.txt")
M = J.charge("corps_sans_chanfrein", D + "/corps.stl")
J.log(J.resume(M))
J.log("corps sans chanfrein / glisse : %s" % J.groupe(M, glisse()))
