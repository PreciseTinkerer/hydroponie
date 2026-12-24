# Dimensions of the level box v2: source of the box since 19/11/2026 (SolidCraft rework of boite_niveau_v2.scad,
# same names, same formulas; last .scad: commit 34f86e9, removed from the repo after the fidelity measurement). Reworked on
# 21/11/2026 from the .scad of the carte-puissance-gauche branch (90 x 50 board, 13-14/11/2026; last: commit 41abf0d).
# Box frame (the one of the board and of the *_place parts): X to the right (0 at the left PCB edge), Y to
# the back (0 at the top PCB edge, -50 at the connector edge: -Y = front face), Z up from the underside.
# Board dimensions: ref/carte.py, written by outils/carte_ref.py from the KiCad board.
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ref"))
from carte import carte_l, carte_h, carte_t, carte_r, carte_trous, carte_composants, carte_pattes, carte_sans_maillage, carte_boite

def rnd(x):
    """OpenSCAD round() (the C one: half away from zero), not the Python one (half to even)."""
    return math.copysign(math.floor(abs(x) + 0.5), x)

# ---------- Board mounting ----------
t_fond = 2; pied = 4
z_dessous = t_fond + pied; z_carte = z_dessous + carte_t       # 6; 7.6: PCB top, z = 0 of ref/carte
pied_d = 6.5; vis_carte = 2.2                                 # M2.6 x 6 self-tapping screw, 2.2 pilot hole
vis_tete = [5, 1.8]                                             # M2.6 pan head

# ---------- Shell ----------
t_par = 1.5; r_in = 2; chanf = 1
comp_x0 = min(c[1] for c in carte_composants); comp_x1 = max(c[4] for c in carte_composants)
comp_y0 = min(c[2] for c in carte_composants); comp_y1 = max(c[5] for c in carte_composants)   # 5.4: ESP32 antenna
comp_h = max(c[6] for c in carte_composants)
pose = [-1.45, 1.4]                                             # to the left and to the back, then diagonally into place
jeu_g = 0.95 - pose[0]; jeu_av = 0.3; jeu_d = 0.3; jeu_ar = comp_y1 + pose[1] + 1.0
cav = [-jeu_g, -carte_h - jeu_av, carte_l + jeu_d, jeu_ar]     # x0 y0 x1 y1

# ---------- Snap-fit lid (shared module couvercle.py) ----------
ep_couv = 2
lip_t = 1.2; lip_h = 4; lip_fit = 0.15
bead_d = 0.4; gorge_p = 0.45; gorge_l = 0.8; bead_l = 0.6; entree = 0.5
j7_fiche = 9.8; coude = 5                                       # XHP-8 plug of J7 (under the screen); room for the wire bend
hz = max(math.ceil((z_carte + comp_h + lip_h + 0.5) * 2) / 2,
         math.ceil((z_carte + j7_fiche + coude + 1.6 + 1.2 + 0.3) * 2) / 2)   # 25.5: joint
cav_l = cav[2] - cav[0]; cav_w = cav[3] - cav[1]                # 92.7; 58.1
bourrelets_ar = [[cav[0] + 8, cav[0] + 30], [cav[0] + cav_l/2 - 12, cav[0] + cav_l/2 + 12], [cav[2] - 30, cav[2] - 8]]
bourrelets_g = [[cav[1] + 8, cav[1] + 25], [cav[3] - 25, cav[3] - 8]]
bourrelets_d = [[cav[1] + 8, -23], [-5, cav[3] - 6]]           # none in line with the USB-C
encoche_x = cav[0] + cav_l/2
groove_z = hz - lip_h/2                                         # 23.5

# ---------- Connectors ----------
prises = [["J1", "24 V", 0], ["J8", "VALVE", 0], ["J9", "PUMP", 0], ["J3", "PROBE", 0], ["J5", "HIGH", 0],
          ["J4", "LOW", 0], ["J6", "TEMP", 0]]
jeu_p = 0.4
vh_fiche_h = 11.0
usb_r = [8.94, 3.26]; usb_clear = [0.8, 0.8]
chanf_droit = 0.4; chanf_c = t_par - chanf_droit               # cutout chamfer: straight outer edge; widening
noms_t = 2.4; noms_p = 0.6
nom_police = "/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Bold.ttf"   # Liberation Sans Narrow:style=Bold
noms_z = 3.5

# ---------- Magnets ----------
mag = [19, 9, 4.6]; mag_jeu = [0.5, 0.5, 0.4]; mag_peau = 0.6; mag_paroi = 1.45; mag_serrage = 0.08
mag_pos = [[13, -28.6], [45, -33.1], [70, -33.1]]
mag_h = mag_peau + mag[2] + mag_jeu[2]                          # 5.6: top of the base
assert mag_h <= z_dessous - 0.3, "aimants : socle trop haut sous la carte"

# ---------- WeAct 2.13" e-paper screen ----------
ep_b = [72, 30]; ep_pcb_t = 1.6; ep_verre_x = [6.45, 65.75]; ep_verre_t = 1.2
ep_aa = [9.15, 3.15, 48.55, 23.70]
ep_conn = [19, 7, 25, 23, 4.5]
ep_ech = [68.5, 7.5, 22.5]
ep_x0 = rnd((cav[0] + cav_l/2 - ep_aa[0] - ep_aa[2]/2) * 20) / 20     # 10.55
ep_y0 = min(rnd((cav[1] + cav_w/2 - ep_aa[1] - ep_aa[3]/2) * 20) / 20,
            math.floor((cav[3] - lip_fit - lip_t - 0.5 - ep_b[1] - 13) * 20 - 0.01) / 20)   # -37.1 (13: ep_pose)
ep_jeu_verre = 0.3
ep_z1 = hz - ep_jeu_verre - ep_verre_t; ep_z0 = ep_z1 - ep_pcb_t      # 24; 22.4
joue_t = 2.4; joue_rail = 1.0; joue_jeu = 0.4; joue_fente = 0.2; joue_dessous = 1.2; joue_butee = 0.3
joue_prise = 12; ep_pose = 13
fen_marge = 0.5; fen_droit = 0.6
led_r = [3, 1.8]
assert ep_pose >= joue_prise + 0.5, "ecran : pose sur le rebord des joues"
assert ep_y0 + ep_pose + ep_b[1] <= cav[3] - lip_fit - lip_t - 0.5, "ecran : decale, il touche la levre arriere"

def centre(r):
    c = carte_boite(r)
    return [(c[1] + c[4]) / 2, (c[2] + c[5]) / 2]

# Dimensions for the 3D view ("vue3d" part of the former .scad): vue3d.sh turns them into travail/vue3d/vue.json
def vue():
    return {"version": "v2",
            "boite": [cav_l + 2*t_par, cav_w + 2*t_par, hz + ep_couv],
            "cavite": cav, "joint": hz, "z_carte": z_carte,
            "prises": [[p[1], centre(p[0])[0]] for p in prises],
            "ecran": [ep_x0, ep_y0, ep_z1],
            "coupe": [66.96, -15],
            "aimants": [len(mag_pos), mag],
            "vis": [len(carte_trous), "M2,6 × 6"],
            "paroi": t_par}
