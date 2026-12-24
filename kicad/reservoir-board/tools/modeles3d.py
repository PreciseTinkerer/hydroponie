# 3D models of the parts the KiCad 9 library does not have (3d/, see 3d/README.md).
#   python3 outils/modeles3d.py          regenerates the simplified STEP files and puts them on the board, without touching the routing
# Also called by outils/carte.py. The models are defined in the KiCad FOOTPRINT frame (origin, axes):
# zero offset and rotation, except the ESP32 (official Espressif model, offset as in its footprint).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from step3d import Modele

ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D3 = os.path.join(ICI, "3d")
NYLON, ETAIN, NOIR, METAL, CERAM, PTC = (0.93, 0.91, 0.84), (0.78, 0.78, 0.80), (0.12, 0.12, 0.13), (0.80, 0.81, 0.84), \
    (0.93, 0.93, 0.90), (0.80, 0.68, 0.30)


def vh_horizontal(n):
    """JST VH S{n}P-VH, side entry, 3.96 pitch: housing open toward the front (+y of footprint), bent pins."""
    m = Modele(f"JST_VH_S{n}P-VH_Horizontal")
    x0, x1 = -2.0, 3.96 * (n - 1) + 2.0          # width of the footprint F.Fab
    y0, y1, h = -2.05, 13.45, 9.4                 # back, front face, height (JST: 9.4 mm)
    m.boite(x0, y0, 0, x1, 2.6, h, NYLON)                        # solid back
    m.boite(x0, 2.6, 0, x1, y1, 1.4, NYLON)                      # bottom
    m.boite(x0, 2.6, h - 1.2, x1, y1, h, NYLON)                  # top
    m.boite(x0, 2.6, 1.4, x0 + 1.0, y1, h - 1.2, NYLON)          # sides
    m.boite(x1 - 1.0, 2.6, 1.4, x1, y1, h - 1.2, NYLON)
    m.boite(-0.6 + 0.0, 10.0, h, 3.96 * (n - 1) + 0.6, 12.0, h + 0.8, NYLON)   # locking ramp
    for k in range(n):
        x = 3.96 * k
        m.boite(x - 0.57, -0.57, -3.4, x + 0.57, 0.57, 4.6, ETAIN)          # vertical pin (goes through the board)
        m.boite(x - 0.57, 0.57, 3.46, x + 0.57, 10.5, 4.6, ETAIN)           # pin inside the housing
    return m


def usb_c_hro():
    """HRO TYPE-C-31-M-12: oblong shell 8.94 x 3.26, opening toward +y of footprint (front face at y = 3.7)."""
    m = Modele("USB_C_HRO_TYPE-C-31-M-12")
    m.oblong_y(0, 1.63, 8.94, 3.26, -3.7, 3.7, METAL)
    m.oblong_y(0, 1.63, 8.24, 2.56, 3.7, 3.75, NOIR)                     # opening
    m.boite(-3.3, 3.6, 1.33, 3.3, 3.8, 1.93, (0.15, 0.15, 0.6))          # tongue
    for x, y in ((-4.32, -3.13), (4.32, -3.13), (-4.32, 1.05), (4.32, 1.05)):
        m.boite(x - 0.3, y - 0.6, -1.6, x + 0.3, y + 0.6, 0.6, METAL)     # shell legs
    for x in (-3.25, -2.45, -1.75, -1.25, -0.75, -0.25, 0.25, 0.75, 1.25, 1.75, 2.45, 3.25):
        m.boite(x - 0.12, -4.6, 0, x + 0.12, -3.7, 0.15, ETAIN)           # SMD contacts
    return m


def ts1187a():
    """XKB TS-1187A-B-A-B: 5.1 x 5.1 x 1.5, round button, 4 pins."""
    m = Modele("SW_XKB_TS-1187A")
    m.boite(-2.55, -2.55, 0, 2.55, 2.55, 0.8, NOIR)
    m.boite(-2.55, -2.55, 0.8, 2.55, 2.55, 1.0, METAL)
    m.cylindre(0, 0, 1.3, 1.0, 1.5, NOIR)
    for x, y in ((-3.0, -1.88), (3.0, -1.88), (-3.0, 1.88), (3.0, 1.88)):
        xa, xb = (x - 0.6, -2.55) if x < 0 else (2.55, x + 0.6)
        m.boite(xa, y - 0.35, 0, xb, y + 0.35, 0.2, ETAIN)
    return m


