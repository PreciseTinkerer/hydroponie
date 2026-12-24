# Engraved text like OpenSCAD text() (2021.01 or recent), without OpenSCAD: layout redone with fontTools,
# letters written one by one by SolidCraft (Esquisse.texte) at the position and size of the OpenSCAD ones.
#   from gravure import encres, mesurer, graver
#   m = mesurer(["Micro", "Grow"], police)                 # one solidcraft-cli run for all the letters
#   graver(e, "Micro", 5, police, m, halign="center", valign="center")
#
# Layout of src/FreetypeRenderer.cc (2021.01), read in the source on 19/11/2026:
#  - FT_Set_Char_Size(face, 0, 1e5, 100, 100): size 1e5 (26.6) at 100 dpi, i.e. 138889 in 26.6 (integer division)
#  - outlines loaded with FT_LOAD_DEFAULT: the font has the "integer ppem" flag (head.flags bit 3), FreeType scales them
#    to 2170 px; hinting instructions are off at that size, nothing is snapped to the grid. Vertex in mm
#    = size * (26.6 point / 1e5 + offset + advance)
#  - advances and kerning by HarfBuzz (hb_ft, FT_LOAD_NO_HINTING): unrounded scale, in 26.6, multiplied by
#    1/1.024e5 ("1000/1024 factor kept for compatibility", sic); halign = width of the advances
#  - valign: control boxes (off-curve points included) snapped to the 26.6 pixel (FT_GLYPH_BBOX_GRIDFIT), * 1/1.024e5
# version="recente": later OpenSCAD (src/core/FreetypeRenderer.cc on master, read on 19/11/2026), advances and
# alignment divided by 1e5, without the 1000/1024 factor: texts ~2 % wider (Trommel, rendered on the PC).
# Check (19/11/2026, flattened OpenSCAD ink against exact ink): 21 DXF renders from OpenSCAD 2021.01
# (single letters, LAVAGE / VIDANGE with kerning, halign and valign) within 4e-5 mm, pump names (SVG export) within 4e-5,
# Trommel word table (rendered on the PC, recent version) within 5e-5. Not covered: GSUB substitutions (ccmp: combining
# marks rejected), spacing, vertical text, composite glyphs rounded to the grid.
import unicodedata
from functools import lru_cache

ECHELLE = 100000            # FreetypeRenderer::scale
DESECHELLE = 1 / 1.024e5    # FreetypeRenderer::unscale

def _mulfix(a, b):          # FT_MulFix: (a * b) / 0x10000, rounded to nearest
    s = -1 if (a < 0) != (b < 0) else 1
    return s * ((abs(a) * abs(b) + 0x8000) >> 16)

