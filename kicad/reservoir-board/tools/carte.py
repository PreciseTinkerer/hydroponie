# Reservoir board v2 "niveau-pression": component placement, outline, ground planes, texts.
# Writes reservoir-board.kicad_pcb from the schematic netlist. The board is GENERATED: edit this file.
#   python3 outils/carte.py
# Coordinates in mm, origin at the top left corner, x to the right, y down. Rotation in degrees, counterclockwise
# on screen. Rotation 0 of a 2-pin part: pin 1 on the left; 90: pin 1 at the bottom.
import math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew
from kpcb import Carte, netlist, net_repere, REPERES, OX as c_ox, OY as c_oy
import modeles3d

ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(ICI, "travail")
os.makedirs(T, exist_ok=True)
subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadsexpr", "-o", os.path.join(T, "net.net"),
                os.path.join(ICI, "reservoir-board.kicad_sch")], check=True, capture_output=True)
comps, nets = netlist(os.path.join(T, "net.net"))

L, H = 90.0, 50.0       # 11/11/2026: 90 mm, connector row centred (100 x 65 from 05/11/2026 to 10/11/2026)
c = Carte(L, H)
# 4 layers (decided 04/11/2026, confirmed 10/11/2026 after the 2-layer trial): signals on the outer faces, two inner
# ground planes, declared "power". Standard JLC stackup, 1.6 mm, 1 oz copper outside and 0.5 oz inside.
# All parts on top. Routing fully by hand (router.py), no autorouter.
c.b.SetCopperLayerCount(4)
for couche in (pcbnew.In1_Cu, pcbnew.In2_Cu):
    c.b.SetLayerType(couche, pcbnew.LT_POWER)
c.charger(comps, nets)
c.contour(2.0)

# ---------------------------------------------------------------------------------------------------------------
# Placement (90 x 50 board, 12/11/2026). Bottom edge: the connectors, power on the left (24 V, valve, pump), sensors on
# the right. Top edge: buck on the left, ESP32 in the middle, antenna OUTSIDE the board (5.45 mm). USB-C on the short right side.
# Left: power (ground GNDPWR); right: measurement, ESP32 (ground GND); NT1 at the bottom of the measurement pocket, on B.Cu.
# ---------------------------------------------------------------------------------------------------------------
# Connectors: front face DEBORD mm beyond the bottom edge, like the XIAO USB-C (04/11/2026): it goes into the box
# wall, the plug no longer has to pass through it. Front faces: XH at 9.25 from the pin row, VH at 13.45.
DEBORD = 1.3
XH_Y, VH_Y = H + DEBORD - 9.25, H + DEBORD - 13.45   # pin row
# Spacing (05/11/2026, the author: at least 2 mm of material between two box cutouts, each being the connector + 0.25 on
# each side). Bodies: XH 12.4 wide (from x - 2.45 to x + 9.95), VH 7.96 (from x - 2.0 to x + 5.96). Pitch of 15 (XH, 2.1
# wall) and 10.5 (VH, 2.04); SONDE / POMPE 14.6 (2.15). Row centred on the board, from 5.55 to 94.56.
XH_X = [5.46 + 15.0 * k for k in range(4)]   # 11/11/2026: connector row centred on the 90 mm (3.01 on each side)             # J5 HAUT, J4 BAS, J6 TEMP, J3 SONDE
# SONDE as XH 2P and TEMP as XH 3P (06/11/2026, the author: the exact number of wires): same pitch, narrower connectors (2P:
# 7.4 wide, from x - 2.45 to x + 4.95; 3P: 9.9). TEMP shifted by one pitch (its pin 1, DATA, where pin 2 was): DATA, GND
# and 3.3 V stay in place, routing around them unchanged.
VH_X = [XH_X[3] + 14.6 + 10.5 * k for k in range(3)]  # J9 POMPE, J8 VANNE, J1 24 V
# 10/11/2026: ECART mm between the bodies of two neighbouring connectors (wall = ECART - 0.5); J5 stays
# in place, the others (and the group of parts right above them) close up to the left. Body widths above
CORPS = [("J1", 2.0, 5.96), ("J8", 2.0, 5.96), ("J9", 2.0, 5.96), ("J3", 2.45, 4.95), ("J5", 2.45, 9.95), ("J4", 2.45, 9.95),
         ("J6", 2.45, 7.45)]   # 12/11/2026: SONDE (J3) against POMPE   # 11/11/2026: power on the left, 24 V on the outside
ECART = 3.0      # 3 mm in the end (10/11/2026), instead of 2.5
PX, _bord = {}, (L - sum(_g + _d for _r, _g, _d in CORPS) - ECART * (len(CORPS) - 1)) / 2 - ECART   # centred row
for _r, _g, _d in CORPS:
    PX[_r] = round(_bord + ECART + _g, 3)
    _bord = PX[_r] + _d