def ts1088():
    """XUNPU TS-1088-AR02016: 3.9 x 3.0, 2.0 high including the button (round button 1.8), 2 side pins (5.0 overall)."""
    m = Modele("SW_XUNPU_TS-1088")
    m.boite(-1.95, -1.5, 0, 1.95, 1.5, 1.2, NOIR)
    m.boite(-1.95, -1.5, 1.2, 1.95, 1.5, 1.5, METAL)
    m.cylindre(0, 0, 0.9, 1.5, 2.0, NOIR)
    for x0, x1 in ((-2.5, -1.95), (1.95, 2.5)):
        m.boite(x0, -0.75, 0, x1, 0.75, 0.2, ETAIN)
    return m


def fusible(nom, longueur, largeur, hauteur, embout, couleur):
    """Body between two metal end caps, along x (pad axis)."""
    m = Modele(nom)
    a = longueur / 2
    m.boite(-a + embout, -largeur / 2, 0, a - embout, largeur / 2, hauteur, couleur)
    m.boite(-a, -largeur / 2, 0, -a + embout, largeur / 2, hauteur, METAL)
    m.boite(a - embout, -largeur / 2, 0, a, largeur / 2, hauteur, METAL)
    return m


# footprint -> (file, xyz offset, xyz rotation, generator or None for a supplied file)
MODELES = {
    "JST_VH_S2P-VH_1x02_P3.96mm_Horizontal": ("JST_VH_S2P-VH_Horizontal.step", (0, 0, 0), (0, 0, 0), lambda: vh_horizontal(2)),
    "USB_C_Receptacle_HRO_TYPE-C-31-M-12": ("USB_C_HRO_TYPE-C-31-M-12.step", (0, 0, 0), (0, 0, 0), usb_c_hro),
    "SW_Push_1P1T_XKB_TS-1187A": ("SW_XKB_TS-1187A.step", (0, 0, 0), (0, 0, 0), ts1187a),
    "SW_XUNPU_TS-1088": ("SW_XUNPU_TS-1088.step", (0, 0, 0), (0, 0, 0), ts1088),
    "Fuse_Littelfuse-NANO2-451_453": ("Fuse_2410_JFC2410.step", (0, 0, 0), (0, 0, 0),
                                      lambda: fusible("Fuse_2410_JFC2410", 6.1, 2.5, 2.5, 0.9, CERAM)),
    "Fuse_1812_4532Metric": ("PTC_1812.step", (0, 0, 0), (0, 0, 0), lambda: fusible("PTC_1812", 4.5, 3.2, 1.2, 0.5, PTC)),
    "Fuse_2920_7451Metric": ("PTC_2920.step", (0, 0, 0), (0, 0, 0), lambda: fusible("PTC_2920", 7.4, 5.1, 1.6, 0.7, PTC)),
    # Espressif (kicad-libraries, CC-BY-SA 4.0): model origin at the module corner; their footprint is offset by
    # 2.7 mm downward compared with the KiCad one (pin 1 at y = -1.3 versus -4.0), hence y = -8.3 + 2.7. Their z = 0.5
    # made the module float (2.48 mm high, 2.4 in the datasheet): 0 here.
    "ESP32-C6-MINI-1": ("ESP32-C6-MINI-1.step", (-6.55, -5.6, 0.0), (0, 0, 0), None),
}


def generer():
    os.makedirs(D3, exist_ok=True)
    for empreinte, (fichier, _, _, gen) in MODELES.items():
        if gen:
            gen().ecrire(os.path.join(D3, fichier))


def appliquer(board):
    import pcbnew
    poses = 0
    for fp in board.GetFootprints():
        nom = fp.GetFPID().GetUniStringLibItemName()
        if nom not in MODELES:
            continue
        fichier, dec, rot, _ = MODELES[nom]
        modeles = fp.Models()
        modeles.clear()
        m = pcbnew.FP_3DMODEL()
        m.m_Filename = "${KIPRJMOD}/3d/" + fichier
        m.m_Offset = pcbnew.VECTOR3D(*dec)
        m.m_Rotation = pcbnew.VECTOR3D(*rot)
        m.m_Scale = pcbnew.VECTOR3D(1, 1, 1)
        modeles.push_back(m)
        poses += 1
    return poses


if __name__ == "__main__":
    import pcbnew
    generer()
    PCB = os.path.join(ICI, "reservoir-board.kicad_pcb")
    b = pcbnew.LoadBoard(PCB)
    print(f"{appliquer(b)} empreintes equipees d'un modele 3D")
    pcbnew.SaveBoard(PCB, b)
