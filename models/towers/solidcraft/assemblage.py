# SolidCraft assembly of tower v2: sc/assemblage.sc, one linked component (component.insert_design) per part of sc/,
# one occurrence per copy, placed as in assemblage() of tour.scad (same matrices, read by param.py).
# Grounded: the batten, the two brackets and their screws. The tower (bottom stage and everything it carries) turns on the
# bottom bracket around its axis (Y): pivot Pivot_Tour, the rest of the tower is rigidly tied to it.
#   python3 solidcraft/assemblage.py              (after construire.py; BORNE_MAX, 8G by default)
#   python3 solidcraft/assemblage.py --controle   (also: tower turned by 60 deg, then pairwise intersections)
#   ETAGES=11 python3 solidcraft/assemblage.py    (height variant, after ETAGES=11 construire.py achats:
#                                                  sc/etages_11/assemblage.sc, batten of the variant, the rest from sc/)
import os, sys, json
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import param as P
from construire import cli, SORTIE, BASE, VARIANTE

def M(m): return [[float(v) for v in r] for r in m]
def T(x, y, z): return P.m_t([x, y, z])

# ---------- bill of materials: (name, part, placement, fixed to) ----------
L = []
def ajoute(nom, piece, plc, sur): L.append((nom, piece, M(plc), sur))

ajoute("Latte", "latte", P.m_t([0, 0, 0]), None)
ajoute("Patte_bas", "patte_bas", P.m_down, None)
ajoute("Patte_haut", "patte_haut", P.m_couronne, None)
z_vis = -P.bois_d + P.pat_platine[1] - 0.4 / 2       # 90 deg countersink of dia. 10.4 at the face, head dia. 10: 0.2 below
for patte, m, vis in (("Patte_bas", P.m_down, P.pb_vis), ("Patte_haut", P.m_couronne, P.ph_vis)):
    for i, v in enumerate(vis):
        ajoute("Vis_%s_%d" % (patte[6:], i + 1), "vis", m * T(v[0], v[1], z_vis), patte)
ajoute("Pot_du_bas", "down", P.m_down, None)
ajoute("Filtre", "mesh", P.m_mesh, "Pot_du_bas")
ajoute("Embase", "embase", P.m_emb, "Pot_du_bas")
ajoute("Tuyau", "tuyau", P.m_t([0, 0, 0]), "Embase")
for k in range(P.n_etages):
    ajoute("Etage_%d" % (k + 1), "stage", P.m_etage(k), "Pot_du_bas")
    for A in P.stage_poches:
        ajoute("Panier_%d_%d" % (k + 1, A), "panier", P.m_poche(k, A) * P.m_panier, "Etage_%d" % (k + 1))
        ajoute("Substrat_%d_%d" % (k + 1, A), "substrat", P.m_poche(k, A) * P.m_substrat, "Etage_%d" % (k + 1))
ajoute("Bouchon", "plug", P.m_plug, "Etage_2")
ajoute("Couronne", "couronne", P.m_couronne, "Etage_%d" % P.n_etages)
for k in range(6):
    ajoute("Goutteur_%d" % (k + 1), "goutteur", P.m_couronne * P.m_goutteur(k), "Couronne")
ajoute("Couvercle", "cover", P.m_cover, "Couronne")

PIVOT = ("Pot_du_bas", "Patte_bas", [0, 0, 0])        # moving, on, origin of the axis (Y)

LOURD = 50e6          # bytes: above this, component.insert_design rejects the design ("document too large")

def conception(piece):
    """Linked design for a part: sc/<piece>.sc, or, if too heavy (the stage and its 11 000 commands: 119 MB),
    sc/<piece>_corps.sc, made from its STEP (exact shapes without history; body moved to the root component,
    like the purchased parts of the v1 STEP), rebuilt when the STEP is newer."""
    if SORTIE != BASE and piece in VARIANTE:                     # height variant: its own batten, never the one in sc/
        if not os.path.exists(os.path.join(SORTIE, piece + ".sc")): raise RuntimeError("%s absente de %s : construire.py achats d'abord" % (piece, SORTIE))
        return os.path.join(SORTIE, piece + ".sc")
    sc, step = os.path.join(BASE, piece + ".sc"), os.path.join(BASE, piece + ".step")
    if os.path.getsize(sc) <= LOURD: return sc
    leger = os.path.join(BASE, piece + "_corps.sc")
    if not os.path.exists(leger) or os.path.getmtime(leger) < os.path.getmtime(step):
        r = json.load(open(os.path.join(BASE, piece + ".resultats.json"))); r = r if isinstance(r, list) else r.get("results", r)
        corps = [b["name"] for b in r[-1]["bodies"]]
        cli([{"command": "file.insert_step", "params": {"path": step, "name": "Import", "flatten": True}},
             {"command": "component.move_bodies", "params": {"component": 0, "bodies": corps, "from_path": [2]}},
             {"command": "inspect.measure", "params": {}}],
            os.path.join(BASE, piece + "_corps.json"), os.path.join(BASE, piece + "_corps.resultats.json"), "--save", leger)
    return leger