P = {
    # Bottom edge connectors
    "J5": (PX["J5"], XH_Y, 0), "J4": (PX["J4"], XH_Y, 0), "J6": (PX["J6"], XH_Y, 0), "J3": (PX["J3"], XH_Y, 0),
    "J9": (PX["J9"], VH_Y, 0), "J8": (PX["J8"], VH_Y, 0), "J1": (PX["J1"], VH_Y, 0),
    # Mounting (12/11/2026): M2.6 x 6 self-tapping screws into the box feet (pilot hole 2.2); 3.0
    # non-plated hole, 3 mm free of parts and copper around (domed head ~5). Bottom corners taken by the connectors: the
    # bottom is held by the front face
    "H1": (12.9, 17.7, 0), "H2": (82.6, 3.5, 0), "H3": (86.2, 29.1, 0),   # 3 are enough (12/11/2026)
    # ESP32 and its surroundings
    "U5": (51.46, 5.6, 0),          # module in the middle of the top edge, antenna outside the board (5.45 mm)
    "C14": (41.28, 2.45, 90), "C13": (37.9, 3.3, 180),   # decoupling right at pin 3 (3.3 V), left of the module
    # EN: R7 next to the RESET button, below the measurement corridor (10/11/2026). The EN pin is in the pocket closed
    # by the USB, left of the module: it leaves from underneath. C12 stays near the pin (18 mm of track, 43 when
    # it was at the button: Espressif wants this capacitor close to EN), in the pocket, on a via of the EN line
    "R7": (37.4, 8.175, 90), "C12": (38.97, 7.98, 270),     # EN: RC next to the RESET button, on the EN drop
    # R9: pull resistor of IO8, under the module. R8, pull resistor of BOOT, next to the BOOT button and the 3.3 V trunk (10/11/2026: under
    # the module, its 3.3 V pin blocked the BOOT exit)
    "R9": (54.66, 14.8, 90), "R8": (56.26, 14.8, 90),     # under IO8 / IO9
    # Status LED near the RIGHT edge, above the USB-C: seen through a window in the right wall of the box. 0805
    # top-emitting (no side LED as Basic or Preferred at JLC). R10 and D5 upright in a column, R10 at
    # the top, its signal comes from the left (screw H2); anode at the top, cathode at the bottom, ground through a via beside it
    "R10": (88.25, 2.78, 270), "D5": (88.25, 6.1, 90),   # D5 under R10, pads 1 mm from the right edge (review 3: 0.35; 2.2 too far from the window)
    # Buttons (10/11/2026): they blocked the measurement corridor (y = 27 to 30). RESET at the old place of the 12 V,
    # BOOT in the centre, under the display connector
    "SW1": (33.5, 7.35, 180), "SW2": (60.13, 13.98, 0),
    # Measurement filter capacitors CLOSE to the ESP32 (05/11/2026, internal ADC): the resistor stays near the
    # source, the capacitor holds the pin. Under their pins.
    # 10/11/2026: order from left to right = order of the corridor lines, from bottom to top (12 V, loop, 24 V, pump,
    # valve): each line drops from its capacitor and leaves to the right without crossing another one
    # Row 1 mm further from the USB lines: ONEWIRE comes back down onto it in this corridor (x = 12.4)
    "C16": (47.46, 14.8, 270), "C29": (41.28, 8, 180), "C27": (41.28, 5.58, 270),     # under their pins (IO0, IO1, IO6)
    "C17": (45.86, 14.8, 270), "C32": (49.06, 14.8, 270),                              # on the 24 V and 12 V drops
    # Pull resistors to ground on the commands (valve, pump), close to the ESP32, each on the free side of its track:
    # R29 under CMD_VALVE (y = 23); R41 straddles CMD_VALVE, which runs between its pads: pin 1 on CMD_PUMP
    # (y = 22.2), pin 2 to ground
    "R29": (23.69, 21.6, 0), "R41": (31.05, 21.6, 0),
    # USB-C, short right side
    "J2": (L - 3.7 + DEBORD, 15, 90), "R5": (79.7, 16.25, 180), "R6": (79.7, 13.25, 180),   # on the CC1 / CC2 rows of the connector; R5 and R6 under the connector, as originally
    "C31": (79.22, 17.86, 180),       # on the top VBUS row of the connector, above R5 (as originally)
    # 3.3 V: C8, 10 uF for the board (no more AP2112K, 05/11/2026)
    "C8": (72.695, 24.34, 0),     # 3.3 V: in a column under C25, right of J7
    # Display, top edge
    "J7": (66.96, 22.5, 90),  "C25": (72.52, 22.5, 0),     # J7 rotated, pins in a column right of the module, in pin order
    # Measurement 24 V row (10/11/2026), y = 36.54: pins 1 of R11, R13 (loop), R44 (12 V) and R17 (24 V divider)
    # aligned, fed from the right from the U8 pad. R44 and R17 above the row, the loop below
    "R17": (37.515, 25.02, 180), "R18": (37.515, 23.43, 0),   # R18 tight against R17 (24 V divider), ADC_24V in a column
    # 4-20 mA loop, above SONDE
    # 300 ohms 1206 in parallel pairs (05/11/2026, instead of the 2512s): R13 // R11, R14 // R12, shunt R15 // R30
    "R13": (36.8775, 29.4, 180), "R11": (36.8775, 31.8, 180), "R14": (36.8775, 34.2, 0), "R12": (36.8775, 36.6, 0),
    # loop lying flat (10/11/2026): 24 V right of R13 / R11 (x = 53), common node on the left (x = 50.075),
    # R14 / R12 to J3.1 on the right (x = 53, right above the connector)
    "R15": (42.1525, 36.6, 0), "R30": (42.1525, 34.2, 0), "R16": (40.84, 31.5, 90),   # J3.2, R15.1, R30.1 and R16.1 on one vertical line (x = 55.5)
    # DS18B20, above TEMP
    # R23 / C24 (sensor 3.3 V) right of D8 / R24 (10/11/2026), in line above pin 3 (3.3 V):
    # R25 -> R23 -> C24 -> J6.3 straight; no more crossing with the data line, on the left
    "R23": (84.54, 34.1, 270), "C24": (85.315, 36.6, 0), "D8": (78.49, 36.6, 180), "R24": (78.715, 34.82, 180), "R25": (78.715, 33.26, 180),   # data: J6.1, D8.1, on one vertical line (x = 40.5); R24 rotated by 180, D8 / R24 / R25 touching
    # XKC: BAS above J4, HAUT above J5
    "C19": (63.365, 36.6, 180), "D6": (67.69, 36.6, 0), "JP1": (72.29, 36.6, 0),   # right above the pins of J4 # Group R19 / C18 / R20 rotated as a block, like the HAUT one (10/11/2026): same shape, 14 mm to the right
    "R19": (67.915, 34.15, 0), "C18": (69.515, 32.55, 0),     # stacked under R20: node pins on the vertical of D6.2 (x = 27.6)
    "R20": (69.565, 30.95, 0),     # lying flat: pin 1 (node) on D6, pin 2 under the XKC BAS drop (x = 29.25)
    "C21": (47.965, 36.6, 180), "D7": (52.29, 36.6, 0), "JP2": (56.89, 36.6, 0),   # right above the pins of J5, in a row behind the XH connectors (y = 51.6) # Group R21 / C20 / R22 rotated as a block by 90 degrees (10/11/2026): three parts lying flat, the node
    # (D7, R22, C20, R21) in a straight L: D7 goes up to R22, R22 -> C20 flat, C20 -> R21 straight down
    "R21": (54.165, 34.15, 180), "C20": (54.115, 32.55, 0),     # stacked under R22: node pins on the vertical of D7.2 (x = 12.6)
    "R22": (54.165, 30.95, 0),     # lying flat: pin 1 (node) on D7, pin 2 under the XKC HAUT drop (x = 14.25)
    # 12 V for the XKC (05/11/2026): R44 + R31 + R32, 3 x 300 ohms 1206 in series; DZ2 12 V, C9
    # 10/11/2026: in line, from right (24 V) to left (12 V), y = 32.5; the 12 V continues to the left: DZ2, C9.
    # The measurements run BETWEEN the pads of R31 (24 V) and of R32 (loop), without changing side
    "R44": (39.805, 27, 0), "R31": (44.495, 27, 0), "R32": (49.185, 27, 0),
    "DZ2": (55.25, 25.35, 90), "C9": (52.85, 25.525, 90),
    "R45": (57.66, 26.175, 90), "R46": (60, 25.35, 0),  # 12 V under the line R44 -> R31 -> R32 (y = 42.01), then C9, DZ2, R45; R46 under R45.2                             # 12 V -> IO4 (C32 close to the ESP32)
    # Buck 24 -> 3.3 V, top right corner
    # (review of 04/11/2026, TI guide): C3 close to VIN, D2 cathode close to SW, L1 (5 x 5, 1.6 A) right behind,
    # output capacitors grouped with the D2 anode
    "U1": (9.06, 9.05, 0), "C3": (13.56, 10.35, 0), "R2": (10.2, 12.45, 90), "C4": (8.36, 5.55, 0), "D2": (13.46, 5.35, 0),
    "L1": (20.16, 7.65, 90), "R4": (4.56, 10.85, 180), "R3": (5.385, 6.55, 270), "C5": (24.06, 7.65, 270), "C6": (26.56, 7.65, 270),   # C5 / C6 aligned, 3.3 V at the top, on the L1 output side (10/11/2026)
    # 10/11/2026 (the author: the 24 V "square" around the BTT6050s was a detour): vertical 24 V trunk at
    # x = 85.8, from the Q1 source to a horizontal bar (y = 42.5) that crosses the pads of both BTT6050s.
    # Left of the trunk: C1, C7 (2 x 10 uF ceramic) and their 1 ohm, + pin close to the trunk. Under the buck: D4 (USB) and
    # C2, on the buck supply (y = 19.5, thin track). Q1 above J1, tab facing down
    # R1 2.6 mm from the right edge (review of 06/11/2026: JLC asks 2.5 between the body and the edge)
    # D1: its pin 1 right above the Q1 source (Q1.3), straight link (10/11/2026)
    "D1": (13.84, 22.87, 0), "DZ1": (14.47, 32.38, 270), "Q1": (6.8, 28.5, 180), "R1": (11.67, 34.02, 180),
    "C1": (4, 21.4, 90), "C7": (7.4, 21.4, 90), "D4": (44.0, 20.5, 0), "C2": (6.715, 13.23, 180),  # lying flat, cathode / + on the right; D4.1 right above C3.1 (10/11/2026)
    # R50 / R49, 1 ohm 1206 in series with C7 / C1 (review 2 of 07/11/2026, instead of the 47 uF electrolytic): left
    # of each capacitor, pin 1 close to it, pin 2 to the power ground
    "R49": (4, 16.65, 90), "R50": (7.4, 16.65, 90),
    # Outputs (05/11/2026): BTT6050-1ERA above its connector, rotated by 270: outputs (OUT) at the bottom toward pin 1,
    # command, sense and ground at the top. The 24 V enters the thermal pad (VS) from the side, between the two rows:
    # the bar comes from the trunk (x = 85.8), crosses the U7 pad then the U8 pad. VS decoupling: C28 close to the
    # trunk, C30 between the two chips, its + pin drops straight onto the bar.
    "U8": (29.75, 28.5, 270), "C30": (25.84, 33.78, 270),   # U8: output (pin 11) right above J9.1; C30 + C28 (11/11/2026): UNDER the chips, + in the middle of the gap, decoupling of the
    # two BTT6050s side by side above the gap, a single drop onto the 24 V bar (10/11/2026)
    "U7": (20.33, 28.5, 270), "C28": (24.24, 33.78, 270),   # U7: output (pin 11) right above J8.1; C28 beside C30
    # 47k pull resistors from the outputs to GNDPWR (review of 06/11/2026), left of the drop from each output to its connector
    "R48": (30.575, 33.3, 0), "R47": (21.155, 33.3, 0),
    "C34": (20.81, 34.62, 0), "C35": (30.77, 34.62, 0),   # 10 nF 0402 on the outputs (review 3), under the 47k pull resistors, pin 1 right above
    # Output sensing, GND side, near the boundary: the IS current crosses, the voltage is made here (R_b); R_a
    # limits the current of a fault, R_s + C27 / C29 (close to the ESP32) filter. Valve above, pump below: the
    # two IS links do not cross. Above the measurement 24 V (row y = 36.54)
    "R26": (20.38, 22.25, 0), "R27": (20.33, 20.25, 180), "R28": (20.33, 18.25, 0),      # valve: R_a, R_b, R_s
    "R38": (27.56, 22.25, 0), "R39": (27.51, 20.25, 180), "R40": (27.51, 18.25, 0),      # pump (R_b flipped: sense point in line)
    # Ground tie (flipped to B.Cu further down), ground test point
    "NT1": (25.04, 23.6, 90),
    # Fiducials (JLC placement): irregular triangle, far from the power tracks and the antenna
    "FID1": (3.5, 3.5, 0), "FID2": (78.0, 3.5, 0), "FID3": (62.0, 31.0, 0),
}
for ref, (x, y, r) in P.items():
    c.poser(ref, x, y, r)
