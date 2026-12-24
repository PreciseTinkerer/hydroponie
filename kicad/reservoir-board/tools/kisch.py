# Small library to generate KiCad 9 schematics (.kicad_sch): symbols from the installed libraries.
# Two ways to connect a part (outils/schema.py):
#   - by labels: each pin gets a short wire and the name of its net (default mode);
#   - by wires (manuel=True): nothing is placed on the pins, schema.py draws the wires (fil, rail) between the
#     pin positions (s.b(ref, broche)), places power symbols and labels. Junction dots
#     are added when writing, where at least three ends (wires, pins) meet.
import math, os, re, uuid as _uuid

SYMDIR = os.environ.get("KICAD9_SYMBOL_DIR", "/usr/share/kicad/symbols")
LOCALES = {}                     # project libraries: {name: path of the .kicad_sym} (sym-lib-table)
TOK = re.compile(r'\s*(\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+)')
STUB = 2.54                      # length of the wire between the pin and its label
ALIMS = {"GND": "power:GND", "GNDPWR": "power:GNDPWR", "+3V3": "power:+3V3", "+5V": "power:+5V",
         "+9V": "power:+9V", "+12V": "power:+12V", "+24V": "power:+24V"}   # nets drawn with a power symbol


def parse(txt):
    stack, cur = [], []
    for m in TOK.finditer(txt):
        t = m.group(1)
        if t == '(':
            stack.append(cur); cur = []
        elif t == ')':
            done = cur; cur = stack.pop(); cur.append(done)
        else:
            cur.append(t)
    return cur[0]


def dump(x, ind=0):
    if not isinstance(x, list):
        return x
    head = []
    for e in x:
        if isinstance(e, list):
            break
        head.append(e)
    rest = x[len(head):]
    if not rest:
        return '(' + ' '.join(head) + ')'
    return '(' + ' '.join(head) + ''.join('\n' + '\t' * (ind + 1) + dump(e, ind + 1) for e in rest) + '\n' + '\t' * ind + ')'


def find(x, key):
    return [e for e in x if isinstance(e, list) and e and e[0] == key]


def q(s):
    return '"' + str(s).replace('\\', '\\\\').replace('"', '\\"') + '"'


# STABLE identifiers from one generation to the next: the PCB (.kicad_pcb) links each footprint to the uuid of its
# symbol. Drawn at random, they changed on every run of schema.py and KiCad, when updating the PCB from
# the schematic, offered to replace all the footprints. Symbols and pins: derived from the reference; the rest (wires,
# labels, texts): from its rank in the generation.
_ESPACE = _uuid.UUID("6b1f3c1e-2f0a-5d2b-9c4e-6e6976656175")
_rang = [0]


def uid(cle=None):
    if cle is None:
        _rang[0] += 1
        cle = "item:%d" % _rang[0]
    return q(_uuid.uuid5(_ESPACE, cle))


def num(v):
    v = round(v, 4)
    return ('%d' % v) if v == int(v) else ('%.4f' % v).rstrip('0')


class Bibliotheques:
    def __init__(self):
        self.libs = {}

    def _lib(self, lib):
        if lib not in self.libs:
            self.libs[lib] = parse(open(LOCALES.get(lib, os.path.join(SYMDIR, lib + '.kicad_sym')), encoding='utf-8').read())
        return self.libs[lib]

    def brut(self, lib, nom):
        for s in find(self._lib(lib), 'symbol'):
            if s[1] == q(nom):
                return s
        raise KeyError(f"{lib}:{nom}")

    def aplati(self, lib, nom):
        """Symbol ready to embed in lib_symbols: name "Lib:Nom", parent merged if there is an extends."""
        s = self.brut(lib, nom)
        ext = find(s, 'extends')
        if ext:
            parent = self.aplati(lib, ext[0][1].strip('"'))
            pnom = ext[0][1].strip('"')
            props = {e[1]: e for e in find(s, 'property')}
            out = [parent[0], q(f"{lib}:{nom}")]
            for e in parent[2:]:
                if isinstance(e, list) and e[0] == 'property' and e[1] in props:
                    out.append(props.pop(e[1]))
                elif isinstance(e, list) and e[0] == 'symbol':
                    out.append([e[0], e[1].replace(pnom, nom, 1)] + e[2:])
                else:
                    out.append(e)
            for p in props.values():
                out.append(p)
            return out
        return [s[0], q(f"{lib}:{nom}")] + s[2:]

    def broches(self, lib, nom):
        """[(number, name, type, x, y, angle, unit)] in library coordinates (y up)."""
        s = self.aplati(lib, nom)
        out = []
        for sub in find(s, 'symbol'):
            unite = int(sub[1].strip('"').rsplit('_', 2)[-2])
            for p in find(sub, 'pin'):
                at = find(p, 'at')[0]
                out.append((find(p, 'number')[0][1].strip('"'), find(p, 'name')[0][1].strip('"'), p[1],
                            float(at[1]), float(at[2]), float(at[3]) if len(at) > 3 else 0.0, unite))
        return out