def _muldiv(a, b, c):       # FT_MulDiv: a * b / c, rounded
    s = -1 if ((a < 0) != (b < 0)) != (c < 0) else 1
    a, b, c = abs(a), abs(b), abs(c)
    return s * ((a * b + c // 2) // c)

def _divfix(a, b):          # FT_DivFix: (a * 0x10000) / b, rounded
    s = -1 if (a < 0) != (b < 0) else 1
    a, b = abs(a), abs(b)
    return s * ((a * 0x10000 + b // 2) // b)

@lru_cache(maxsize=None)
def _police(chemin):
    from fontTools.ttLib import TTFont
    f = TTFont(chemin)
    upm = f["head"].unitsPerEm
    corps = (ECHELLE * 100 + 36) // 72                      # FT_REQUEST_HEIGHT: 138889
    x_scale = _divfix(corps, upm)                           # unhinted metrics (HarfBuzz)
    ppem = (corps + 32) >> 6
    o_scale = _divfix(ppem << 6, upm) if f["head"].flags & 8 else x_scale   # outlines: integer ppem
    hb_scale = (x_scale * upm + (1 << 15)) >> 16            # hb_font_set_scale from hb_ft_font_changed
    return f, upm, x_scale, o_scale, hb_scale, _crenage(f)

def _crenage(f):
    """Pairs of the GPOS kern feature (script latn, else DFLT; type 2 lookups, extensions included):
    {(g1, g2): XAdvance of g1}, the first subtable that covers the pair wins (HarfBuzz)."""
    if "GPOS" not in f:
        k = {}
        if "kern" in f:
            for t in f["kern"].kernTables: k.update(t.kernTable)
        return k
    g = f["GPOS"].table
    sr = {s.ScriptTag: s.Script for s in g.ScriptList.ScriptRecord}
    sc = sr.get("latn") or sr.get("DFLT")
    if sc is None or sc.DefaultLangSys is None: return {}
    idx = [i for i in sc.DefaultLangSys.FeatureIndex if g.FeatureList.FeatureRecord[i].FeatureTag == "kern"]
    lookups = sorted({l for i in idx for l in g.FeatureList.FeatureRecord[i].Feature.LookupListIndex})
    ordre = f.getGlyphOrder(); k = {}
    for li in lookups:
        lk = g.LookupList.Lookup[li]
        for st in lk.SubTable:
            if lk.LookupType == 9: st = st.ExtSubTable
            if getattr(st, "LookupType", 2) != 2: continue
            cov = st.Coverage.glyphs
            if st.Format == 1:
                for g1, ps in zip(cov, st.PairSet):
                    for pv in ps.PairValueRecord:
                        k.setdefault((g1, pv.SecondGlyph), getattr(pv.Value1, "XAdvance", 0) or 0)
            else:
                c1, c2 = st.ClassDef1.classDefs, st.ClassDef2.classDefs
                for g1 in cov:
                    rec = st.Class1Record[c1.get(g1, 0)].Class2Record
                    for g2 in ordre:
                        v = getattr(rec[c2.get(g2, 0)].Value1, "XAdvance", 0) or 0
                        k.setdefault((g1, g2), v)
    return {p: v for p, v in k.items() if v}

def _contours(f, nom, o_scale):
    """Glyph outlines at FreeType scale (26.6 integers), [(points, on_curve)] per contour."""
    gl = f["glyf"]; G = gl[nom]
    if G.numberOfContours == 0: return []
    co, fin, dr = G.getCoordinates(gl)
    pts = [(_mulfix(x, o_scale), _mulfix(y, o_scale)) for x, y in co]
    out, d = [], 0
    for e in fin:
        out.append((pts[d:e + 1], [bool(v & 1) for v in dr[d:e + 1]])); d = e + 1
    return out

def _encre(contours):
    """Exact ink (quadratic curves, implicit midpoints by integer division like FT_Outline_Decompose)."""
    xs, ys = [], []
    def quad(p0, p1, p2):
        xs.extend((p0[0], p2[0])); ys.extend((p0[1], p2[1]))
        for a, L in ((0, xs), (1, ys)):
            den = p0[a] - 2 * p1[a] + p2[a]
            if den:
                t = (p0[a] - p1[a]) / den
                if 0 < t < 1: L.append((1 - t) ** 2 * p0[a] + 2 * t * (1 - t) * p1[a] + t * t * p2[a])
    for pts, on in contours:
        n = len(pts)
        if all(on):
            xs.extend(p[0] for p in pts); ys.extend(p[1] for p in pts); continue
        k = next((i for i in range(n) if on[i]), None)
        if k is None:                                       # only off-curve points: start at the first midpoint
            pts = [((pts[-1][0] + pts[0][0]) // 2, (pts[-1][1] + pts[0][1]) // 2)] + pts
            on = [True] + on; n += 1; k = 0
        seq = [(pts[(k + i) % n], on[(k + i) % n]) for i in range(n)] + [(pts[k], True)]
        cur, ctrl = seq[0][0], None
        for p, sur in seq[1:]:
            if sur:
                if ctrl is None: xs.extend((cur[0], p[0])); ys.extend((cur[1], p[1]))
                else: quad(cur, ctrl, p)
                cur, ctrl = p, None
            elif ctrl is None: ctrl = p
            else:
                m = (int((ctrl[0] + p[0]) / 2), int((ctrl[1] + p[1]) / 2))   # C division, toward zero
                quad(cur, ctrl, m); cur, ctrl = m, p
    return min(xs), max(xs), min(ys), max(ys)

def encres(texte, taille, police, halign="left", valign="baseline", version="2021.01"):
    """Ink of each letter of OpenSCAD 2021.01 text(texte, size=taille, font=police, halign, valign) (or of the
    recent version), in mm, spaces excluded: [(letter, x0, x1, y0, y1)]. police: path of the TrueType file (the one
    that fc-match gives OpenSCAD)."""
    for c in texte:
        if unicodedata.combining(c): raise ValueError("gravure : marque combinante dans %r (ccmp non repris)" % texte)
    f, upm, x_scale, o_scale, hb_scale, kern = _police(police)
    cmap, hmtx = f.getBestCmap(), f["hmtx"]
    gs = [cmap[ord(c)] for c in texte]
    av = []
    for i, g in enumerate(gs):                              # HarfBuzz advances in 26.6: FT_Get_Advance then >> 10
        a = (_muldiv(hmtx[g][0], x_scale, 64) + (1 << 9)) >> 10
        if i + 1 < len(gs) and (g, gs[i + 1]) in kern:
            a += _muldiv(kern[(g, gs[i + 1])], hb_scale, upm)
        av.append(a)
    u = {"2021.01": DESECHELLE, "recente": 1 / ECHELLE}[version]
    largeur = sum(av) * u
    xo = {"left": 0, "center": -largeur / 2, "right": -largeur}[halign]
    cont = [_contours(f, g, o_scale) for g in gs]
    ys = [[p[1] for pts, _ in c for p in pts] for c in cont if c]
    cb = [(min(y) & ~63, (max(y) + 63) & ~63) for y in ys]   # FT_GLYPH_BBOX_GRIDFIT
    if version == "2021.01":                                # asc and desc clamped at 0
        asc = max([0] + [b[1] * u for b in cb]); desc = max([0] + [-b[0] * u for b in cb])
        yo = {"baseline": 0, "top": -asc, "center": desc / 2 - asc / 2, "bottom": desc}[valign]
    else:                                                   # ascent and descent of the inked glyphs only
        asc = max(b[1] for b in cb) * u; desc = min(b[0] for b in cb) * u
        yo = {"baseline": 0, "top": -asc, "center": -(asc + desc) / 2, "bottom": -desc}[valign]
    out, pen = [], 0
    for c, ch, a in zip(cont, texte, av):
        if c and not ch.isspace():
            x0, x1, y0, y1 = _encre(c)
            X = xo + pen * u
            out.append((ch, taille * (x0 / ECHELLE + X), taille * (x1 / ECHELLE + X),
                        taille * (y0 / ECHELLE + yo), taille * (y1 / ECHELLE + yo)))
        pen += a
    return out

def mesurer(textes, police, hauteur=3):
    """Ink of the letters of these texts, each written alone by SolidCraft (sc.mesurer_textes), for graver()."""
    from sc import mesurer_textes
    return mesurer_textes(sorted(set("".join(textes)) - set(" ")), police, hauteur)

def graver(e, texte, taille, police, mesures, halign="left", valign="baseline", o=(0, 0), hauteur=3, version="2021.01",
           seules=None):
    """Writes texte into sketch e, letter by letter, at the OpenSCAD ink (encres()) offset by o. Scale: mean ratio
    of the ink heights (OpenSCAD / SolidCraft at the measuring height), a single one for the whole text; each
    letter is placed by its left edge, on a common baseline (mean). seules: indices of the letters to write
    (spaces excluded; all by default), the others keeping their place. Returns (SolidCraft height, max deviation of the
    baselines, max deviation of the widths) in mm."""
    lettres = encres(texte, taille, police, halign, valign, version)
    m = mesures
    ks = [(y1 - y0) / (m[l][3] - m[l][1]) for l, x0, x1, y0, y1 in lettres]
    k = sum(ks) / len(ks)
    bases = [y0 - m[l][1] * k for l, x0, x1, y0, y1 in lettres]
    base = sum(bases) / len(bases)
    dl = max(abs((x1 - x0) - (m[l][2] - m[l][0]) * k) for l, x0, x1, y0, y1 in lettres)
    for i, (l, x0, x1, y0, y1) in enumerate(lettres):
        if seules is None or i in seules: e.texte(l, (o[0] + x0 - m[l][0] * k, o[1] + base), hauteur * k, police)
    return k * hauteur, max(bases) - min(bases), dl