# NT1 under the board, among the links that cross the boundary (commands, IS sensing, loop 24 V):
# since the connectors were packed closer (10/11/2026), at the corner of the staircase, above U8.
# Copper only, out of the BOM and the position file: nothing to place underneath (all parts are
# on top). The top tracks (commands, 3.3 V, IS) run over it.
# Top-bottom flip: its pads stay on the correct side of the boundary (left-right, they would swap)
c.fps["NT1"].Flip(c.fps["NT1"].GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
# Its copper bridge is not an obstacle for Freerouting (a CMD_PUMP track crossed it on the first try):
# keepout for tracks and vias on B.Cu, the size of the net-tie
z = pcbnew.ZONE(c.b)
z.SetIsRuleArea(True); z.SetLayer(pcbnew.B_Cu); z.SetZoneName("NT1, sans piste ni via")
z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowCopperPour(False)
z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
_nx, _ny = P["NT1"][0], P["NT1"][1]
for x, y in ((_nx - 1.3, _ny - 3.25), (_nx + 1.3, _ny - 3.25), (_nx + 1.3, _ny + 3.25), (_nx - 1.3, _ny + 3.25)):   # upright (10/11/2026)
    z.AppendCorner(pcbnew.VECTOR2I(pcbnew.FromMM(c_ox + x), pcbnew.FromMM(c_oy + y)), -1)
c.b.Add(z)
modeles3d.generer()                 # 3D models missing from the KiCad library (3d/)
modeles3d.appliquer(c.b)
manque = sorted(set(c.fps) - set(P))
if manque:
    print("Non places :", manque)

# Courtyard overlaps, off board
refs = sorted(c.fps)
for k, a in enumerate(refs):
    ax0, ay0, ax1, ay1 = c.boite(a)
    if ax0 < -DEBORD - 0.6 or ay0 < -0.6 or ax1 > L + DEBORD + 0.6 or ay1 > H + DEBORD + 0.6:    # connectors: DEBORD on purpose
        print(f"hors carte : {a} ({ax0:.2f}, {ay0:.2f}, {ax1:.2f}, {ay1:.2f})")
    for b in refs[k + 1:]:
        if c.fps[a].IsFlipped() != c.fps[b].IsFlipped():
            continue
        bx0, by0, bx1, by1 = c.boite(b)
        if min(ax1, bx1) - max(ax0, bx0) > 0.01 and min(ay1, by1) - max(ay0, by0) > 0.01 and "U5" not in (a, b):
            # holes and fiducials: round outline, compared to the rectangle of the other one (the two boxes touch at the corners)
            rond, autre = ((ax0, ay0, ax1, ay1), (bx0, by0, bx1, by1)) if a[0] in "HF" else ((bx0, by0, bx1, by1), (ax0, ay0, ax1, ay1))
            if (a[0] in "HF") != (b[0] in "HF"):
                cx, cy, r = (rond[0] + rond[2]) / 2, (rond[1] + rond[3]) / 2, (rond[2] - rond[0]) / 2
                if math.hypot(max(autre[0] - cx, 0, cx - autre[2]), max(autre[1] - cy, 0, cy - autre[3])) >= r - 0.01:
                    continue
            print(f"chevauchement : {a} / {b}")

# ---------------------------------------------------------------------------------------------------------------
# Ground planes, on both sides: GNDPWR on the left (input, buck, outputs), GND on the right (measurement, ESP32) since 11/11/2026.
# Bottom: the plane; top: fill of the empty areas. They only touch at NT1, at the bottom of the measurement pocket (y = 23.6).
# ---------------------------------------------------------------------------------------------------------------
# Boundary (power on the left): x = 28.8 between the buck and the module, from the top edge to y = 14.6; GND pocket for IS sensing
# above U7 / U8 (x 17.5 to 36, y 14.6 to 23.6; raised from 17 to 14.6 on 12/11/2026 for the valve lines),
# NT1 at the bottom of the pocket; then x = 36 between POMPE (J9) and SONDE (J3) down to the bottom edge. FRONT: dividing line;
# each plane keeps 0.3 mm away from it
FRONT = [(28.8, 0), (28.8, 14.6), (17.5, 14.6), (17.5, 23.6), (36.0, 23.6), (36.0, H)]
_g = [(0, 0), (28.5, 0), (28.5, 14.3), (17.2, 14.3), (17.2, 23.9), (35.7, 23.9), (35.7, H)]       # edge of the GNDPWR plane (left)
_d = [(29.1, 0), (29.1, 14.9), (17.8, 14.9), (17.8, 23.3), (36.3, 23.3), (36.3, H)]       # edge of the GND plane (right)
for couche in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
    c.zone("GNDPWR", couche, _g + [(0, H)])
    c.zone("GND", couche, [(L, 0), (L, H)] + _d[::-1])

# Q1 copper (review of 04/11/2026): 0.43 W at 3.9 A, ~0.6 W hot, which the tab pad alone (37 mm2)
# could not dissipate. VIN zone (Q1 drain) on top and bottom, from the tab to the right edge, linked by 12 vias (router.py);
# solid connection. Underneath, no router track crosses it.
CUIVRE_Q1 = [(2.6, 25.2), (10.3, 25.2), (10.3, 37.0), (2.6, 37.0)]      # Q1 tab (on the left, Q1 pins toward U7) down to J1.1
for couche in (pcbnew.F_Cu, pcbnew.B_Cu):
    c.zone(net_repere(c.b, "VIN"), couche, CUIVRE_Q1, priorite=1, nom="cuivre Q1").SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
z = pcbnew.ZONE(c.b)
z.SetIsRuleArea(True); z.SetLayer(pcbnew.B_Cu); z.SetZoneName("cuivre Q1, sans piste")
z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(False); z.SetDoNotAllowCopperPour(False)
z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
for x, y in CUIVRE_Q1:
    z.AppendCorner(pcbnew.VECTOR2I(pcbnew.FromMM(c_ox + x), pcbnew.FromMM(c_oy + y)), -1)
c.b.Add(z)

# ---------------------------------------------------------------------------------------------------------------
# Silkscreen: hidden part references (they stay on F.Fab); names of connectors, buttons, test points.
# ---------------------------------------------------------------------------------------------------------------
for ref, fp in c.fps.items():
    fp.Reference().SetVisible(False)
for txt, ref in (("PROBE", "J3"), ("HIGH", "J5"), ("LOW", "J4"), ("TEMP", "J6")):   # between the row of parts and the connector
    x0, y0, x1, y1 = c.boite(ref)
    c.texte(txt, (x0 + x1) / 2, y0 - 0.7, 1.0, epais=0.15)
for txt, ref in (("PUMP", "J9"), ("VALVE", "J8")):     # upright, in the gap left of the connector (12/11/2026)
    x0, y0, x1, y1 = c.boite(ref)
    c.texte(txt, x0 - 1.0, y0 + 7.5, 1.2, rot=90)
x0, y0, x1, y1 = c.boite("J1")
c.texte("24 V", (x0 + x1) / 2 + 1.0, y0 - 1.5, 1.2)     # near the 24 V connector (on the right: head of screw H4)
for ref in ("J9", "J8", "J1"):          # "+" above pin 1 (switched output for J8 / J9)
    x, y = c.pad(ref, "1")
    c.texte("+", x, y - 2.3, 1.0, epais=0.15)
x0, y0, x1, y1 = c.boite("J7")
c.texte("DISPLAY", x1 + 1.1, (y0 + y1) / 2 + 3.5, 1.2, rot=90)     # upright, right of the connector
c.texte("USB", L - 1.6, c.boite("J2")[3] + 1.2, 1.0)     # under the connector: above it, the room for D5 (review 3)
for ref, txt in (("SW1", "RESET"), ("SW2", "BOOT")):    # under the button
    x0, y0, x1, y1 = c.boite(ref)
    c.texte(txt, (x0 + x1) / 2, y1 + 0.9, 1.0)
for ref, fp in c.fps.items():
    if ref.startswith("TP"):
        x0, y0, x1, y1 = c.boite(ref)
        dessus = ref == "TP6"        # as close as possible
        c.texte(fp.GetValue(), (x0 + x1) / 2, y1 + (0.7 if dessus else 0.85), 1.0, epais=0.15)
c.texte("Reservoir board", 77.7, 9.0, 1.2)            # name on the board (05/11/2026), between the display and the buck
for ref in ("JP1", "JP2"):                              # XKC mode jumpers (review 2): JP1 LOW closed, JP2 HIGH open
    x0, y0, x1, y1 = c.boite(ref)
    c.texte(ref, (x0 + x1) / 2, y1 + 0.9, 1.0, epais=0.15)
c.texte("v2 · 11/2026", 77.3, 10.8, 1.0, epais=0.15)   # 77.7 overlapped J2.A12 / B1 (review 3)

# Footprint silkscreen off the board (overhanging connectors): removed, 0.3 from the edge at the closest
for fp in c.fps.values():
    for d in list(fp.GraphicalItems()):
        if d.GetLayer() != pcbnew.F_SilkS or d.GetClass() == "PCB_TEXT":
            continue
        bb = d.GetBoundingBox()
        x0, y0 = pcbnew.ToMM(bb.GetLeft()) - c_ox, pcbnew.ToMM(bb.GetTop()) - c_oy
        x1, y1 = pcbnew.ToMM(bb.GetRight()) - c_ox, pcbnew.ToMM(bb.GetBottom()) - c_oy
        if x0 < 0.3 or y0 < 0.3 or x1 > L - 0.3 or y1 > H - 0.3:
            fp.Remove(d)
        elif 0 < d.GetWidth() < pcbnew.FromMM(0.15):      # library lines at 0.12: 0.15 minimum at JLC
            d.SetWidth(pcbnew.FromMM(0.15))
# Cathode mark of D5 (LED at the right edge). LED lying flat (10/11/2026): the footprint one (closed hook on the
# cathode side) lands fully on the board, that is enough. LED upright: it fell off the board and was trimmed away;
# bar on the inside, just past pad 1 (cathode), along the LED
_k = [p for p in c.fps["D5"].Pads() if p.GetNumber() == "1"][0]
_kb = _k.GetBoundingBox()
_kx0, _kx1 = pcbnew.ToMM(_kb.GetLeft()) - c_ox, pcbnew.ToMM(_kb.GetRight()) - c_ox
_ky0, _ky1 = pcbnew.ToMM(_kb.GetTop()) - c_oy, pcbnew.ToMM(_kb.GetBottom()) - c_oy
# Only for an LED at the edge (pad less than 1 mm away): otherwise the footprint hook stays on the board (D5 under R10, review 3)
if abs((_kx0 + _kx1) / 2 - P["D5"][0]) <= abs((_ky0 + _ky1) / 2 - P["D5"][1]) and (_kx0 < 1 or _kx1 > L - 1):   # upright LED
    _ly = _ky1 + 0.35 if _ky0 > P["D5"][1] else _ky0 - 0.35
    _t = pcbnew.PCB_SHAPE(c.b); _t.SetShape(pcbnew.SHAPE_T_SEGMENT); _t.SetLayer(pcbnew.F_SilkS); _t.SetWidth(pcbnew.FromMM(0.2))
    _t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(c_ox + max(_kx0, 0.4)), pcbnew.FromMM(c_oy + _ly)))
    _t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c_ox + min(_kx1, L - 0.4)), pcbnew.FromMM(c_oy + _ly)))   # without touching the footprint line
    c.b.Add(_t)

