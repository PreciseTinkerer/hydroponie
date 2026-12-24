# Tools for the board generator (outils/carte.py): KiCad netlist reading, footprint placement, outline,
# zones, texts. Wraps the pcbnew Python API (KiCad 9). Units: mm, board origin at the top left.
import os, re, pcbnew

FP_DIR = "/usr/share/kicad/footprints"
# Project library (fp-lib-table): footprints missing from KiCad, like the PG-TDSO-14 of the BTT6050-1ERA
FP_LOCALES = {"carte-reservoir": os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "library", "reservoir-board.pretty")}
OX, OY = 100.0, 50.0          # top left corner of the board on the sheet

# Nets without a label on the schematic (05/11/2026: a label that connects nothing is just noise). KiCad names them
# after a pin ("Net-(F1-Pad2)"); the scripts refer to them by a reference pad, never by this name.
REPERES = {"VIN": ("Q1", "2"), "PUMP_OUT": ("U8", "11"), "VALVE_OUT": ("U7", "11"),
           "VALVE_IS": ("U7", "6"), "PUMP_IS": ("U8", "6"), "VALVE_ISM": ("R26", "2"), "PUMP_ISM": ("R38", "2"),
           "BUCK_SW": ("L1", "1"), "BUCK_CB": ("C4", "1"), "VBUS": ("D4", "2"),
           "AMORT_1": ("C1", "2"), "AMORT_2": ("C7", "2"), "R12V_A": ("R31", "1"), "R12V_B": ("R31", "2"), "EN": ("U5", "8")}


def net_repere(carte, nom):
    """Net name in the board: the one of the reference pad for a net in REPERES, otherwise the name itself."""
    if nom not in REPERES:
        return nom
    ref, num = REPERES[nom]
    return next(p.GetNetname() for p in carte.FindFootprintByReference(ref).Pads() if p.GetNumber() == num)


def v(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(OX + x), pcbnew.FromMM(OY + y))


def sexpr(texte):
    """Minimal S-expression reader: Python lists of strings."""
    pile, cour, i, n = [], [], 0, len(texte)
    while i < n:
        c = texte[i]
        if c == "(":
            pile.append(cour); cour = []; i += 1
        elif c == ")":
            fait = cour; cour = pile.pop(); cour.append(fait); i += 1
        elif c == '"':
            j = i + 1; s = []
            while texte[j] != '"':
                if texte[j] == "\\":
                    j += 1
                s.append(texte[j]); j += 1
            cour.append("".join(s)); i = j + 1
        elif c.isspace():
            i += 1
        else:
            j = i
            while j < n and not texte[j].isspace() and texte[j] not in '()':
                j += 1
            cour.append(texte[i:j]); i = j
    return cour[0]


def champ(liste, nom):
    for e in liste:
        if isinstance(e, list) and e and e[0] == nom:
            return e
    return None


def netlist(chemin):
    """{ref: dict(value, footprint, uuid, pins={pin: net})}, [net names]."""
    arbre = sexpr(open(chemin, encoding="utf-8").read())
    comps = {}
    for c in champ(arbre, "components")[1:]:
        ref = champ(c, "ref")[1]
        comps[ref] = dict(valeur=champ(c, "value")[1], empreinte=champ(c, "footprint")[1] if champ(c, "footprint") else "",
                          uuid=champ(c, "tstamps")[1], broches={})
    nets = []
    for n in champ(arbre, "nets")[1:]:
        nom = champ(n, "name")[1]
        nets.append(nom)
        for nd in n[1:]:
            if isinstance(nd, list) and nd[0] == "node":
                ref, pin = champ(nd, "ref")[1], champ(nd, "pin")[1]
                if ref in comps:
                    comps[ref]["broches"][pin] = nom
    return comps, nets


