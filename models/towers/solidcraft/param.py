# Parameters of the SolidCraft rebuild, read from tour.scad at each import: no dimension is copied by hand.
# Every top-level assignment "name = expression;" whose expression translates to Python (numbers, vectors,
# arithmetic, trigonometric functions in degrees, variables already read) becomes an attribute of this module; the
# others (function literals, list comprehensions, let, ternaries) are ignored. Vectors are V objects:
# + - * / component by component, as in OpenSCAD (a Python list would silently concatenate).
# An OpenSCAD echo is not enough: it rounds to 6 significant digits (287.249701 -> 287.25).
# Height variant: ETAGES=<n> in the environment replaces n_etages (number of stages), like -D n_etages=<n>.
import os, re, ast, math

SOURCE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tour.scad")

def sin(a): return math.sin(math.radians(a))
def cos(a): return math.cos(math.radians(a))
def tan(a): return math.tan(math.radians(a))
def asin(x): return math.degrees(math.asin(x))
def acos(x): return math.degrees(math.acos(x))
def atan(x): return math.degrees(math.atan(x))
def atan2(y, x): return math.degrees(math.atan2(y, x))
PI = math.pi


class V(list):
    """OpenSCAD-style vector."""
    def _op(self, o, f):
        if isinstance(o, list):
            if len(o) != len(self): raise ValueError("vecteurs de tailles differentes")
            return V(f(a, b) for a, b in zip(self, o))
        return V(f(a, o) for a in self)
    def __add__(self, o): return self._op(o, lambda a, b: a + b)
    def __radd__(self, o): return self._op(o, lambda a, b: b + a)
    def __sub__(self, o): return self._op(o, lambda a, b: a - b)
    def __rsub__(self, o): return self._op(o, lambda a, b: b - a)
    def __mul__(self, o):
        if isinstance(o, list):
            mat_g, mat_d = isinstance(self[0], list), isinstance(o[0], list)
            if mat_g and mat_d: return V(V(sum(self[i][k] * o[k][j] for k in range(len(o))) for j in range(len(o[0])))
                                         for i in range(len(self)))                # matrix product
            if mat_g: return V(sum(a * b for a, b in zip(ligne, o)) for ligne in self)        # matrix . vector
            if mat_d: return V(sum(self[k] * o[k][j] for k in range(len(o))) for j in range(len(o[0])))
            return sum(a * b for a, b in zip(self, o))                                       # dot product
        return V(a * o for a in self)
    def __rmul__(self, o): return V(o * a for a in self)
    def __truediv__(self, o): return V(a / o for a in self)
    def __neg__(self): return V(-a for a in self)

def norm(v): return math.sqrt(sum(x * x for x in v))
def sqrt(x): return math.sqrt(x)
def pow(a, b): return a ** b
def abs_(x): return abs(x)
def len_(x): return len(x)
FONCTIONS = dict(sin=sin, cos=cos, tan=tan, asin=asin, acos=acos, atan=atan, atan2=atan2, sqrt=sqrt, pow=pow, abs=abs_,
                 len=len_, norm=norm, min=min, max=max, floor=math.floor, ceil=math.ceil, round=round, PI=PI,
                 true=True, false=False, undef=None)


class _Vecteurs(ast.NodeTransformer):
    def visit_List(self, n):
        self.generic_visit(n)
        return ast.copy_location(ast.Call(func=ast.Name(id="V", ctx=ast.Load()), args=[n], keywords=[]), n)


def _apparie(s, i):
    """Index of the parenthesis or bracket closing the one opened at i."""
    prof = 0
    for j in range(i, len(s)):
        if s[j] in "([": prof += 1
        elif s[j] in ")]":
            prof -= 1
            if prof == 0: return j
    raise ValueError("parenthese non fermee")

def _scinde(s, sep=","):
    parts, prof, cur = [], 0, ""
    for c in s:
        if c in "([": prof += 1
        elif c in ")]": prof -= 1
        if c == sep and prof == 0: parts.append(cur); cur = ""
        else: cur += c
    return parts + [cur]