# ESP32 centre pad: 9 squares of 1.45 mm, paste reduced to ~50 % (margin -0.2 mm). Module grounds connected
# solid to the top copper: no more vias in their pads, the zone links them to the plane
for p in c.fps["U5"].Pads():
    if p.GetNumber() == "49":
        p.SetLocalSolderPasteMargin(pcbnew.FromMM(-0.2))
    if p.GetNetname() == "GND":
        p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)

# Solid connection to the plane (no thermal relief): USB-C shield, high-current pads
for ref, num in (("J2", "S1"), ("J9", "2"), ("J8", "2"), ("J1", "2"), ("NT1", "1"), ("NT1", "2")):
    for p in c.fps[ref].Pads():
        if p.GetNumber() == num:
            p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)

# Around each fiducial, a 3.4 mm disc with no track, via or plane copper, on the top side: the camera
# of the machine looks for a bare pad on a solder mask background
for ref, r in [(f, 1.7) for f in ("FID1", "FID2", "FID3")] + [(h, 3.0) for h in ("H1", "H2", "H3", "H4") if h in P]:
    x, y, _ = P[ref]
    z = pcbnew.ZONE(c.b)
    z.SetIsRuleArea(True); z.SetLayer(pcbnew.F_Cu)
    z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowCopperPour(True)
    z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    z.SetZoneName(("mire " if ref.startswith("FID") else "tete de vis ") + ref)
    import math
    for k in range(24):
        a = 2 * math.pi * k / 24
        z.AppendCorner(pcbnew.VECTOR2I(pcbnew.FromMM(c_ox + x + r * math.cos(a)), pcbnew.FromMM(c_oy + y + r * math.sin(a))), -1)
    c.b.Add(z)

