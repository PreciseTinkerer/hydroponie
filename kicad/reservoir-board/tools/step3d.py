# Writes simple STEP (AP214) 3D models: coloured right prisms (boxes, faceted cylinders), read by
# KiCad (3D view, render, GLB export). Coordinates in mm in the KiCad 3D frame: x to the right, y toward the TOP of the
# board (opposite of the footprint), z up from the board face.
import math


class Modele:
    def __init__(self, nom):
        self.nom = nom
        self.lignes = []
        self.n = 0
        self.solides = []      # (solid id, colour)

    def _e(self, texte):
        self.n += 1
        self.lignes.append(f"#{self.n}={texte};")
        return f"#{self.n}"

    def _pt(self, p):
        return self._e("CARTESIAN_POINT('',(%s))" % ",".join(f"{c:.6f}" for c in p))

    def _dir(self, d):
        return self._e("DIRECTION('',(%s))" % ",".join(f"{c:.6f}" for c in d))

    def prisme(self, poly, base, u, v, w, hauteur, couleur):
        """Convex polygon poly [(a, b)] in the plane (base, u, v), extruded by hauteur along w = u x v.
        The polygon is made counterclockwise in (u, v)."""
        def P(a, b, h):
            return tuple(base[i] + a * u[i] + b * v[i] + h * w[i] for i in range(3))
        aire = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
        if aire < 0:
            poly = poly[::-1]
        n = len(poly)
        bas = [P(a, b, 0) for a, b in poly]
        haut = [P(a, b, hauteur) for a, b in poly]
        vb = [self._e(f"VERTEX_POINT('',{self._pt(p)})") for p in bas]
        vh = [self._e(f"VERTEX_POINT('',{self._pt(p)})") for p in haut]

        def arete(p0, p1, v0, v1):
            d = [p1[i] - p0[i] for i in range(3)]
            l = math.sqrt(sum(c * c for c in d))
            vec = self._e(f"VECTOR('',{self._dir([c / l for c in d])},{l:.6f})")
            ligne = self._e(f"LINE('',{self._pt(p0)},{vec})")
            return self._e(f"EDGE_CURVE('',{v0},{v1},{ligne},.T.)")
        ab = [arete(bas[i], bas[(i + 1) % n], vb[i], vb[(i + 1) % n]) for i in range(n)]
        ah = [arete(haut[i], haut[(i + 1) % n], vh[i], vh[(i + 1) % n]) for i in range(n)]
        av = [arete(bas[i], haut[i], vb[i], vh[i]) for i in range(n)]

        def face(aretes_sens, origine, normale, ref):
            oe = [self._e(f"ORIENTED_EDGE('',*,*,{a},{'.T.' if s else '.F.'})") for a, s in aretes_sens]
            boucle = self._e(f"EDGE_LOOP('',({','.join(oe)}))")
            borne = self._e(f"FACE_OUTER_BOUND('',{boucle},.T.)")
            axe = self._e(f"AXIS2_PLACEMENT_3D('',{self._pt(origine)},{self._dir(normale)},{self._dir(ref)})")
            plan = self._e(f"PLANE('',{axe})")
            return self._e(f"ADVANCED_FACE('',({borne}),{plan},.T.)")
        faces = [face([(ah[i], True) for i in range(n)], haut[0], w, u),
                 face([(ab[i], False) for i in reversed(range(n))], bas[0], [-c for c in w], u)]
        for i in range(n):
            j = (i + 1) % n
            e = [bas[j][k] - bas[i][k] for k in range(3)]
            l = math.sqrt(sum(c * c for c in e))
            e = [c / l for c in e]
            nrm = [e[1] * w[2] - e[2] * w[1], e[2] * w[0] - e[0] * w[2], e[0] * w[1] - e[1] * w[0]]
            faces.append(face([(ab[i], True), (av[j], True), (ah[i], False), (av[i], False)], bas[i], nrm, e))
        coque = self._e(f"CLOSED_SHELL('',({','.join(faces)}))")
        solide = self._e(f"MANIFOLD_SOLID_BREP('',{coque})")
        self.solides.append((solide, couleur))
        return solide

    # Shortcuts, in FOOTPRINT coordinates (y down, as in KiCad): converted here
    def boite(self, x0, y0, z0, x1, y1, z1, couleur):
        xa, xb = sorted((x0, x1)); ya, yb = sorted((-y0, -y1)); za, zb = sorted((z0, z1))
        self.prisme([(xa, ya), (xb, ya), (xb, yb), (xa, yb)], (0, 0, za), (1, 0, 0), (0, 1, 0), (0, 0, 1), zb - za, couleur)

    def cylindre(self, cx, cy, r, z0, z1, couleur, facettes=20):
        poly = [(cx + r * math.cos(2 * math.pi * k / facettes), -cy + r * math.sin(2 * math.pi * k / facettes)) for k in range(facettes)]
        self.prisme(poly, (0, 0, z0), (1, 0, 0), (0, 1, 0), (0, 0, 1), z1 - z0, couleur)

    def oblong_y(self, cx, cz, largeur, hauteur, y0, y1, couleur, facettes=8):
        """Oblong section (width x height, in the x-z plane) extruded along footprint y, from y0 to y1."""
        r = hauteur / 2
        poly = []
        for cote, centre in ((-1, cx - largeur / 2 + r), (1, cx + largeur / 2 - r)):
            for k in range(facettes + 1):
                a = math.pi / 2 + math.pi * k / facettes if cote < 0 else -math.pi / 2 + math.pi * k / facettes
                poly.append((centre + r * math.cos(a), cz + r * math.sin(a)))
        ya, yb = sorted((-y0, -y1))
        # x-z plane (u = x, v = z), extrusion along -y (w = u x v = (0, -1, 0)) from y = yb
        self.prisme(poly, (0, yb, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0), yb - ya, couleur)

    def ecrire(self, chemin):
        corps = self.lignes
        self.lignes = []
        n0 = self.n
        ctx = self._e("APPLICATION_CONTEXT('core data for automotive mechanical design processes')")
        self._e(f"APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,{ctx})")
        pctx = self._e(f"PRODUCT_CONTEXT('',{ctx},'mechanical')")
        prod = self._e(f"PRODUCT('{self.nom}','{self.nom}','',({pctx}))")
        pdf = self._e(f"PRODUCT_DEFINITION_FORMATION('','',{prod})")
        pdc = self._e(f"PRODUCT_DEFINITION_CONTEXT('part definition',{ctx},'design')")
        pd = self._e(f"PRODUCT_DEFINITION('design','',{pdf},{pdc})")
        pds = self._e(f"PRODUCT_DEFINITION_SHAPE('','',{pd})")
        lu = self._e("(LENGTH_UNIT()NAMED_UNIT(*)SI_UNIT(.MILLI.,.METRE.))")
        au = self._e("(NAMED_UNIT(*)PLANE_ANGLE_UNIT()SI_UNIT($,.RADIAN.))")
        su = self._e("(NAMED_UNIT(*)SI_UNIT($,.STERADIAN.)SOLID_ANGLE_UNIT())")
        unc = self._e(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-07),{lu},'distance_accuracy_value','confusion accuracy')")
        gctx = self._e(f"(GEOMETRIC_REPRESENTATION_CONTEXT(3)GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT(({unc}))"
                       f"GLOBAL_UNIT_ASSIGNED_CONTEXT(({lu},{au},{su}))REPRESENTATION_CONTEXT('Context #1','3D Context'))")
        axe = self._e(f"AXIS2_PLACEMENT_3D('',{self._pt((0, 0, 0))},{self._dir((0, 0, 1))},{self._dir((1, 0, 0))})")
        rep = self._e(f"ADVANCED_BREP_SHAPE_REPRESENTATION('',({axe},{','.join(s for s, _ in self.solides)}),{gctx})")
        self._e(f"SHAPE_DEFINITION_REPRESENTATION({pds},{rep})")
        styles = []
        for solide, (r, g, b) in self.solides:
            col = self._e(f"COLOUR_RGB('',{r:.3f},{g:.3f},{b:.3f})")
            fasc = self._e(f"FILL_AREA_STYLE_COLOUR('',{col})")
            fas = self._e(f"FILL_AREA_STYLE('',({fasc}))")
            ssfa = self._e(f"SURFACE_STYLE_FILL_AREA({fas})")
            sss = self._e(f"SURFACE_SIDE_STYLE('',({ssfa}))")
            ssu = self._e(f"SURFACE_STYLE_USAGE(.BOTH.,{sss})")
            psa = self._e(f"PRESENTATION_STYLE_ASSIGNMENT(({ssu}))")
            styles.append(self._e(f"STYLED_ITEM('color',({psa}),{solide})"))
        self._e(f"MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION('',({','.join(styles)}),{gctx})")
        entete = ("ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION(('Modele simplifie pour KiCad'),'2;1');\n"
                  f"FILE_NAME('{self.nom}.step','2026-11-04T00:00:00',(''),(''),'outils/step3d.py','','');\n"
                  "FILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));\nENDSEC;\nDATA;\n")
        with open(chemin, "w") as f:
            f.write(entete + "\n".join(corps + self.lignes) + "\nENDSEC;\nEND-ISO-10303-21;\n")
        self.lignes = corps + self.lignes