class Carte:
    def __init__(self, largeur, hauteur):
        self.b = pcbnew.BOARD()
        self.L, self.H = largeur, hauteur
        self.nets = {}
        self.fps = {}
        self.erreurs = []

    def net(self, nom):
        if nom not in self.nets:
            ni = pcbnew.NETINFO_ITEM(self.b, nom)
            self.b.Add(ni)
            self.nets[nom] = ni
        return self.nets[nom]

    def charger(self, comps, nets):
        for n in nets:            # including the "unconnected-(...)" of free pins, as KiCad does
            self.net(n)
        for ref, c in comps.items():
            if not c["empreinte"]:
                continue
            lib, nom = c["empreinte"].split(":")
            fp = pcbnew.FootprintLoad(FP_LOCALES.get(lib, os.path.join(FP_DIR, lib + ".pretty")), nom)
            fp.SetReference(ref)
            fp.SetValue(c["valeur"])
            fp.SetFPID(pcbnew.LIB_ID(lib, nom))
            fp.SetPath(pcbnew.KIID_PATH("/" + c["uuid"]))
            for pad in fp.Pads():
                n = c["broches"].get(pad.GetNumber())
                if n:
                    pad.SetNet(self.net(n))
            self.b.Add(fp)
            self.fps[ref] = fp

    def poser(self, ref, x, y, rot=0):
        fp = self.fps[ref]
        fp.SetPosition(v(x, y))
        fp.SetOrientationDegrees(rot)

    def contour(self, rayon=2.0):
        L, H, r = self.L, self.H, rayon
        segs = [((r, 0), (L - r, 0)), ((L, r), (L, H - r)), ((L - r, H), (r, H)), ((0, H - r), (0, r))]
        for a, b in segs:
            s = pcbnew.PCB_SHAPE(self.b, pcbnew.SHAPE_T_SEGMENT)
            s.SetStart(v(*a)); s.SetEnd(v(*b)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(pcbnew.FromMM(0.05))
            self.b.Add(s)
        # Corner arcs by three points (start, middle, end): no ambiguity on direction
        k = r * (1 - 0.5 ** 0.5)
        for (x0, y0), (xm, ym), (x1, y1) in (((0, r), (k, k), (r, 0)), ((L - r, 0), (L - k, k), (L, r)),
                                             ((L, H - r), (L - k, H - k), (L - r, H)), ((r, H), (k, H - k), (0, H - r))):
            s = pcbnew.PCB_SHAPE(self.b, pcbnew.SHAPE_T_ARC)
            s.SetArcGeometry(v(x0, y0), v(xm, ym), v(x1, y1))
            s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(pcbnew.FromMM(0.05))
            self.b.Add(s)

    def zone(self, net, couche, points, priorite=0, nom=""):
        z = pcbnew.ZONE(self.b)
        z.SetLayer(couche)
        z.SetNet(self.net(net))
        z.SetZoneName(nom or net)
        z.SetAssignedPriority(priorite)
        z.SetLocalClearance(pcbnew.FromMM(0.3))
        z.SetMinThickness(pcbnew.FromMM(0.25))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(pcbnew.FromMM(0.4))
        z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.5))
        o = z.Outline()
        o.NewOutline()
        for x, y in points:
            o.Append(v(x, y))
        o.Outline(0).SetClosed(True)
        self.b.Add(z)
        return z

    def texte(self, txt, x, y, taille=1.2, couche=pcbnew.F_SilkS, rot=0, epais=0.18):
        t = pcbnew.PCB_TEXT(self.b)
        t.SetText(txt)
        t.SetPosition(v(x, y))
        t.SetLayer(couche)
        t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(taille), pcbnew.FromMM(taille)))
        t.SetTextThickness(pcbnew.FromMM(epais))
        t.SetTextAngleDegrees(rot)
        self.b.Add(t)
        return t

    def piste(self, net, couche, points, largeur):
        for a, b in zip(points, points[1:]):
            t = pcbnew.PCB_TRACK(self.b)
            t.SetStart(v(*a)); t.SetEnd(v(*b)); t.SetWidth(pcbnew.FromMM(largeur)); t.SetLayer(couche)
            t.SetNet(self.net(net))
            self.b.Add(t)

    def via(self, net, x, y, diam=0.8, trou=0.4):
        w = pcbnew.PCB_VIA(self.b)
        w.SetPosition(v(x, y)); w.SetWidth(pcbnew.FromMM(diam)); w.SetDrill(pcbnew.FromMM(trou))
        w.SetNet(self.net(net))
        self.b.Add(w)

    def boite(self, ref):
        """Footprint outline (courtyard) in board coordinates."""
        fp = self.fps[ref]
        cy = fp.GetCourtyard(pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd)
        bb = cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox(False)
        return (pcbnew.ToMM(bb.GetLeft()) - OX, pcbnew.ToMM(bb.GetTop()) - OY,
                pcbnew.ToMM(bb.GetRight()) - OX, pcbnew.ToMM(bb.GetBottom()) - OY)

    def pad(self, ref, num):
        for p in self.fps[ref].Pads():
            if p.GetNumber() == num:
                q = p.GetPosition()
                return pcbnew.ToMM(q.x) - OX, pcbnew.ToMM(q.y) - OY
        raise KeyError(f"{ref}.{num}")