# Zones with no track or via on top (review of 06/11/2026): under L1, between its pads (a +3V3 track ran there at
# 0.21 from the SW pad). Between the pads of the two BTT6050s: the 24 V bar now runs there.
# Zones with no track (vias allowed) on the BOTTOM, kept from the 2-layer trial: nothing runs under the ESP32
# module (radio) or under the buck (switching loops).
def interdit(nom, x0, y0, x1, y1, couche=pcbnew.F_Cu, vias=True):
    z = pcbnew.ZONE(c.b)
    z.SetIsRuleArea(True); z.SetLayer(couche); z.SetZoneName(nom)
    z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(vias); z.SetDoNotAllowCopperPour(False)
    z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        z.AppendCorner(pcbnew.VECTOR2I(pcbnew.FromMM(c_ox + x), pcbnew.FromMM(c_oy + y)), -1)
    c.b.Add(z)
_lx, _ly = P["L1"][0], P["L1"][1]
if P["L1"][2] % 180 == 0:                       # pads side by side
    _l1 = sorted(pcbnew.ToMM(p.GetPosition().x) - c_ox for p in c.fps["L1"].Pads())
    interdit("sous L1, sans piste", _l1[0] + 1.2, _ly - 2.3, _l1[-1] - 1.2, _ly + 2.3)
