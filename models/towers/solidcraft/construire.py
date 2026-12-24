# Builds the SolidCraft parts of tower v2: for each part, the command script sc/<piece>.json, the part
# sc/<piece>.sc, its STEP sc/<piece>.step and its check mesh travail/solidcraft/sc/<piece>.stl.
#   python3 solidcraft/construire.py [piece...]          (no argument: all, in the order of PIECES)
# Each part is built by `solidcraft-cli run` under borne (BORNE_MAX, 8G by default), in two passes (exact
# dimensions, see cotes_exactes). Checks: every sketch at 0 degrees of freedom, the expected bodies (titre, autres_corps), closed.
# Taken from the SolidCraft rebuild of the Trommel (branch trommel-alimentation), with sc.py; param.py reads tour.scad.
import os, sys, json, math, time, subprocess, importlib

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
SORTIE = os.path.join(ICI, "sc")                                          # not versioned
STL = os.path.join(ICI, "..", "travail", "solidcraft", "sc")             # check meshes
PIECES = ["mesh", "cover", "embase", "down", "plug", "patte_bas", "patte_haut", "couronne", "goutteur", "stage", "achats"]
# Height variant (ETAGES=<n>, see param.py): only the parts that depend on the number of stages are rebuilt,
# in sc/etages_<n>/ (and travail/solidcraft/sc/etages_<n>/); the others stay those of sc/.
#   ETAGES=11 python3 solidcraft/construire.py achats      (the batten alone)
BASE = SORTIE
VARIANTE = ["latte"]
if os.environ.get("ETAGES"):
    SORTIE = os.path.join(SORTIE, "etages_" + os.environ["ETAGES"]); STL = os.path.join(STL, "etages_" + os.environ["ETAGES"])