def _traduit(s):
    """OpenSCAD expression -> Python: ternaries "c ? a : b" (lowest precedence in their group), && || !."""
    s = s.replace("!=", "\x00").replace("&&", " and ").replace("||", " or ").replace("!", " not ").replace("\x00", "!=")
    return ",".join(_t1(p) for p in _scinde(s))

def _t1(p):
    out, i = "", 0
    while i < len(p):
        if p[i] in "([":
            j = _apparie(p, i); out += p[i] + ",".join(_t1(q) for q in _scinde(p[i + 1:j])) + p[j]; i = j + 1
        else:
            out += p[i]; i += 1
    prof, q = 0, -1
    for k, c in enumerate(out):
        if c in "([": prof += 1
        elif c in ")]": prof -= 1
        elif c == "?" and prof == 0: q = k; break
    if q < 0: return out
    prof, n = 0, 0
    for k in range(q + 1, len(out)):
        c = out[k]
        if c in "([": prof += 1
        elif c in ")]": prof -= 1
        elif prof == 0 and c == "?": n += 1
        elif prof == 0 and c == ":":
            if n == 0: return "((%s) if (%s) else (%s))" % (_t1(out[q + 1:k]), out[:q], _t1(out[k + 1:]))
            n -= 1
    raise ValueError("ternaire sans « : »")

def _python(expr, nom):
    arbre = _Vecteurs().visit(ast.parse(_traduit(expr).strip(), mode="eval")); ast.fix_missing_locations(arbre)
    return compile(arbre, "tour.scad:" + nom, "eval")

def _instructions(texte):
    """Top-level statements (outside modules and blocks), comments removed."""
    t = re.sub(r"//[^\n]*", "", texte); t = re.sub(r"/\*.*?\*/", "", t, flags=re.S)
    out, cur, prof, i = [], "", 0, 0
    while i < len(t):
        c = t[i]
        if c == "{": prof += 1
        elif c == "}":
            prof -= 1
            if prof == 0: cur = ""; i += 1; continue
        if prof == 0:
            if c == ";": out.append(cur.strip()); cur = ""
            else: cur += c
        i += 1
    return out


def lire():
    """Top-level variables and functions, in source order. An OpenSCAD function whose body translates
    becomes a Python function of the same name (it reads the variables at call time, like OpenSCAD)."""
    ns = dict(FONCTIONS); ns["V"] = V; lus, ignores = {}, []
    for ins in _instructions(open(SOURCE, encoding="utf-8").read()):
        ins = " ".join(ins.split())
        m = re.match(r"^function ([A-Za-z_]\w*)\s*\(([^)]*)\)\s*=\s*(.+)$", ins)
        if m:
            nom, args, corps = m.groups()
            try:
                code = _python(corps, nom)
                noms = [a.split("=")[0].strip() for a in args.split(",") if a.strip()]
                defauts = [eval(_python(a.split("=", 1)[1], nom), ns) for a in args.split(",") if "=" in a]
                def fabrique(code=code, noms=noms, defauts=defauts):
                    def f(*a):
                        a = list(a) + defauts[len(a) - (len(noms) - len(defauts)):] if len(a) < len(noms) else list(a)
                        return eval(code, ns, dict(zip(noms, a)))
                    return f
                ns[nom] = fabrique(); lus[nom] = ns[nom]
            except Exception:
                ignores.append(nom + "()")
            continue
        m = re.match(r"^([A-Za-z_]\w*)\s*=\s*(.+)$", ins)
        if not m or ins.startswith(("module", "include", "use")): continue
        nom, expr = m.groups()
        try:
            v = eval(_python(expr, nom), ns)
        except Exception:
            ignores.append(nom); ns.pop(nom, None); continue
        if nom == "n_etages" and os.environ.get("ETAGES"): v = int(os.environ["ETAGES"])
        ns[nom] = v; lus[nom] = v
    return lus, ignores

_lus, IGNORES = lire()
globals().update(_lus)