else:                                           # L1 upright (10/11/2026): pads one above the other
    _l1 = sorted(pcbnew.ToMM(p.GetPosition().y) - c_oy for p in c.fps["L1"].Pads())
    interdit("sous L1, sans piste", _lx - 2.3, _l1[0] + 1.2, _lx + 2.3, _l1[-1] - 1.2)
interdit("sous l'ESP32, plan entier", P["U5"][0] - 6.45, P["U5"][1] - 5.45, P["U5"][0] + 6.45, P["U5"][1] + 5.55, pcbnew.B_Cu, False)
interdit("sous le buck, plan entier", 5.66, 2.65, 28.06, 12.65, pcbnew.B_Cu, False)

SORTIE = os.path.join(ICI, "reservoir-board.kicad_pcb")
pcbnew.SaveBoard(SORTIE, c.b)

# ---------------------------------------------------------------------------------------------------------------
# Track classes and rules: in the project (.kicad_pro), hence the reload. Widths for 1 oz copper.
# ---------------------------------------------------------------------------------------------------------------
b = pcbnew.LoadBoard(SORTIE)
ns = b.GetDesignSettings().m_NetSettings
ns.ClearNetclasses()
ns.ClearNetclassPatternAssignments()
# Nets of the power symbols: global, no prefix; the others (labels) are named "/NOM" in the board.
# Until 04/11/2026 the patterns missed this "/": these nets stayed in class Default (board review).
ALIMS_GLOBALES = {"+24V", "+3V3", "+12V", "GND", "GNDPWR"}
CLASSES = {   # name: (track, clearance, via diameter, via drill, nets)
    "Default": (0.25, 0.2, 0.7, 0.35, []),
    # Puissance: drawn by outils/router.py (fixed tracks), from pad to pad. Valve and pump outputs: same
    # circuit, same class; their 24 V is the trunk (+24V), drawn by router.py up to the thermal pad of the BTT6050-1ERA
    # 0.3 clearance for everything carrying 24 V (review of 06/11/2026: 0.20 between +24V and 1-Wire / XKC vias)
    "Puissance": (2.0, 0.3, 1.2, 0.6, ["VIN", "PUMP_OUT", "VALVE_OUT"]),
    # 24 V: 2.5 mm trunk drawn by router.py; thin branches (buck, XKC 12 V, loop, divider) by the router
    "Bus24V": (0.4, 0.3, 0.8, 0.4, ["+24V"]),
    # BTT6050 IS: rises toward 24 V on a fault, so 0.3 from other nets like it (drawn by router.py)
    "IS": (0.3, 0.3, 0.6, 0.3, ["VALVE_IS", "PUMP_IS"]),
    # +3V3: leaves the buck (top right corner) to the ESP32 (top left), ~0.5 A peak, ~105 mm: 0.6 mm (review of
    # 06/11/2026: at 0.4, 131 mohms and 46 mV drop at Wi-Fi peak)
    "Alim3V3": (0.6, 0.2, 0.8, 0.4, ["+3V3"]),
    "Alim": (0.4, 0.2, 0.8, 0.4, ["BUCK_SW", "VBUS"]),
    # XKC 12 V and its 300 ohm chain (16 to 24 V): 0.3 clearance like the 24 V (review 2: 0.205 from the EN line)
    "Alim12V": (0.3, 0.3, 0.7, 0.35, ["+12V", "R12V_A", "R12V_B"]),
    # Grounds: connected by the planes (zones), never by the router, which ignores this class
    "Masse": (0.4, 0.2, 0.7, 0.35, ["GND", "GNDPWR"]),
}
for nom, (piste, iso, vd, vp, liste) in CLASSES.items():
    nc = ns.GetDefaultNetclass() if nom == "Default" else pcbnew.NETCLASS(nom)
    nc.SetTrackWidth(pcbnew.FromMM(piste)); nc.SetClearance(pcbnew.FromMM(iso))
    nc.SetViaDiameter(pcbnew.FromMM(vd)); nc.SetViaDrill(pcbnew.FromMM(vp))
    if nom != "Default":
        ns.SetNetclass(nom, nc)
    for n in liste:
        motif = net_repere(b, n) if n in REPERES else n if n in ALIMS_GLOBALES else "/" + n
        assert b.FindNet(motif), f"net introuvable dans la carte : {motif}"
        ns.SetNetclassPatternAssignment(motif, nom)
d = b.GetDesignSettings()
d.m_CopperEdgeClearance = pcbnew.FromMM(0.3)
d.m_MinClearance = pcbnew.FromMM(0.15)
d.m_TrackMinWidth = pcbnew.FromMM(0.15)
d.m_ViasMinSize = pcbnew.FromMM(0.6)
d.m_ViasMinAnnularWidth = pcbnew.FromMM(0.15)
d.m_MinThroughDrill = pcbnew.FromMM(0.3)
d.m_HoleToHoleMin = pcbnew.FromMM(0.5)
d.m_HoleClearance = pcbnew.FromMM(0.28)     # the one in .kicad_dru (JLC): zone fill follows this setting
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(SORTIE, b)
# Footprints deliberately different from the library (trimmed silkscreen, 3D models from 3d/): warning muted
import json
pro = SORTIE.replace(".kicad_pcb", ".kicad_pro")
j = json.load(open(pro))
j.setdefault("board", {}).setdefault("design_settings", {}).setdefault("rule_severities", {})["lib_footprint_mismatch"] = "ignore"
json.dump(j, open(pro, "w"), indent=2)
print(f"{len(c.fps)} empreintes, {len(c.nets)} nets")
