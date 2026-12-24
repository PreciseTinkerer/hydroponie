# Reading of the meshes of mecanique/: STL (ASCII or binary, vertices welded) and 3MF (all build
# items, components and transforms included, one or more objects), numpy only. Shared by jeux.py and
# ../slicer/epaisseur.py (19/11/2026).
#   import maillages; V, F = maillages.lire("piece.3mf")        # vertices (n, 3), triangles (m, 3); V[F]: (m, 3, 3)
import re, struct, zipfile
import numpy as np

def _mat(t):            # 3MF transform (row vector: images of the x, y, z axes then origin) -> 4 x 4
    return np.array([list(t[0:3]) + [0], list(t[3:6]) + [0], list(t[6:9]) + [0], list(t[9:12]) + [1]], float)

def _3mf(path):
    z = zipfile.ZipFile(path)
    modeles = [n for n in z.namelist() if n.lower().endswith(".model")]
    obj = {}
    for n in modeles:
        x = z.read(n).decode("utf-8", "replace")
        for m in re.finditer(r"<object\b([^>]*)>(.*?)</object>", x, re.S):
            oid = re.search(r'\bid="([^"]+)"', m.group(1)).group(1); corps = m.group(2)
            if "<mesh" in corps:
                V = np.array(re.findall(r'<vertex\b[^>]*?x="([^"]+)"[^>]*?y="([^"]+)"[^>]*?z="([^"]+)"', corps), float)
                F = np.array([[int(a), int(b), int(c)] for a, b, c in
                              re.findall(r'<triangle\b[^>]*?v1="(\d+)"[^>]*?v2="(\d+)"[^>]*?v3="(\d+)"', corps)], np.int64)
                obj[(n, oid)] = ("maillage", V, F.reshape(-1, 3))
            else:
                comps = []
                for c in re.finditer(r"<component\b([^>]*)/?>", corps):
                    cid = re.search(r'objectid="([^"]+)"', c.group(1)).group(1)
                    t = re.search(r'transform="([^"]+)"', c.group(1))
                    p = re.search(r'path="([^"]+)"', c.group(1))
                    comps.append(((p.group(1).lstrip("/") if p else n), cid, _mat([float(v) for v in t.group(1).split()]) if t else np.eye(4)))
                obj[(n, oid)] = ("composants", comps)
    racine = [n for n in modeles if n.lower().startswith("3d/3dmodel")] or modeles
    x = z.read(racine[0]).decode("utf-8", "replace")
    Vs, Fs, k = [], [], 0
    def poser(cle, M):
        nonlocal k
        o = obj[cle]
        if o[0] == "maillage":
            V = np.c_[o[1], np.ones(len(o[1]))] @ M
            Vs.append(V[:, :3]); Fs.append(o[2] + k); k += len(V)
        else:
            for chemin, cid, T in o[1]:
                poser((chemin if (chemin, cid) in obj else cle[0], cid), T @ M)
    for it in re.finditer(r"<item\b([^>]*)/?>", x):
        oid = re.search(r'objectid="([^"]+)"', it.group(1)).group(1)
        t = re.search(r'transform="([^"]+)"', it.group(1))
        poser((racine[0], oid), _mat([float(v) for v in t.group(1).split()]) if t else np.eye(4))
    return np.concatenate(Vs), np.concatenate(Fs)

def _stl(path):
    d = open(path, "rb").read()
    if d[:5] == b"solid" and b"facet" in d[:300]:
        T = np.array(re.findall(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", d), float).reshape(-1, 3)
    else:
        n, = struct.unpack_from("<I", d, 80)
        T = np.frombuffer(d, dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), count=n, offset=84)["v"].reshape(-1, 3).astype(float)
    V, F = np.unique(T, axis=0, return_inverse=True)           # welded vertices (identical coordinates)
    return V, F.reshape(-1, 3)

def lire(path, M=None):
    """Vertices and triangles of an STL (ASCII or binary) or of a 3MF (all its items, transforms applied),
    then the 3MF matrix M (12 numbers, row vector) if there is one."""
    V, F = _3mf(path) if path.lower().endswith(".3mf") else _stl(path)
    if M is not None: V = (np.c_[V, np.ones(len(V))] @ _mat(M))[:, :3]
    return V, F

def est_ferme(F):
    """No free border: each edge shared by an even number of triangles (2, or 4 where two volumes
    touch along an edge), as required by the ray parity of dedans()."""
    E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)
    return bool(np.all(np.unique(E, axis=0, return_counts=True)[1] % 2 == 0))
