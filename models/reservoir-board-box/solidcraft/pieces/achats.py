# Parts of the 3D view, never printed, in the box frame: e-paper screen (ecran_place()), blocks of the components
# missing from the KiCad 3D view (blocs_place(): L1, Q1) and the magnets (aimants_place()). The board itself is
# travail/carte.glb, exported by KiCad (outils/carte_ref.sh).
from sc import *
import param as P

def a_part(pc, sk, h, nom):
    """Extrusion of one more body, separate from the first, in the same part (SolidCraft does not join them)."""
    pc.cmd("solid.extrude", _controle="fonction", sketch=sk, distance=num(h), operation="new", name=pc._nom(nom), body_name=nom)
    pc.autres_corps.append(nom)

def ecran():
    """WeAct 2.13" module: PCB (ribbon cable notch removed), glass panel, connector on the back, plug included."""
    pc = Piece("ecran", "Ecran", "#1B1B1B", qualite="standard")
    x0, y0, z1, z0 = P.ep_x0, P.ep_y0, P.ep_z1, P.ep_z0
    e = pc.esquisse("Circuit", plan_xy(z0)); e.rect(x0, y0, x0 + P.ep_b[0], y0 + P.ep_b[1])
    pc.protrusion(e.finir(), P.ep_pcb_t, nom="Circuit")
    e = pc.esquisse("Echancrure", plan_xy(z0 - 1))
    e.rect(x0 + P.ep_ech[0], y0 + P.ep_ech[1], x0 + P.ep_b[0] + 1, y0 + P.ep_ech[2])
    pc.cavite(e.finir(), P.ep_pcb_t + 2, inverse=True, nom="Echancrure")
    e = pc.esquisse("Dalle", plan_xy(z1)); e.rect(x0 + P.ep_verre_x[0], y0 + 0.4, x0 + P.ep_verre_x[1], y0 + P.ep_b[1] - 0.4)
    pc.protrusion(e.finir(), P.ep_verre_t, nom="Dalle")
    c = P.ep_conn
    e = pc.esquisse("Connecteur", plan_xy(z0)); e.rect(x0 + c[0], y0 + c[1], x0 + c[2], y0 + c[3])
    pc.protrusion(e.finir(), c[4], inverse=True, nom="Connecteur")
    return pc

def blocs():
    """Blocks of L1 and Q1 above the PCB (envelopes from ref/carte.py), missing from the KiCad 3D view."""
    pc = Piece("blocs", "Blocs", "#2E7D4F", qualite="standard")
    for i, r in enumerate(P.carte_sans_maillage):
        c = P.carte_boite(r); z = P.z_carte + max(c[3], 0)
        e = pc.esquisse(r, plan_xy(z)); e.rect(c[1], c[2], c[4], c[5])
        if i == 0:
            pc.titre = r; pc.protrusion(e.finir(), c[6] - max(c[3], 0), nom=r)
        else:
            a_part(pc, e.finir(), c[6] - max(c[3], 0), r)
    return pc

def aimants():
    """19 x 9 x 4.6 magnets in their pockets, on the bottom skin."""
    pc = Piece("aimants", "Aimant_1", "#C0C0C0", qualite="standard")
    for i, m in enumerate(P.mag_pos):
        e = pc.esquisse("Aimant_%d" % (i + 1), plan_xy(P.mag_peau))
        e.rect(m[0] - P.mag[0]/2, m[1] - P.mag[1]/2, m[0] + P.mag[0]/2, m[1] + P.mag[1]/2)
        if i == 0: pc.protrusion(e.finir(), P.mag[2], nom="Aimant_1")
        else: a_part(pc, e.finir(), P.mag[2], "Aimant_%d" % (i + 1))
    return pc

def construire():
    return [ecran(), blocs(), aimants()]