def boite(sym):
    """Outline of the symbol graphics (library coordinates), pins excluded."""
    xs, ys = [], []
    def walk(x):
        for e in x:
            if not isinstance(e, list):
                continue
            if e[0] == 'pin':
                continue
            if e[0] in ('rectangle',):
                for k in ('start', 'end'):
                    p = find(e, k)[0]; xs.append(float(p[1])); ys.append(float(p[2]))
            elif e[0] in ('polyline', 'bezier'):
                for p in find(find(e, 'pts')[0], 'xy'):
                    xs.append(float(p[1])); ys.append(float(p[2]))
            elif e[0] == 'circle':
                c = find(e, 'center')[0]; r = float(find(e, 'radius')[0][1])
                xs.extend([float(c[1]) - r, float(c[1]) + r]); ys.extend([float(c[2]) - r, float(c[2]) + r])
            elif e[0] == 'arc':
                for k in ('start', 'mid', 'end'):
                    p = find(e, k)[0]; xs.append(float(p[1])); ys.append(float(p[2]))
            elif e[0] == 'symbol':
                walk(e)
    walk(sym)
    return (min(xs), min(ys), max(xs), max(ys)) if xs else (0, 0, 0, 0)


def tourne(x, y, a):
    r = math.radians(a)
    return x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)


