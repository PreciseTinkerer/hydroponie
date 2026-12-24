# Command-line build of the SolidCraft parts, shared by the reworks (rework of the original Trommel, which also uses it
# since 19/11/2026): the construire.py of a rework describes its parts with
# sc.py and calls executer(piece, sortie, stl) for each one.
# Each part is built by `solidcraft-cli run` under borne (BORNE_MAX, 8G by default), in two passes (exact
# dimensions, see cotes_exactes). Checks: every sketch at 0 degrees of freedom, the expected bodies (titre, autres_corps), closed.
import os, json, math, time, subprocess

def cli(cmds, js, res, *opts):
    """One run of solidcraft-cli run under borne (BORNE_MAX, 8G by default): results of each command."""
    json.dump({"commands": cmds}, open(js, "w"), indent=1, ensure_ascii=False)
    env = dict(os.environ); env.setdefault("BORNE_MAX", "8G")
    r = subprocess.run(["borne", "solidcraft-cli", "run", js, "--results", "--json-out", res] + list(opts), env=env, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("%s : solidcraft-cli en echec (code %d)\n%s" % (js, r.returncode, (r.stderr or r.stdout)[-4000:]))
    out = json.load(open(res))
    return out if isinstance(out, list) else out.get("results", out)

def cotes_exactes(piece, cmds, ctl, sortie):
    """sketch.auto_constrain rounds the values of its dimensions to 6 decimals (2.828427 for 2 sqrt 2): after solving,
    the points are ~1e-7 off their place, enough for a profile to cross to the other side of its revolution axis or
    for a join of two features to no longer be exact (SMLib: "curves are within tolerance but no nearest point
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
    res = cli(sonde, os.path.join(sortie, piece.nom + ".sonde.json"), os.path.join(sortie, piece.nom + ".sonde.resultats.json"))
    cotes = {}
    for i, esq in ou:
        ins = res[i]; pts = {p["id"]: p["at"] for p in ins["points"]}; courbes = ins["curves"]; lp = ins["points"]
        def exact(at):
            dd = sorted(((math.hypot(at[0] - p[0], at[1] - p[1]), p) for p in esq.pts), key=lambda t: t[0])   # points as lists or tuples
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
                if abs(b[j] - a[j]) < 1e-9:           # zero distance: degenerate dimension for the solver, vertical or horizontal instead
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

def executer(piece, sortie, stl, sorties=()):
    """Builds the part: sortie/<part>.json (commands), .sc, .step, and stl/<part>.stl (check mesh,
    quality piece.qualite). sorties: extra files (--out), for example a 3MF. Returns the measured bodies."""
    cmds, ctl = piece.script()
    os.makedirs(sortie, exist_ok=True); os.makedirs(stl, exist_ok=True)
    cmds, ctl = cotes_exactes(piece, cmds, ctl, sortie)
    t = time.time()
    opts = ["--quality", piece.qualite, "--save", os.path.join(sortie, piece.nom + ".sc"),
            "--out", os.path.join(sortie, piece.nom + ".step"), "--out", os.path.join(stl, piece.nom + ".stl")]
    for f in sorties: opts += ["--out", f]
    resultats = cli(cmds, os.path.join(sortie, piece.nom + ".json"), os.path.join(sortie, piece.nom + ".resultats.json"), *opts)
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
