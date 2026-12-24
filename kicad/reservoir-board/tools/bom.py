# JLC BOM of the reservoir board v2: check and stock survey.
#   python3 outils/bom.py [cartes]       (after travail/bom-jlc.csv is exported from the schematic)
# Rejects any line without an LCSC part number, then queries JLC for each part: Basic or Extended, stock, unit
# price. Writes travail/bom.html (table published with the schematic). Stock changes: run again before any order.
# JLCPCB site search API (the one behind its "Parts" page), undocumented: if it changes, only this survey breaks.
import csv, html, json, os, re, sys, time, urllib.request

ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(ICI, "travail")
CARTES = int(sys.argv[1]) if len(sys.argv) > 1 else 5
API = "https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList"

lignes = list(csv.DictReader(open(os.path.join(T, "bom-jlc.csv"), encoding="utf-8")))
sans = [l["Designator"] for l in lignes if not l["LCSC Part #"].strip()]
if sans:
    sys.exit(f"Sans reference LCSC : {', '.join(sans)}")


def jlc(code):
    corps = json.dumps({"keyword": code, "currentPage": 1, "pageSize": 10, "searchSource": "search"}).encode()
    req = urllib.request.Request(API, corps, {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    liste = json.load(urllib.request.urlopen(req, timeout=30))["data"]["componentPageInfo"]["list"] or []
    return next((c for c in liste if c["componentCode"] == code), None)


rangs, manque, total = [], [], {"Basic": 0.0, "Preferred": 0.0, "Extended": 0.0}
for l in lignes:
    code, qte = l["LCSC Part #"], int(l["Qty"])
    c = jlc(code)
    time.sleep(0.3)
    if c is None:
        manque.append(f"{code} introuvable")
        rangs.append((l, "?", 0, 0.0, ""))
        continue
    # Preferred Extended: no loading fee in Economic assembly (JLC FAQ), same as a Basic part
    genre = "Basic" if c["componentLibraryType"] == "base" else "Preferred" if c.get("preferredComponentFlag") else "Extended"
    prix = c["componentPrices"][0]["productPrice"] if c.get("componentPrices") else 0.0
    stock = c.get("stockCount") or 0
    if stock < qte * CARTES:
        manque.append(f"{code} ({l['Designator']}) : stock {stock} pour {qte * CARTES}")
    total[genre] += prix * qte
    rangs.append((l, genre, stock, prix, c.get("componentModelEn", "")))

nb = {g: sum(1 for r in rangs if r[1] == g) for g in ("Basic", "Preferred", "Extended")}
resume = (f"{len(rangs)} references ({nb['Basic']} Basic, {nb['Preferred']} Preferred, {nb['Extended']} Extended), "
          f"{sum(int(l['Qty']) for l in lignes)} composants par carte ; pieces : {total['Basic'] + total['Preferred']:.2f} $ "
          f"Basic et Preferred + {total['Extended']:.2f} $ Extended par carte, frais Extended {3.07 * nb['Extended']:.0f} $ par "
          f"commande (Economic, 3.07 $ par reference Extended ; Basic et Preferred sans frais)")
print(resume)
for m in manque:
    print("MANQUE", m)

tr = "".join(
    f"<tr class='{g.lower()}'><td>{html.escape(re.sub(r',(?=\D)', ', ', l['Comment']))}</td><td>{g}</td><td>{l['Qty']}</td>"
    f"<td>{l['LCSC Part #']}</td><td class='rep'>{html.escape(l['Designator'].replace(',', ', '))}</td>"
    f"<td>{html.escape(mpn)}</td><td>{stock}</td><td>{prix:.3f}</td></tr>"
    for l, g, stock, prix, mpn in sorted(rangs, key=lambda r: (r[1], r[0]["Designator"])))
with open(os.path.join(T, "bom.html"), "w", encoding="utf-8") as f:
    f.write(f"<p class='resume'>{html.escape(resume)} · releve du {time.strftime('%d/%m/%Y')}, pour {CARTES} cartes"
            + "".join(f"<br><b>Manque : {html.escape(m)}</b>" for m in manque) + "</p>"
            "<table><tr><th>Valeur</th><th>Type</th><th>Qté</th><th>LCSC</th><th>Repères</th><th>Référence</th>"
            f"<th>Stock</th><th>$ / u</th></tr>{tr}</table>")
sys.exit(1 if manque else 0)