class Schema:
    def __init__(self, projet, titre, papier="A2"):
        self.bib = Bibliotheques()
        self.projet, self.titre, self.papier = projet, titre, papier
        self.racine = str(_uuid.uuid5(_ESPACE, "racine:" + projet))
        self.libsym = {}
        self.items = []
        self.refs = set()
        self.nets = {}                 # net -> number of points
        self.erreurs = []
        self.npwr = 0
        self.pos = {}                  # (ref, pin) -> (x, y): connection point of each placed pin
        self.bouts = []                # wire ends and pin points, for the junctions

    def _embarque(self, lib_id):
        if lib_id not in self.libsym:
            lib, nom = lib_id.split(':', 1)
            self.libsym[lib_id] = self.bib.aplati(lib, nom)

    def composant(self, ref, lib_id, x, y, valeur, empreinte="", nets=None, angle=0, champs=None, unite=1,
                  cache_valeur=False, ref_pos=None, val_pos=None, sans_bom=False, manuel=False, miroir=False, ancre=None,
                  justif=None):
        """nets: {pin number: net name, or None for an unconnected pin}.
        manuel: pins left bare, to be connected with fil(); True for all, or the set of numbers. miroir: mirror left-right (angle 0 only).
        ancre: pin number; (x, y) is then the position of this pin, not the symbol origin.
        justif: 'left' or 'right' for ref_pos / val_pos (centred otherwise)."""
        assert ref not in self.refs, ref
        assert not (miroir and angle), "miroir avec rotation non gere"
        self.refs.add(ref)
        self._embarque(lib_id)
        lib, nom = lib_id.split(':', 1)
        broches = [b for b in self.bib.broches(lib, nom) if b[6] in (0, unite)]
        sx = -1 if miroir else 1
        if ancre is not None:
            b = [b for b in broches if b[0] == ancre][0]
            rx, ry = tourne(b[3], b[4], angle)
            x, y = x - sx * rx, y + ry
        nets = nets or {}
        vus = {}
        for numero, bnom, btype, bx, by, ba, _ in broches:
            rx, ry = tourne(bx, by, angle)
            px, py = x + sx * rx, y - ry
            self.pos[(ref, numero)] = (px, py)
            fil_main = manuel is True or (manuel and numero in manuel)   # manuel: True, or the pins to connect
            if fil_main and nets.get(numero, '?') not in ('?', None):
                cle = (round(px, 2), round(py, 2))
                if cle not in vus:                 # stacked pins (module grounds): a single point
                    vus[cle] = nets[numero]
                    self.bouts.append(cle)
                    self.nets[nets[numero]] = self.nets.get(nets[numero], 0) + 1
                continue
            cle = (round(px, 2), round(py, 2))
            n = nets.get(numero, '?')
            if n == '?':
                if btype == 'no_connect':
                    continue
                self.erreurs.append(f"{ref} broche {numero} ({bnom}) sans net")
                continue
            if cle in vus:
                if vus[cle] != n:
                    self.erreurs.append(f"{ref} broches empilees {numero} : {vus[cle]} / {n}")
                continue
            vus[cle] = n
            if n is None:
                self.items.append(['no_connect', ['at', num(px), num(py)], ['uuid', uid()]])
                continue
            ox, oy = tourne(1, 0, ba + 180 + angle)
            ox *= sx
            ex, ey = px + ox * STUB, py - oy * STUB
            self.items.append(['wire', ['pts', ['xy', num(px), num(py)], ['xy', num(ex), num(ey)]],
                               ['stroke', ['width', '0'], ['type', 'default']], ['uuid', uid()]])
            if n in ALIMS and abs(ox) < 0.5:
                self.alim(n, ex, ey, ox, oy)
            elif n in ALIMS:
                self.globale(n, ex, ey, ox)
            else:
                self.etiquette(n, ex, ey, ox, -oy)
        for numero in nets:
            if numero not in [b[0] for b in broches]:
                self.erreurs.append(f"{ref} : broche {numero} inexistante")
        # fields: from the symbol outline (rotated), away from the pin wires
        bx0, by0, bx1, by1 = boite(self.libsym[lib_id])
        coins = [tourne(cx, cy, angle) for cx in (bx0, bx1) for cy in (by0, by1)]
        x0 = x + min(sx * c[0] for c in coins); x1 = x + max(sx * c[0] for c in coins)
        y0 = y - max(c[1] for c in coins); y1 = y - min(c[1] for c in coins)
        pts = [(x + sx * tourne(b[3], b[4], angle)[0], y - tourne(b[3], b[4], angle)[1]) for b in broches]
        verticales = len(pts) == 2 and abs(pts[0][0] - pts[1][0]) < 0.1
        horizontales = len(pts) == 2 and abs(pts[0][1] - pts[1][1]) < 0.1
        vj = None                      # justification specific to the value (otherwise the one of the reference)
        if ref_pos or val_pos:
            if justif and miroir:      # KiCad also mirrors the field justification of a mirrored symbol
                justif = {'left': 'right', 'right': 'left'}[justif]
            rp, vp, just = ref_pos, val_pos, (['justify', justif] if justif else None)
        elif manuel and horizontales:  # in a horizontal wire: reference and value above, the space below stays free
            rp, vp, just = (x, y0 - 4.0), (x, y0 - 1.9), None
        elif manuel and len(pts) > 3:  # integrated circuit: reference then value above, on the left
            rp, vp, just = (x0, y0 - 3.4), (x0, y0 - 1.27), ['justify', 'left']
        elif verticales:
            rp, vp, just = (x1 + 1.27, y - 1.27), (x1 + 1.27, y + 1.27), ['justify', 'left']
        elif len(pts) == 1:
            rp, vp, just = (x1 + 1.27, y - 1.27), (x1 + 1.27, y + 1.27), ['justify', 'left']
        elif horizontales or not pts:
            rp, vp, just = (x, y0 - 1.27), (x, y1 + 2.54), None
        elif len(pts) == 3 and len({round(p[0], 1) for p in pts}) > 1:
            rp, vp, just = (x1 + 1.27, y - 1.27), (x1 + 1.27, y + 1.27), ['justify', 'left']
        else:
            bas = max(p[1] for p in pts)
            rp, vp, just = (x0, y0 - 1.27), (x0, max(y1, bas) + 10.16), ['justify', 'left']
        # Field angle: KiCad adds it to the symbol angle; subtracting it keeps them horizontal (read upright)
        def prop(k, v, pos, cache=False, j=None):
            eff = ['effects', ['font', ['size', '1.27', '1.27']]]
            if j:
                eff.append(j)
            if cache:
                eff.append(['hide', 'yes'])
            return ['property', q(k), q(v), ['at', num(pos[0]), num(pos[1]), num(angle % 180)], eff]

        sym = ['symbol', ['lib_id', q(lib_id)], ['at', num(x), num(y), num(angle)]] + ([['mirror', 'y']] if miroir else []) + [
               ['unit', str(unite)],
               ['exclude_from_sim', 'no'], ['in_bom', 'no' if sans_bom else 'yes'], ['on_board', 'yes'], ['dnp', 'no'],
               ['uuid', uid("symbole:%s:%s" % (ref, unite))],
               prop('Reference', ref, rp, cache=ref.startswith('#'), j=just),     # #FLG, #PWR: hidden reference, as in KiCad
               prop('Value', valeur, vp, cache=cache_valeur, j=vj or just),
               prop('Footprint', empreinte, (x, y), True), prop('Datasheet', '~', (x, y), True)]
        for k, v in (champs or {}).items():
            sym.append(prop(k, v, (x, y), True))
        for b in broches:
            sym.append(['pin', q(b[0]), ['uuid', uid("broche:%s:%s:%s" % (ref, unite, b[0]))]])
        sym.append(['instances', ['project', q(self.projet), ['path', q('/' + self.racine), ['reference', q(ref)], ['unit', str(unite)]]]])
        self.items.append(sym)

    def b(self, ref, broche):
        """Position (x, y) of a placed pin."""
        return self.pos[(ref, broche)]

    def fil(self, *pts):
        """Right-angle wire through the given (x, y) points; one segment per pair of points."""
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            if abs(xa - xb) > 0.01 and abs(ya - yb) > 0.01:
                self.erreurs.append(f"fil en biais : ({xa:.2f}, {ya:.2f}) -> ({xb:.2f}, {yb:.2f})")
            self.items.append(['wire', ['pts', ['xy', num(xa), num(ya)], ['xy', num(xb), num(yb)]],
                               ['stroke', ['width', '0'], ['type', 'default']], ['uuid', uid()]])
            self.bouts += [(round(xa, 2), round(ya, 2)), (round(xb, 2), round(yb, 2))]

    def rail(self, *pts):
        """Straight wire cut at each pass point (pins, branches): each branch lands on a
        segment end, never in the middle of a wire."""
        pts = sorted(set((round(p[0], 2), round(p[1], 2)) for p in pts))
        self.fil(*pts)

    def alim(self, net, x, y, ox, oy):
        """Power symbol whose pin is at (x, y), its graphic turned toward (ox, oy) (y up)."""
        import math as _m
        lib_id = ALIMS[net]
        self._embarque(lib_id)
        self.nets[net] = self.nets.get(net, 0) + 1
        bx0, by0, bx1, by1 = boite(self.libsym[lib_id])
        nat = _m.degrees(_m.atan2((by0 + by1) / 2, (bx0 + bx1) / 2))
        a = round((_m.degrees(_m.atan2(oy, ox)) - nat) / 90) * 90 % 360
        self.npwr += 1
        self.bouts.append((round(x, 2), round(y, 2)))
        ref = "#PWR%03d" % self.npwr
        tx, ty = tourne(0, max(abs(by0), abs(by1)) + 1.6, 0)
        vx, vy = x + ox * (max(abs(by0), abs(by1)) + 1.8), y - oy * (max(abs(by0), abs(by1)) + 1.8)
        sym = ['symbol', ['lib_id', q(lib_id)], ['at', num(x), num(y), str(a)], ['unit', '1'],
               ['exclude_from_sim', 'no'], ['in_bom', 'yes'], ['on_board', 'yes'], ['dnp', 'no'], ['uuid', uid("symbole:" + ref)],
               ['property', '"Reference"', q(ref), ['at', num(x), num(y), '0'], ['effects', ['font', ['size', '1.27', '1.27']], ['hide', 'yes']]],
               ['property', '"Value"', q(net), ['at', num(vx), num(vy), '0'], ['effects', ['font', ['size', '1.27', '1.27']]]],
               ['property', '"Footprint"', '""', ['at', num(x), num(y), '0'], ['effects', ['font', ['size', '1.27', '1.27']], ['hide', 'yes']]],
               ['property', '"Datasheet"', '""', ['at', num(x), num(y), '0'], ['effects', ['font', ['size', '1.27', '1.27']], ['hide', 'yes']]],
               ['pin', '"1"', ['uuid', uid("broche:%s:1" % ref)]],
               ['instances', ['project', q(self.projet), ['path', q('/' + self.racine), ['reference', q(ref)], ['unit', '1']]]]]
        self.items.append(sym)

    def globale(self, net, x, y, dx):
        """Global label with the name of a power net: same net as its symbols, without overlapping the neighbouring pins."""
        self.nets[net] = self.nets.get(net, 0) + 1
        a, j = (0, 'left') if dx > 0 else (180, 'right')
        self.items.append(['global_label', q(net), ['shape', 'passive'], ['at', num(x), num(y), str(a)], ['fields_autoplaced', 'yes'],
                           ['effects', ['font', ['size', '1.27', '1.27']], ['justify', j]], ['uuid', uid()],
                           ['property', '"Intersheetrefs"', '"${INTERSHEET_REFS}"', ['at', num(x), num(y), '0'],
                            ['effects', ['font', ['size', '1.27', '1.27']], ['hide', 'yes']]]])

    def etiquette(self, net, x, y, dx, dy):
        self.nets[net] = self.nets.get(net, 0) + 1
        a, j = (0, 'left') if dx > 0.5 else (180, 'right') if dx < -0.5 else (90, 'left') if dy < 0 else (270, 'right')
        self.items.append(['label', q(net), ['at', num(x), num(y), str(a)], ['fields_autoplaced', 'yes'],
                           ['effects', ['font', ['size', '1.27', '1.27']], ['justify', j, 'bottom']], ['uuid', uid()]])

    def texte(self, t, x, y, taille=1.27, gras=False):
        f = ['font', ['size', num(taille), num(taille)]] + ([['bold', 'yes']] if gras else [])
        self.items.append(['text', q(t), ['exclude_from_sim', 'no'], ['at', num(x), num(y), '0'],
                           ['effects', f, ['justify', 'left', 'bottom']], ['uuid', uid()]])

    def cadre(self, x0, y0, x1, y1, titre):
        self.items.append(['rectangle', ['start', num(x0), num(y0)], ['end', num(x1), num(y1)],
                           ['stroke', ['width', '0.254'], ['type', 'dash']], ['fill', ['type', 'none']], ['uuid', uid()]])
        self.texte(titre, x0 + 2, y0 + 5, 2.0, True)

    def ecrire(self, chemin):
        tete = ['kicad_sch', ['version', '20250114'], ['generator', '"eeschema"'], ['generator_version', '"9.0"'],
                ['uuid', q(self.racine)], ['paper', q(self.papier)],
                ['title_block', ['title', q(self.titre)], ['company', q('Precise Tinkerer')], ['comment', '1', q('Generated by tools/schema.py: do not edit by hand')]],
                ['lib_symbols'] + list(self.libsym.values())]
        from collections import Counter
        jonctions = [p for p, n in Counter(self.bouts).items() if n >= 3]
        for x, y in jonctions:
            self.items.append(['junction', ['at', num(x), num(y)], ['diameter', '0'], ['color', '0', '0', '0', '0'], ['uuid', uid()]])
        doc = tete + self.items + [['sheet_instances', ['path', '"/"', ['page', '"1"']]], ['embedded_fonts', 'no']]
        open(chemin, 'w', encoding='utf-8').write(dump(doc) + '\n')
