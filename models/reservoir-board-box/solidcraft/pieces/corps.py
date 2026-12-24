# Body of the level box v2 (OpenSCAD corps_place()), in the box frame: shell chamfered underneath,
# cavity, lid beads, board standoffs and pilot holes, magnet bases and pockets (chamfered
# entry, 4 ribs each), cutouts for the 7 connectors, the USB-C and the LED (chamfered at 45 deg from the inner
# face), engraved names, lip entry chamfer, opening notch. The OpenSCAD overlaps e (0.01 mm) are not kept: the shapes touch.
import math
from sc import *
from gravure import mesurer, graver
import param as P
from pieces.commun import cav2d, plan_ext
from modules import couvercle

def plan_xz_av(y):
    """Vertical plane y = const, normal -Y (toward the front face): (u, v) = (X, Z)."""
    return plc((0, y, 0), (1, 0, 0), (0, 0, 1))

def plan_zx_g(y):
    """Vertical plane y = const, normal +Y: (u, v) = (Z, X)."""
    return plc((0, y, 0), (0, 0, 1), (1, 0, 0))

def construire():
    pc = Piece("corps", "Corps", "#4682B4")
    x0, y0, x1, y1 = P.cav
    # --- shell, bottom chamfer ---
    e = pc.esquisse("Enveloppe", plan_xy(0)); plan_ext(e)
    pc.protrusion(e.finir(), P.hz, nom="Enveloppe")
    pc.chanfrein([(P.encoche_x, y0 - P.t_par, 0)], P.chanf, nom="Chanfrein_dessous")
    # --- cavity ---
    e = pc.esquisse("Cavite", plan_xy(P.t_fond)); cav2d(e)
    pc.cavite(e.finir(), P.hz - P.t_fond + 1, inverse=True, nom="Cavite")
    # --- beads (shared module): back wall along X, left and right walls along Y ---
    def penta(w, s): return couvercle.profil_bourrelet(P, w, s, P.groove_z)
    for k, (a, b) in enumerate(P.bourrelets_ar):
        e = pc.esquisse("Bourrelet_ar%d" % (k + 1), plan_yz(a))          # (u, v) = (Y, Z), normal +X
        e.polygone(penta(y1, -1))
        pc.protrusion(e.finir(), b - a, nom="Bourrelet_ar%d" % (k + 1))
    for cote, x, s, segs in (("g", x0, 1, P.bourrelets_g), ("d", x1, -1, P.bourrelets_d)):
        for k, (a, b) in enumerate(segs):
            e = pc.esquisse("Bourrelet_%s%d" % (cote, k + 1), plan_zx_g(a))   # (u, v) = (Z, X), normal +Y
            e.polygone([(h, n) for n, h in penta(x, s)])
            pc.protrusion(e.finir(), b - a, nom="Bourrelet_%s%d" % (cote, k + 1))
    # --- board standoffs, magnet bases ---
    e = pc.esquisse("Pieds", plan_xy(P.t_fond))
    for t in P.carte_trous: e.cercle(t, P.pied_d/2)
    pc.protrusion(e.finir(), P.pied, nom="Pieds")
    sx, sy = P.mag[0] + P.mag_jeu[0] + 2*P.mag_paroi, P.mag[1] + P.mag_jeu[1] + 2*P.mag_paroi
    e = pc.esquisse("Socles_aimants", plan_xy(P.t_fond))
    for m in P.mag_pos: e.rect(m[0] - sx/2, m[1] - sy/2, m[0] + sx/2, m[1] + sy/2)
    pc.protrusion(e.finir(), P.mag_h - P.t_fond, nom="Socles_aimants")
    # --- pilot holes for the board screws, from z = 1 to above the standoffs ---
    e = pc.esquisse("Avant_trous", plan_xy(1))
    for t in P.carte_trous: e.cercle(t, P.vis_carte/2)
    pc.cavite(e.finir(), P.pied + P.t_fond, inverse=True, nom="Avant_trous")
    # --- magnet pockets, entry chamfered at 45 deg over 0.4 (extended above the base, into empty space) ---
    lx, ly = P.mag[0] + P.mag_jeu[0], P.mag[1] + P.mag_jeu[1]
    e = pc.esquisse("Logements_aimants", plan_xy(P.mag_peau))
    for m in P.mag_pos: e.rect(m[0] - lx/2, m[1] - ly/2, m[0] + lx/2, m[1] + ly/2)
    pc.cavite(e.finir(), P.mag_h, inverse=True, nom="Logements_aimants")
    e = pc.esquisse("Entree_aimants", plan_xy(P.mag_h - 0.4))
    for m in P.mag_pos: e.rect(m[0] - lx/2, m[1] - ly/2, m[0] + lx/2, m[1] + ly/2)
    pc.cavite(e.finir(), 0.8, inverse=True, depouille=45, coins="preserve_curvature", nom="Entree_aimants")
    # --- connector cutouts in the front face (from 1 outside to 1 inside the cavity), USB-C and LED in the right wall ---
    av = []                                                             # (reference, (x0, z0, x1, z1)) of the connectors
    e = pc.esquisse("Prises", plan_xz_av(y0 - P.t_par - 1))
    for p in P.prises:
        c = P.carte_boite(p[0])
        r = (c[1] - P.jeu_p, P.z_carte - 0.2, c[4] + P.jeu_p, P.z_carte + max(c[6] + P.jeu_p, P.vh_fiche_h if c[6] > 8 else 0))
        e.rect(*r); av.append((p[0], r))
    pc.cavite(e.finir(), P.t_par + 2, nom="Prises")
    c, u = P.centre("J2"), P.carte_boite("J2")
    zu = P.z_carte + u[6]/2 - (P.usb_r[1] + P.usb_clear[1])/2
    yu = c[1] - (P.usb_r[0] + P.usb_clear[0])/2
    usb = (yu, zu, yu + P.usb_r[0] + P.usb_clear[0], zu + P.usb_r[1] + P.usb_clear[1])   # (y0, z0, y1, z1)
    e = pc.esquisse("USB_C", plan_yz(x1 + P.t_par + 1)); e.rect(*usb)  # (u, v) = (Y, Z), normal +X
    pc.cavite(e.finir(), P.t_par + 2, nom="USB_C")
    c = P.centre("D5")
    led = (c[1] - P.led_r[0]/2, P.z_carte - 0.2, c[1] + P.led_r[0]/2, P.z_carte - 0.2 + P.led_r[1])
    e = pc.esquisse("LED", plan_yz(x1 + P.t_par + 1)); e.rect(*led)
    pc.cavite(e.finir(), P.t_par + 2, nom="LED")
    # --- cutout chamfers (OpenSCAD decoupe_chanfrein): the cutout, at chanf_droit from the outer face,
    # widens at 45 deg toward the cavity up to 1 beyond the inner face; one cut per cutout, neighbouring
    # chamfers meeting at a sharp edge ---
    for ref, (a0, b0, a1, b1) in av:
        e = pc.esquisse("Chanfrein_" + ref, plan_zx_g(y0 - P.chanf_c))     # (u, v) = (Z, X), normal +Y
        e.rect(b0, a0, b1, a1)
        pc.cavite(e.finir(), P.chanf_c + 1, inverse=True, depouille=45, coins="preserve_curvature", nom="Chanfrein_" + ref)
    for nom, (a0, b0, a1, b1) in (("USB_C", usb), ("LED", led)):
        e = pc.esquisse("Chanfrein_" + nom, plan_zy(x1 + P.chanf_c))       # (u, v) = (Z, Y), normal -X
        e.rect(b0, a0, b1, a1)
        pc.cavite(e.finir(), P.chanf_c + 1, inverse=True, depouille=45, coins="preserve_curvature", nom="Chanfrein_" + nom)
    # --- engraved names under the cutouts (front face) and USB (right wall), letter by letter at the OpenSCAD positions ---
    mes = mesurer([p[1] for p in P.prises] + ["USB"], P.nom_police)
    graves = [(p[1], plc((P.centre(p[0])[0] + p[2], y0 - P.t_par - 1, P.noms_z), (1, 0, 0), (0, 0, 1))) for p in P.prises]
    graves.append(("USB", plc((x1 + P.t_par + 1, P.centre("J2")[1], P.noms_z), (0, 1, 0), (0, 0, 1))))
    for i, (nom, plan) in enumerate(graves):
        e = pc.esquisse("Nom_%d" % (i + 1), plan)                      # normal pointing outward
        h, db, dl = graver(e, nom, P.noms_t, P.nom_police, mes, halign="center", valign="center")
        print("  %s : hauteur %.5f, lignes de base a %.1e pres, largeurs a %.1e pres" % (nom, h, db, dl))
        pc.cavite(e.finir(), 1 + P.noms_p, nom="Nom_%d" % (i + 1))
    # --- lip entry chamfer (shared module), screwdriver opening notch, back wall ---
    couvercle.entree_levre(pc, P, plan_xy, cav2d, P.hz)
    e = pc.esquisse("Encoche", plan_zx_g(y1 - 0.5))
    e.rect(P.hz - 1, P.encoche_x - 5, P.hz + 1, P.encoche_x + 5)
    pc.cavite(e.finir(), P.t_par + 1.5, inverse=True, nom="Encoche")
    # --- magnet ribs: 4 per pocket, d 0.6, bite of mag_serrage, sloped tip over 0.6 ---
    cotes = [(m[0] + sx_ * P.mag[0]/4, m[1] + sy_ * (P.mag[1]/2 - P.mag_serrage + 0.3))
             for m in P.mag_pos for sx_ in (-1, 1) for sy_ in (-1, 1)]
    e = pc.esquisse("Cotes_aimants", plan_xy(P.mag_peau))
    for c in cotes: e.cercle(c, 0.3)
    pc.protrusion(e.finir(), P.mag[2] - 0.6, nom="Cotes_aimants")
    e = pc.esquisse("Pointes_cotes", plan_xy(P.mag_peau + P.mag[2] - 0.6))
    for c in cotes: e.cercle(c, 0.3)
    pc.protrusion(e.finir(), 0.6, depouille=-math.degrees(math.atan(0.25 / 0.6)), nom="Pointes_cotes")
    return [pc]