def commandes():
    """Occurrence of each link: component named after the part, "<piece>:<k>" for its k-th copy."""
    cmds, occ, vus = [], {}, {}
    for nom, piece, plc, sur in L:
        k = vus[piece] = vus.get(piece, 0) + 1
        p = {"path": conception(piece)}
        if k == 1: p["name"] = piece
        else: p["reuse"] = True
        cmds.append({"command": "component.insert_design", "params": p})
        occ[nom] = "%s:%d" % (piece, k)
        cmds.append({"command": "occurrence.move", "params": {"occurrence": occ[nom], "move_grounded": True,
                     "to_matrix": [plc[i][j] for i in range(3) for j in range(4)]}})
    mobile = PIVOT[0]
    for nom, piece, plc, sur in L:
        g = sur is None and nom != mobile
        if sur is not None:
            cmds.append({"command": "joint.as_built", "params": {"type": "rigid", "a": occ[sur], "b": occ[nom], "name": "Fixe_" + nom, "quiet": True}})
        cmds.append({"command": "occurrence.ground", "params": {"occurrence": occ[nom], "grounded": g}})
    cmds.append({"command": "joint.as_built", "params": {"type": "revolute", "a": occ[PIVOT[1]], "b": occ[mobile], "name": "Pivot_Tour",
                 "quiet": True, "at": {"frame": {"origin": PIVOT[2], "z": [0, 1, 0]}}}})
    cmds.append({"command": "joint.list", "params": {}})
    cmds.append({"command": "inspect.measure", "params": {}})
    return cmds, occ

def resume(res, cmds):
    jl = res[-2]; mes = res[-1]
    print("%d occurrences, %d corps, volume total %.0f mm3" % (len(L), len(mes["bodies"]), sum(b["volume_mm3"] for b in mes["bodies"])))
    ddl = {}
    for d in jl.get("dof", []): ddl[d["dof"]] = ddl.get(d["dof"], 0) + 1
    print("liaisons %d ; occurrences par degres de liberte %s ; conflits %s ; flottants %s"
          % (len(jl.get("joints", [])), ddl, jl.get("conflicts"), jl.get("floating")))
    for c, r in zip(cmds, res):
        if c["command"] in ("joint.as_built", "occurrence.ground") and (r.get("errors") or r.get("conflicts")):
            print("  %s %s : %s %s" % (c["command"], c["params"].get("name") or c["params"].get("occurrence"), r.get("errors"), r.get("conflicts")))

def controle(occ):
    """On the saved copy, nothing is saved: tower turned by 60 deg (everything tied to the bottom stage
    turns, batten, brackets and screws do not move), then pairwise intersections of all bodies, tower back at 0."""
    cmds = [{"command": "inspect.measure", "params": {}},
            {"command": "joint.drive", "params": {"joint": "Pivot_Tour", "value": 60}},
            {"command": "inspect.measure", "params": {}},
            {"command": "joint.drive", "params": {"joint": "Pivot_Tour", "value": 0}},
            {"command": "inspect.interference", "params": {"budget_s": 7200}}]
    res = cli(cmds, os.path.join(SORTIE, "assemblage.controle.json"), os.path.join(SORTIE, "assemblage.controle.resultats.json"),
              "--in", os.path.join(SORTIE, "assemblage.sc"))
    print("tour a 60 deg : %s" % res[1].get("values"))
    avant = {b["name"]: b for b in res[0]["bodies"]}; apres = {b["name"]: b for b in res[2]["bodies"]}
    bouge = sorted(k for k in avant if max(abs(avant[k]["bbox"][m][i] - apres[k]["bbox"][m][i]) for m in ("min", "max") for i in range(3)) > 1e-6)
    print("corps deplaces (boite changee) : %d sur %d ; immobiles : %s" % (len(bouge), len(avant), sorted(set(avant) - set(bouge))))
    it = res[4]
    print("intersections : %d corps, %d paires a boites communes, %d en recouvrement, %d non verifiees%s"
          % (it.get("checked", 0), it.get("pairs_candidate", 0), len(it["interferences"]), len(it["unchecked"]), " (tronque)" if it.get("truncated") else ""))
    for x in sorted(it["interferences"], key=lambda x: -x.get("volume_mm3", 0)):
        pa = "/".join(x.get("a_part", {}).get("path", [])); pb = "/".join(x.get("b_part", {}).get("path", []))
        print("  %10.3f mm3  %s (%s) / %s (%s)" % (x.get("volume_mm3", float("nan")), x["a"], pa, x["b"], pb))
    for x in it["unchecked"]: print("  non verifiee : %s / %s : %s" % (x["a"], x["b"], x["reason"]))

if __name__ == "__main__":
    cmds, occ = commandes()
    res = cli(cmds, os.path.join(SORTIE, "assemblage.json"), os.path.join(SORTIE, "assemblage.resultats.json"),
              "--save", os.path.join(SORTIE, "assemblage.sc"))
    resume(res, cmds)
    if "--controle" in sys.argv: controle(occ)