def cli(cmds, js, res, *opts):
    json.dump({"commands": cmds}, open(js, "w"), indent=1, ensure_ascii=False)
    env = dict(os.environ); env.setdefault("BORNE_MAX", "8G")
    r = subprocess.run(["borne", "solidcraft-cli", "run", js, "--results", "--json-out", res] + list(opts), env=env, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("%s : solidcraft-cli en echec (code %d)\n%s" % (js, r.returncode, (r.stderr or r.stdout)[-4000:]))
    out = json.load(open(res))
    return out if isinstance(out, list) else out.get("results", out)

def cotes_exactes(piece, cmds, ctl):
    """sketch.auto_constrain rounds the values of its dimensions to 6 decimals (2.828427 for 2*sqrt(2)): after solving,
    the points are ~1e-7 from their place, enough for a profile to cross to the other side of its revolve axis or
    for a junction of two features to be no longer exact (SMLib: "curves are within tolerance but no nearest point
    was found"). First pass (sketches only): auto_constrain as is, then sketch.inspect, which tells which dimensions it
    chose. Second pass: auto_constrain without dimensions (same coincidences, horizontals, verticals, tangencies),
    then these same dimensions, with their exact value computed on the drawn geometry (points snapped to the nearest
    exact point: within 0.01, no other within 0.05). Returns the commands of the second pass."""
    sonde, ou = [], []
    for c, k in zip(cmds, ctl):
        if not c["command"].startswith("sketch."): continue
        sonde.append(c)
        if isinstance(k, tuple) and not k[1].texte_:
            sonde.append({"command": "sketch.inspect", "params": {}}); ou.append((len(sonde) - 1, k[1]))
    res = cli(sonde, os.path.join(SORTIE, piece.nom + ".sonde.json"), os.path.join(SORTIE, piece.nom + ".sonde.resultats.json"))
    cotes = {}
    for i, esq in ou:
        ins = res[i]; pts = {p["id"]: p["at"] for p in ins["points"]}; courbes = ins["curves"]; lp = ins["points"]
        def exact(at):
            dd = sorted((math.hypot(at[0] - p[0], at[1] - p[1]), p) for p in esq.pts)
            d, q = dd[0]; autre = next((x for x, p in dd if math.hypot(p[0] - q[0], p[1] - q[1]) > 1e-9), 1e9)
            if d > 1e-2 or autre < 0.05:
                raise RuntimeError("%s : point %s sans equivalent exact sur (%.2e, autre a %.2e)" % (esq.nom, at, d, autre))
            return q
        dims = []
        for k in ins["constraints"]:
            if "param" not in k: continue
            t = k["type"]
            if t == "length":
                cb = courbes[k["l"]]
                if cb["type"] != "line": raise RuntimeError("%s : longueur d'une courbe %s" % (esq.nom, cb["type"]))
                a, b = exact(pts[cb["start"]]), exact(pts[cb["end"]])
                dims.append({"entities": [cb["id"]], "value": math.hypot(b[0] - a[0], b[1] - a[1])})
            elif t in ("radius", "diameter"):
                cb = courbes[k["c"]]; r = esq.rayons[cb["id"]]
                dims.append({"entities": [cb["id"]], "type": t, "value": r if t == "radius" else 2 * r})
            elif t in ("distance_x", "distance_y"):
                p, q = lp[k["p"]], lp[k["q"]]; a, b = exact(p["at"]), exact(q["at"]); j = 0 if t == "distance_x" else 1
                if abs(b[j] - a[j]) < 1e-9:           # zero distance: degenerate dimension for the solver, plumb or level
                    dims.append(("sketch.constraint.horizontal_vertical", {"points": [p["id"], q["id"]], "mode": "vertical" if j == 0 else "horizontal"}))
                else:
                    dims.append({"entities": [p["id"], q["id"]], "type": "horizontal" if j == 0 else "vertical", "value": abs(b[j] - a[j])})
            else:
                raise RuntimeError("%s : cote de type %s non prise en charge : %s" % (esq.nom, t, k))
        cotes[id(esq)] = dims
    out, octl = [], []
    for c, k in zip(cmds, ctl):
        if isinstance(k, tuple) and id(k[1]) in cotes:
            out.append({"command": c["command"], "params": dict(c["params"], dimensions=False)}); octl.append(None)
            for d in cotes[id(k[1])]:
                c2, d = d if isinstance(d, tuple) else ("sketch.dimension", d)
                out.append({"command": c2, "params": d}); octl.append(None)
        else:
            out.append(c); octl.append(k)
    return out, octl

def executer(piece):
    cmds, ctl = piece.script()
    os.makedirs(SORTIE, exist_ok=True); os.makedirs(STL, exist_ok=True)
    cmds, ctl = cotes_exactes(piece, cmds, ctl)
    t = time.time()
    resultats = cli(cmds, os.path.join(SORTIE, piece.nom + ".json"), os.path.join(SORTIE, piece.nom + ".resultats.json"),
                    "--quality", piece.qualite, "--save", os.path.join(SORTIE, piece.nom + ".sc"),
                    "--out", os.path.join(SORTIE, piece.nom + ".step"), "--out", os.path.join(STL, piece.nom + ".stl"))
    mesure = None
    for i, (c, k) in enumerate(zip(cmds, ctl)):
        rr = resultats[i] if i < len(resultats) else None
        if isinstance(k, tuple) and (rr is None or rr.get("dof") != 0):
            raise RuntimeError("%s : esquisse %d non entierement contrainte : %s" % (piece.nom, i, rr))
        if k == "esquisse" and (rr is None or rr.get("status") != "solved" or rr.get("dof") != 0 or not rr.get("profiles", 1)):
            raise RuntimeError("%s : esquisse %d : %s" % (piece.nom, i, rr))
        if k == "chemin" and (rr is None or rr.get("status") != "solved" or rr.get("dof") != 0):
            raise RuntimeError("%s : esquisse %d : %s" % (piece.nom, i, rr))
        if k == "fonction" and rr and rr.get("warning"):
            print("  avertissement %s : %s" % (c["params"].get("name"), rr["warning"]))
        if k == "mesure": mesure = rr
    corps = mesure["bodies"]; attendus = [piece.titre] + piece.autres_corps
    if sorted(b["name"] for b in corps) != sorted(attendus) or not all(b["closed"] for b in corps):
        raise RuntimeError("%s : corps %s (attendus, fermes : %s)" % (piece.nom, [(b["name"], b["closed"]) for b in corps], attendus))
    for b in sorted(corps, key=lambda b: attendus.index(b["name"])):
        print("%-16s volume %12.2f mm3   boite %s .. %s   %d faces   %.1f s%s" % (
            piece.nom, b["volume_mm3"], [round(v, 3) for v in b["bbox"]["min"]], [round(v, 3) for v in b["bbox"]["max"]],
            b["faces"], time.time() - t, "" if b["name"] == piece.titre else "   (" + b["name"] + ")"), flush=True)
    return corps

if __name__ == "__main__":
    for nom in sys.argv[1:] or PIECES:
        m = importlib.import_module("pieces." + nom)
        for piece in m.construire():
            if BASE == SORTIE or piece.nom in VARIANTE: executer(piece)
