# Compares the connections of two KiCad netlists (kicad-cli sch export netlist): same pin, same net, same name.
#   python3 outils/connexions.py avant.net apres.net
# Used to redraw the schematic without changing the circuit: no difference = the routed board stays valid.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kpcb import sexpr, champ


def broches(chemin):
    arbre = sexpr(open(chemin, encoding="utf-8").read())
    out = {}
    for n in champ(arbre, "nets")[1:]:
        nom = champ(n, "name")[1]
        for nd in n[1:]:
            if isinstance(nd, list) and nd[0] == "node":
                out[(champ(nd, "ref")[1], champ(nd, "pin")[1])] = nom
    return out


a, b = broches(sys.argv[1]), broches(sys.argv[2])
diff = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
for ref, pin in diff:
    print(f"{ref}.{pin} : {a.get((ref, pin), '-')} -> {b.get((ref, pin), '-')}")
print(f"{len(a)} broches avant, {len(b)} apres, {len(diff)} difference(s)")
sys.exit(1 if diff else 0)
