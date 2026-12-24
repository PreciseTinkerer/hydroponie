# Routing of the reservoir board v2, FULLY BY HAND (10/11/2026, the author: no more autorouter).
#   python3 outils/carte.py && python3 outils/router.py      (always carte.py first: router.py starts from the bare placement)
# 1. All tracks are drawn here, from pad to pad, in board coordinates: power, 24 V, 3.3 V, 12 V,
#    measurements, commands, display, USB, sensors. "Power on the left" placement (12/11/2026, 90 x 50 board). Top for
#    local links; bottom: the four valve / pump lines (from the module to the measurement pocket), the 3.3 V to the
#    sensors, the outputs and the display, the USB 5 V, the 12 V between the connectors, the buck supply, and two jumps
#    (XKC BAS, 1-Wire) under the USB pair.
#    Same script, same board: the layout no longer changes from one run to the next.
# 2. Grounds: each SMD pad of GND or GNDPWR gets a via to the planes (several for high currents), the
#    ESP32 centre pad four vias.
# 3. Second via on the 3.3 V layer changes, stitching vias, zones filled, board saved.
#    Then check: kicad-cli pcb drc --severity-all --schematic-parity.
import math, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew
from kpcb import net_repere

ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(ICI, "travail")
PCB = os.path.join(ICI, "reservoir-board.kicad_pcb")
MASSES = ("GND", "GNDPWR")
VIA_D, VIA_T, ISO = 0.7, 0.35, 0.25
# High-current pads: number of vias to the plane
MULTI = {("D2", "2"): 2, ("U1", "2"): 2, ("C3", "2"): 2, ("D1", "2"): 2, ("R49", "2"): 2, ("R50", "2"): 2}

mm, nm = pcbnew.ToMM, pcbnew.FromMM
b = pcbnew.LoadBoard(PCB)
for t in list(b.GetTracks()):          # start again from the bare placement
    b.Remove(t)


def pad(ref, num):
    for p in b.FindFootprintByReference(ref).Pads():
        if p.GetNumber() == num:
            return mm(p.GetPosition().x), mm(p.GetPosition().y)
    raise KeyError(f"{ref}.{num}")


OX, OY = 100.0, 50.0                              # top left corner of the board on the sheet (as in kpcb.py)
segments = []     # (x0, y0, x1, y1, width, net) already placed


def piste(net, pts, largeur):
    """pts: points in board coordinates (mm) or (ref, pin)."""
    pts = [pad(*q) if isinstance(q[0], str) else (OX + q[0], OY + q[1]) for q in pts]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(pcbnew.VECTOR2I(nm(x0), nm(y0))); t.SetEnd(pcbnew.VECTOR2I(nm(x1), nm(y1)))
        t.SetWidth(nm(largeur)); t.SetLayer(pcbnew.F_Cu); t.SetNet(trouve_net(net)); t.SetLocked(True)
        b.Add(t)
        segments.append((x0, y0, x1, y1, largeur, net))


def piste_dessous(net, pts, largeur):
    """Fixed track on B.Cu, points in board coordinates (mm)."""
    pts = [(OX + q[0], OY + q[1]) for q in pts]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(pcbnew.VECTOR2I(nm(x0), nm(y0))); t.SetEnd(pcbnew.VECTOR2I(nm(x1), nm(y1)))
        t.SetWidth(nm(largeur)); t.SetLayer(pcbnew.B_Cu); t.SetNet(trouve_net(net)); t.SetLocked(True)
        b.Add(t)
        segments.append((x0, y0, x1, y1, largeur, net))


vias_fixes = []   # (x, y, diameter, net) of the signal vias placed here, obstacles for the ground vias


def via_signal(net, q, d=0.7, t=0.35):
    """Fixed via of a signal, in board coordinates (mm)."""
    w = pcbnew.PCB_VIA(b)
    w.SetPosition(pcbnew.VECTOR2I(nm(OX + q[0]), nm(OY + q[1]))); w.SetWidth(pcbnew.F_Cu, nm(d)); w.SetDrill(nm(t))
    w.SetNet(trouve_net(net)); w.SetLocked(True)
    b.Add(w)
    vias_fixes.append((OX + q[0], OY + q[1], d, net))


def trouve_net(net):
    """Label nets: "/NOM" in the board; power symbol nets: "NOM"."""
    net = net_repere(b, net)
    if "." in net and b.FindFootprintByReference(net.split(".")[0]):       # "R10.2": the net of this pad
        ref, num = net.split(".")
        net = next(q.GetNetname() for q in b.FindFootprintByReference(ref).Pads() if q.GetNumber() == num)
    n = b.FindNet(net) or b.FindNet("/" + net)
    if n is None:
        raise KeyError(net)
    return n


def carte(ref, num):
    x, y = pad(ref, num)
    return x - OX, y - OY


def sans_cuivre(nom, pts):
    """Top zone with no ground fill (board coordinates): avoids an isolated sliver of copper between tracks."""
    for z in list(b.Zones()):
        if z.GetIsRuleArea() and z.GetZoneName() == nom:
            b.Remove(z)
    z = pcbnew.ZONE(b)
    z.SetIsRuleArea(True); z.SetLayer(pcbnew.F_Cu); z.SetZoneName(nom)
    z.SetDoNotAllowCopperPour(True); z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(False)
    z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    for x, y in pts:
        z.AppendCorner(pcbnew.VECTOR2I(nm(OX + x), nm(OY + y)), -1)
    b.Add(z)


# >>> TRACE
# ---------------------------------------------------------------------------------------------------------------
# 1. Power (on the left). Board coordinates (origin at the top left) for the bends, named pads at the ends.
# ---------------------------------------------------------------------------------------------------------------
# Input: J1 straight onto the Q1 tab (2 mm), doubled by the VIN zone of carte.py on top and bottom; 11 vias
# link the two sides around the tab, none inside (a via in the pad would wick its solder away)
piste("VIN", [("J1", "1"), (carte("J1", "1")[0], 30.6)], 2.0)
for _q in [(x, y) for y in (32.5, 34.2) for x in (3.3, 7.0, 8.7)] + [(9.6, y) for y in (26.8, 28.5, 30.2)] + [(3.3, 35.7), (7.0, 35.7)]:
    via_signal("VIN", _q, 0.6, 0.3)
# 24 V: Q1 source -> pad (VS) of U7 at 2.5 mm, almost straight (Q1 turned toward U7, 12/11/2026); 2 mm bar
# across the pads of U7 then U8, between their pin rows
piste("+24V", [("Q1", "3"), (13.0, 26.22), (15.28, 28.5), ("U7", "15")], 2.5)
piste("+24V", [("U7", "15"), ("U8", "15")], 2.0)
# TVS, reservoir capacitors (C1, C7): source column, then the row of + pins (y = 22.88)
piste("+24V", [("Q1", "3"), ("D1", "1")], 2.0)
piste("+24V", [("D1", "1"), ("C7", "1"), ("C1", "1")], 0.8)
for _x in (15.2, 16.5):                                # TVS ground: two vias above its pad, power side
    piste("GNDPWR", [(_x, carte("D1", "2")[1]), (_x, 21.2)], 0.5)
    via_signal("GNDPWR", (_x, 21.2), 0.7, 0.35)
piste("AMORT_1", [("C1", "2"), ("R49", "1")], 0.8)
piste("AMORT_2", [("C7", "2"), ("R50", "1")], 0.8)
# Gate Zener: cathode on the trunk; gate -> R1 -> anode
piste("+24V", [("DZ1", "1"), (carte("DZ1", "1")[0], 27.69)], 0.6)
piste("DZ1.2", [("Q1", "1"), (12.5, 31.44), ("R1", "1"), ("DZ1", "2")], 0.3)
# VS pad decoupling: drop between the two chips (1.2 mm between their pins), C28 / C30 below
piste("+24V", [(25.04, 28.5), (25.04, 33.0)], 0.5)
piste("+24V", [("C28", "1"), ("C30", "1")], 0.5)
# Outputs: from the outer end of pin 11 to pin 1 of the connector (pins 10 to 12 linked by a thin
# track); 47k pull resistor on the drop
piste("VALVE_OUT", [("U7", "10"), ("U7", "12")], 0.6)
_o7 = carte("U7", "11")
piste("VALVE_OUT", [(_o7[0], _o7[1] + 0.4), ("R47", "1"), (17.6, 33.3), (16.2, 34.7), (16.2, 37.85)], 1.5)
piste("PUMP_OUT", [("U8", "10"), ("U8", "12")], 0.6)
_o8 = carte("U8", "11")
piste("PUMP_OUT", [(_o8[0], _o8[1] + 0.4), ("R48", "1"), (_o8[0], 33.9)], 1.8)
piste("PUMP_OUT", [(_o8[0], 33.9), (27.7, 35.95), (27.7, 37.85)], 1.8)       # 1.8: 0.35 from the R48 ground
# 10 nF on the outputs (review 3, 13/11/2026), under the 47k pull resistors
piste("VALVE_OUT", [("R47", "1"), ("C34", "1")], 0.5)
piste("PUMP_OUT", [(29.75, 34.62), ("C35", "1")], 0.5)      # from the 1.8 diagonal: the C35 ground 0.3 from its edge
# Measurement 24 V (loop, divider, 12 V): from the U8 pad to the column x = 38.34; D4 (USB 5 V) joins it through R17
piste("+24V", [("U8", "15"), (33.9, 28.5), (35.4, 27.0), ("R44", "1")], 0.6)
piste("+24V", [("R17", "1"), ("R44", "1"), ("R13", "1"), ("R11", "1")], 0.6)
piste("+24V", [("R17", "1"), (40.2, 25.02), (42.0, 23.22), ("D4", "1")], 0.6)
# Buck supply: straight on top at x = 9, between R50 / C7 and the head of screw H1 (moved right on 12/11/2026)
piste("+24V", [(9.0, 22.88), (9.0, 13.25)], 0.6)
_c31 = carte("C3", "1")
piste("+24V", [("C2", "1"), (9.0, 13.25), ("R2", "1"), (_c31[0], 13.27), ("C3", "1")], 0.6)
_u15 = carte("U1", "5")
piste("+24V", [("U1", "5"), (_u15[0] + 1.0, _u15[1]), (_c31[0], _u15[1] + _c31[0] - _u15[0] - 1.0), ("C3", "1")], 0.6)   # away from EN
# Buck: bootstrap (C4 between CB and SW), short and wide SW node (D2 cathode, L1), feedback, EN
piste("BUCK_CB", [("C4", "1"), (carte("C4", "1")[0], 7.3), ("U1", "1")], 0.4)
piste("BUCK_SW", [("C4", "2"), (9.14, 7.04), ("U1", "6")], 0.4)
_sw, _dk, _l1 = carte("U1", "6"), carte("D2", "1"), carte("L1", "1")
piste("BUCK_SW", [("U1", "6"), (_dk[0], _sw[1]), ("D2", "1")], 0.6)
piste("BUCK_SW", [(_dk[0], _sw[1]), (_l1[0] - 4.1, _sw[1]), (_l1[0] - 4.1 + _l1[1] - _sw[1], _l1[1]), ("L1", "1")], 0.6)
piste("R3.2", [("R3", "2"), ("R4", "1")], 0.25)
piste("R3.2", [(carte("R4", "1")[0], 10.0), ("U1", "3")], 0.25)
piste("R2.2", [("U1", "4"), ("R2", "2")], 0.25)
# 3.3 V: buck output (L1 -> C5 -> C6); output feedback (R3) from the top, above D2
_l12, _c51 = carte("L1", "2"), carte("C5", "1")
piste("+3V3", [("L1", "2"), (_c51[0] - (_c51[1] - _l12[1]), _l12[1]), ("C5", "1"), ("C6", "1")], 0.6)
piste("+3V3", [("L1", "2"), (_l12[0], 4.4), (19.26, 3.5), (7.62, 3.5), ("R3", "1")], 0.3)
# ... to the ESP32: from the top, above C13, then C13 -> C14 -> pin 3; EN pull resistor (R7) under C13
piste("+3V3", [("C6", "1"), (29.6, 6.7), (29.6, 3.5), (31.6, 1.5), (38.85, 1.5), ("C13", "1")], 0.6)
piste("+3V3", [("C13", "1"), ("C14", "1"), ("U5", "3")], 0.4)
# R7 (EN pull resistor) under the EN line: its 3.3 V through a via, to let the valve lines pass on top
piste("+3V3", [("R7", "1"), (37.4, 10.1)], 0.3)
via_signal("+3V3", (37.4, 10.1), 0.8, 0.4)
# ... to the rest of the board: drop on top (x = 29.6) then a via (V3); bottom: IO8 / BOOT pull resistors (y = 17.5),
# trunk to the south (x = 37, measurement side), BTT6050 enable (DEN), sensor line (y = 35.45), display
V3 = (34.5, 17.5)
VC6 = (29.6, 7.7)                                   # via next to C6 (12/11/2026); V3 is now only a node on the bottom
piste("+3V3", [(29.6, 6.7), VC6], 0.6)
via_signal("+3V3", VC6, 0.8, 0.4)
piste_dessous("+3V3", [VC6, (29.6, 12.6), V3], 0.6)
piste_dessous("+3V3", [(37.4, 10.1), (37.4, 14.6), V3], 0.4)
_r91 = carte("R9", "1")
piste_dessous("+3V3", [V3, (_r91[0], 17.5)], 0.4)
via_signal("+3V3", (_r91[0], 17.5), 0.8, 0.4)
piste("+3V3", [("R8", "1"), ("R9", "1"), (_r91[0], 17.5)], 0.3)
piste_dessous("+3V3", [V3, (37.0, 20.0), (37.0, 35.45), (75.99, 35.45), (79.54, 31.9)], 0.5)
for _u in ("U7", "U8"):                                # DEN: a via above pin 5
    _d = carte(_u, "5")
    piste("+3V3", [(_u, "5"), (_d[0], 24.1)], 0.3)
    via_signal("+3V3", (_d[0], 24.1), 0.8, 0.4)
_d7, _d8 = carte("U7", "5")[0], carte("U8", "5")[0]
piste_dessous("+3V3", [(_d7, 24.1), (_d7, 27.4), (_d8, 27.4), (_d8, 24.1), (37.0, 24.1)], 0.4)     # under NT1 (keepout zone)
for _r, _dy in (("R21", 1.3), ("R19", 1.3), ("R25", -1.36)):     # XKC and 1-Wire pull resistors: a via on the line
    _q = carte(_r, "1")
    piste("+3V3", [(_r, "1"), (_q[0], _q[1] + _dy)], 0.3)
    via_signal("+3V3", (_q[0], _q[1] + _dy), 0.8, 0.4)
piste("+3V3", [("R25", "1"), (carte("R25", "1")[0], 33.19), ("R23", "1")], 0.3)
V8 = (carte("C8", "1")[0], 26.3)                       # display: J7.1, C25, C8 on top, fed by a via under C8
piste("+3V3", [("J7", "1"), ("C25", "1"), ("C8", "1"), V8], 0.4)
via_signal("+3V3", V8, 0.8, 0.4)
piste_dessous("+3V3", [V8, (V8[0], 35.45)], 0.5)

# ---------------------------------------------------------------------------------------------------------------
# 2. Left side of the module: decoupling, EN, and the four valve / pump lines, which run underneath to the
#    measurement pocket above U7 / U8 (a via between the pin and the capacitor column, a via at the end)
# ---------------------------------------------------------------------------------------------------------------
# EN: pin 8 -> between the rows of C12 and C29 -> R7 -> RESET button; C12 by a stub of track
_en = carte("U5", "8")[1]
piste("EN", [("U5", "8"), ("C12", "1"), ("R7", "2"), ("SW1", "1")], 0.2)     # C12 upright, its pad on the line
# Measurements (pins 5 and 9): straight to their capacitor; commands (6 and 10): up to their via
# Bottom: each line leaves to the west or the south, then diagonally; the capacitor grounds have their vias
# between the diagonals (C27 / C12 north of the first, C29 between the second and the third)
# Valve: all on top (12/11/2026); to the west between the 3.3 V of pin 3 and the EN line, C27 on the
# way, drop under the RESET button (between its pads), then to the west above the measurement pocket
piste("ADC_VALVE", [("U5", "5"), ("C27", "1"), (33.0, 4.8), (33.0, 15.3), (19.5, 15.3), ("R28", "1")], 0.25)
piste("CMD_VALVE", [("U5", "6"), (33.5, 5.6), (33.5, 15.8), (22.86, 15.8), ("R29", "1")], 0.2)
# C27 upright 4 mm from pin 5 (13/11/2026): the measurement on its north pad, the command runs between its pads
piste("GND", [("C27", "2"), (40.2, carte("C27", "2")[1])], 0.3)
via_signal("GND", (40.2, carte("C27", "2")[1]), 0.6, 0.3)
piste("GND", [("C12", "2"), (39.51, 9.3), (40.5, 9.3)], 0.3)
piste("GND", [("C29", "2"), (40.5, 9.3)], 0.3)
via_signal("GND", (40.5, 9.3), 0.6, 0.3)
# Pump: all on top (12/11/2026), diagonally along the 24 V measurement, under the 3.3 V via (34.5; 17.5),
# then to the west; the measurement goes back up above R40 to reach its pad from the north
piste("ADC_PUMP", [("U5", "9"), ("C29", "1"), (42.06, 13.84), (37.6, 18.3), (34.1, 18.3), (33.2, 17.4), (26.69, 17.4),
                    ("R40", "1")], 0.25)
piste("CMD_PUMP", [("U5", "10"), (43.8, 8.8), (43.8, 12.9), (37.8, 18.9), (30.22, 18.9), ("R41", "1")], 0.25)
# Measurement pocket: sense points (columns), IS currents, commands and their pull resistors at the foot of the chips
piste("VALVE_ISM", [("R28", "2"), ("R27", "1"), ("R26", "2")], 0.25)
piste("PUMP_ISM", [("R40", "2"), ("R39", "1"), ("R38", "2")], 0.25)
piste("VALVE_IS", [("U7", "6"), (carte("U7", "6")[0], 23.93), ("R26", "1")], 0.3)
piste("PUMP_IS", [("U8", "6"), (carte("U8", "6")[0], 22.81), ("R38", "1")], 0.3)
piste("CMD_VALVE", [("R29", "1"), (22.86, 22.9), (20.33, 25.43), ("U7", "4")], 0.25)
piste("CMD_PUMP", [("R41", "1"), (30.22, 24.2), (29.75, 24.67), ("U8", "4")], 0.25)
# Ground tie (NT1, bottom): a via on each side, outside its via keepout zone
via_signal("GND", (25.04, 19.8), 0.6, 0.3)
piste("GND", [("R29", "2"), (25.04, 19.8)], 0.3)
via_signal("GNDPWR", (23.0, 24.3), 0.6, 0.3)
# Chip grounds (pin 3), enclosed by the neighbouring lines: a track to a via
piste("GNDPWR", [("U7", "3"), (21.6, 25.3), (22.3, 24.6), (23.0, 24.3)], 0.3)
piste("GNDPWR", [("U8", "3"), (31.02, 24.6), (34.0, 24.6), (34.6, 25.2)], 0.3)
via_signal("GNDPWR", (34.6, 25.2), 0.6, 0.3)
# ---------------------------------------------------------------------------------------------------------------
# 3. Under the module: measurements (24 V, loop, 12 V), XKC HAUT, USB, pull resistors, buttons; XKC BAS and 1-Wire pass under
#    the USB pair with a jump on the bottom
# ---------------------------------------------------------------------------------------------------------------
# 24 V measurement: pin 12 -> C17, then left and diagonally to the R18 / R17 divider
piste("ADC_24V", [("U5", "12"), (46.66, 11.6), (45.86, 12.4), ("C17", "1"), (43.5, 14.03), (36.69, 20.84), ("R18", "1"), ("R17", "2")], 0.25)
# Loop: pin 13 -> C16; the line leaves between C17 and C16, runs along D4, passes under R31 (between its pads) -> R16
piste("ADC_LOOP", [("U5", "13"), ("C16", "1")], 0.2)
piste("ADC_LOOP", [(47.46, 12.3), (46.66, 13.1), (46.66, 17.6), (47.7, 18.64), (47.7, 22.6), (44.5, 25.8), (44.5, 28.3),
                     (42.13, 30.67), ("R16", "2")], 0.2)
# 12 V measurement: pin 15 -> C32; the line leaves between C16 and C32, then runs along the 12 V chain to R45 / R46
piste("SENSE_12V", [("U5", "15"), ("C32", "1")], 0.2)
piste("SENSE_12V", [(49.06, 12.3), (48.26, 13.1), (48.26, 24.55), (49.06, 25.35), ("R45", "2"), ("R46", "1")], 0.2)
# XKC HAUT: goes down right of C32, passes above the 12 V, goes around R46 on the right and comes back to R22
piste("XKC_HIGH", [("U5", "16"), (49.86, 21.8), (50.66, 22.6), (61.8, 22.6), (61.8, 28.3), (61.2, 28.9), (56.4, 28.9),
                   (54.99, 30.31), ("R22", "2")], 0.2)
# IO8 and BOOT: pull resistors under their pins, button right of R8
piste("IO8_PU", [("U5", "22"), ("R9", "2")], 0.2)
piste("BOOT", [("U5", "23"), (55.46, 13.18), ("R8", "2"), ("SW2", "1")], 0.2)
# XKC BAS (pin 19) and 1-Wire (24): a via under the pin, bottom under the USB pair, back on top right of
# XKC HAUT, then diagonally to R20 and R25 / R24
piste("XKC_LOW", [("U5", "19"), (52.26, 12.0)], 0.2)
via_signal("XKC_LOW", (52.26, 12.0), 0.6, 0.3)
piste_dessous("XKC_LOW", [(52.26, 12.0), (61.56, 21.3), (62.9, 21.3)], 0.25)
via_signal("XKC_LOW", (62.9, 21.3), 0.6, 0.3)
piste("XKC_LOW", [(62.9, 21.3), (62.9, 22.5), (70.39, 29.99), ("R20", "2")], 0.25)
piste("ONEWIRE", [("U5", "24"), (56.26, 12.0)], 0.2)
via_signal("ONEWIRE", (56.26, 12.0), 0.6, 0.3)
piste_dessous("ONEWIRE", [(56.26, 12.0), (64.0, 19.74), (64.0, 22.6)], 0.25)
via_signal("ONEWIRE", (64.0, 22.6), 0.6, 0.3)
piste("ONEWIRE", [(64.0, 22.6), (74.66, 33.26), ("R25", "2"), ("R24", "2")], 0.25)
# USB: D+ / D- go down under the module, run right (y = 18.75 / 19.15), pass one by one between the pins of
# the display (J7.3 / J7.2 and J7.2 / J7.1), go back up to the connector. At the connector: the two D+ joined on the board side, the two
# D- on the connector side, without a single via
_a6, _b6, _a7, _b7 = (carte("J2", k)[1] for k in ("A6", "B6", "A7", "B7"))
piste("USB_DP", [("J2", "A6"), (82.25, _a6), (82.25, _b6), ("J2", "B6")], 0.2)
piste("USB_DN", [("J2", "B7"), (84.65, _b7), (84.65, _a7), ("J2", "A7")], 0.2)
piste("USB_DP", [(82.25, _a7), (77.4, _a7), (73.4, 18.75), (52.21, 18.75), (51.46, 18.0), ("U5", "18")], 0.2)
piste("USB_DN", [("J2", "B7"), (81.6, _b7), (81.0, 15.15), (77.566, 15.15), (73.566, 19.15), (70.7, 19.15), (68.6, 21.25),
                 (65.6, 21.25), (63.5, 19.15), (51.41, 19.15), (50.66, 18.4), ("U5", "17")], 0.2)
# Between D+ and the D- detour around J7.2: two isolated ground slivers on top; no copper here
sans_cuivre("USB autour de J7.2, sans cuivre", [(63.3, 19.0), (70.9, 19.0), (68.7, 21.45), (65.5, 21.45)])
piste("CC1", [("R5", "1"), ("J2", "A5")], 0.2)
piste("CC2", [("R6", "1"), ("J2", "B5")], 0.2)
# USB 5 V (flashing only): C31 close to the connector, the two VBUS pads joined on the bottom, then on the bottom up to
# D4 (y = 25, under pin 1 of the display)
piste("VBUS", [("C31", "1"), (82.0, 17.86), (82.41, 17.45), ("J2", "A4")], 0.4)
piste("VBUS", [("C31", "1"), (80.0, 19.3)], 0.4)
via_signal("VBUS", (80.0, 19.3), 0.8, 0.4)
piste("VBUS", [("J2", "A9"), (82.4, 12.55), (82.0, 12.3)], 0.3)
via_signal("VBUS", (82.0, 12.3), 0.8, 0.4)
piste_dessous("VBUS", [(82.0, 12.3), (82.0, 17.3), (80.0, 19.3), (74.3, 25.0), (48.6, 25.0), (46.0, 22.4)], 0.4)
via_signal("VBUS", (46.0, 22.4), 0.8, 0.4)
piste("VBUS", [("D4", "2"), (46.0, 22.4)], 0.4)
# ---------------------------------------------------------------------------------------------------------------
# 4. Right side of the module: display (six lines in a fan, MOSI under the BOOT button) and LED
# ---------------------------------------------------------------------------------------------------------------
for _n, _b, _j, _xd, _xf in (("DISP_BUSY", "30", "8", 64.9, 65.5), ("DISP_RES", "29", "7", 64.3, 65.4),
                             ("DISP_DC", "28", "6", 62.5, 65.3), ("DISP_CS", "27", "5", 60.7, 65.2),
                             ("DISP_SCK", "26", "4", 59.3, 65.5)):
    _y, _yj = carte("U5", _b)[1], carte("J7", _j)[1]
    piste(_n, [("U5", _b), (_xd, _y), (_xd + abs(_yj - _y), _yj), ("J7", _j)], 0.25)
piste("DISP_MOSI", [("U5", "25"), (58.3, 9.6), (58.3, 12.15), (63.65, 17.5), ("J7", "3")], 0.25)
# Ground pad at the bottom right corner of the module, isolated by the 1-Wire and MOSI: a via
piste("GND", [("U5", "51"), (57.6, 11.9)], 0.3)
via_signal("GND", (57.6, 11.9), 0.6, 0.3)
piste("LED", [("U5", "31"), (62.0, 4.8), (63.8, 3.0), (68.9, 3.0), (68.9, 6.1), (69.8, 7.0), (85.2, 7.0), (86.0, 6.2), (86.0, 2.75), (86.8, 1.95), ("R10", "1")], 0.2)   # around the left of D5 and R10
piste("R10.2", [("R10", "2"), ("D5", "2")], 0.25)
# ---------------------------------------------------------------------------------------------------------------
# 5. Bottom of the board: 12 V chain, 4-20 mA loop, connector groups
# ---------------------------------------------------------------------------------------------------------------
piste("R12V_A", [("R44", "2"), ("R31", "1")], 0.4)
piste("R12V_B", [("R31", "2"), ("R32", "1")], 0.4)
piste("+12V", [("R32", "2"), ("C9", "1"), ("DZ2", "1"), ("R45", "1")], 0.4)
piste("GND", [("C9", "2"), (54.2, 23.9), ("DZ2", "2")], 0.3)             # grounds of C9 and DZ2: a via between the two
via_signal("GND", (54.2, 23.9), 0.6, 0.3)
piste("+12V", [("R32", "2"), (50.65, 29.0), (48.74, 30.91), ("C21", "1"), ("J5", "1")], 0.4)
piste("+12V", [("C19", "1"), ("J4", "1")], 0.4)
piste_dessous("+12V", [carte("J5", "1"), (48.74, 40.0), (64.14, 40.0), carte("J4", "1")], 0.4)    # from one XKC connector to the other
piste("R11.2", [("R13", "2"), ("R11", "2"), ("R14", "1"), ("R12", "1")], 0.4)
piste("J3.1", [("R14", "2"), ("R12", "2"), ("J3", "1")], 0.4)
piste("J3.2", [("R16", "1"), ("R30", "1"), ("R15", "1"), ("J3", "2")], 0.4)
for _j, _d, _rp, _cc, _rs, _jp in (("J4", "D6", "R19", "C18", "R20", "JP1"), ("J5", "D7", "R21", "C20", "R22", "JP2")):
    piste(_d + ".1", [(_d, "1"), (_j, "2")], 0.25)
    piste(_d + ".2", [(_d, "2"), (_rp, "2"), (_cc, "1"), (_rs, "1")], 0.25)
    piste(_jp + ".1", [(_jp, "1"), (_j, "4")], 0.25)
piste("D8.1", [("R24", "1"), ("D8", "1"), ("J6", "1")], 0.25)
piste("J6.3", [("R23", "2"), ("C24", "1"), ("J6", "3")], 0.3)
# <<< TRACE


# Bends of 45 degrees at most (10/11/2026): the layouts above are written with right angles, easier to read;
# each bend sharper than 45 degrees is cut here into bends of 45 at most (90 -> twice 45), without changing anything
# else. Only true bends: two segments of the same net and the same layer, the only ones meeting, off pad
# and off via (an arrival on a pad, a T stay as they are). Setback of 1.2 times the width (0.5 mm at least), never
# more than 45 % of either segment: two neighbouring bends do not overlap. The cut goes inside the angle: if
# it passes too close to a pad, a track or a via of another net (clearance + 0.05), the setback is reduced
# until it fits (tight bends against the USB connector pads, 24 V trunk against U7).
FORTS = {"+24V", "+12V", "VIN", "PUMP_OUT", "VALVE_OUT", "VALVE_IS", "PUMP_IS"}


def _d_rect(x, y, r):
    return math.hypot(max(r[0] - x, 0, x - r[2]), max(r[1] - y, 0, y - r[3]))


def _d_seg(x, y, s_):
    x0, y0, x1, y1 = s_[:4]
    dx, dy = x1 - x0, y1 - y0
    l2 = dx * dx + dy * dy
    u = 0 if l2 == 0 else max(0, min(1, ((x - x0) * dx + (y - y0) * dy) / l2))
    return math.hypot(x - x0 - u * dx, y - y0 - u * dy)


def isolement(nom):
    return 0.35 if any(nom.endswith(f) or nom == net_repere(b, f) for f in FORTS) else 0.25


def chanfreiner():
    global restants
    restants = []
    pads = [q for f in b.GetFootprints() for q in f.Pads()]
    def tient(pts, w, code, nom, couche):
        iso = isolement(nom) + w / 2
        rects = [(mm(q.GetBoundingBox().GetLeft()), mm(q.GetBoundingBox().GetTop()), mm(q.GetBoundingBox().GetRight()),
                  mm(q.GetBoundingBox().GetBottom()), q.GetNetCode()) for q in pads if q.IsOnLayer(couche)]
        autres = [(mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y), mm(t.GetWidth()))
                  for t in b.GetTracks() if t.GetNetCode() != code and t.Type() != pcbnew.PCB_VIA_T and t.GetLayer() == couche]
        ronds = [(mm(t.GetPosition().x), mm(t.GetPosition().y), mm(t.GetWidth(pcbnew.F_Cu)) / 2)
                 for t in b.GetTracks() if t.GetNetCode() != code and t.Type() == pcbnew.PCB_VIA_T]
        for p0, p1 in zip(pts, pts[1:]):
            n_ = max(2, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / nm(0.05)))
            for k_ in range(n_ + 1):
                X_, Y_ = mm(p0[0] + (p1[0] - p0[0]) * k_ / n_), mm(p0[1] + (p1[1] - p0[1]) * k_ / n_)
                if any(r[4] != code and _d_rect(X_, Y_, r) < iso for r in rects):
                    return False
                if any(_d_seg(X_, Y_, a_) < iso + a_[4] / 2 for a_ in autres):
                    return False
                if any(math.hypot(X_ - cx, Y_ - cy) < iso + rr for cx, cy, rr in ronds):
                    return False
        return True
    faits = 0
    for _ in range(4):                        # a modified bend can create another one at the end of a short segment
        bouts = {}
        for t in b.GetTracks():
            if t.Type() == pcbnew.PCB_VIA_T or t.GetLength() == 0:
                continue
            for a_, o_ in ((t.GetStart(), t.GetEnd()), (t.GetEnd(), t.GetStart())):
                bouts.setdefault((t.GetLayer(), a_.x, a_.y), []).append((t, o_))
        vias_ = {(v.GetPosition().x, v.GetPosition().y) for v in b.GetTracks() if v.Type() == pcbnew.PCB_VIA_T}
        n_avant = faits
        for (c, x, y), l in bouts.items():
            if len(l) != 2 or (x, y) in vias_:
                continue
            q = pcbnew.VECTOR2I(x, y)
            if any(pd.IsOnLayer(c) and pd.HitTest(q) for pd in pads):
                continue
            (t1, o1), (t2, o2) = l
            if t1.GetNetCode() != t2.GetNetCode():
                continue
            l1, l2 = math.hypot(o1.x - x, o1.y - y), math.hypot(o2.x - x, o2.y - y)
            u1 = ((x - o1.x) / l1, (y - o1.y) / l1)        # arrival direction
            u2 = ((o2.x - x) / l2, (o2.y - y) / l2)        # departure direction
            cosv = max(-1.0, min(1.0, u1[0] * u2[0] + u1[1] * u2[1]))
            virage = math.acos(cosv)
            if virage <= math.radians(45.5):
                continue
            w = min(t1.GetWidth(), t2.GetWidth())
            d0 = min(max(nm(0.5), 1.2 * w), 0.45 * l1, 0.45 * l2)
            k = math.ceil(math.degrees(virage) / 45.0 - 0.01)   # number of bends after the cut
            alpha = virage / k
            sens = 1 if u1[0] * u2[1] - u1[1] * u2[0] > 0 else -1
            def tourne(v, a_):
                ca, sa = math.cos(a_), math.sin(a_)
                return (v[0] * ca - sens * v[1] * sa, sens * v[0] * sa + v[1] * ca)
            somme = [0.0, 0.0]
            for j in range(1, k):
                r_ = tourne(u1, j * alpha); somme[0] += r_[0]; somme[1] += r_[1]

            def coupe(d):
                pts = [(x - u1[0] * d, y - u1[1] * d)]
                if k > 1:
                    s_ = d * math.hypot(u1[0] + u2[0], u1[1] + u2[1]) / math.hypot(*somme)
                    for j in range(1, k):
                        r_ = tourne(u1, j * alpha)
                        pts.append((pts[-1][0] + s_ * r_[0], pts[-1][1] + s_ * r_[1]))
                else:
                    pts.append(None)
                pts[-1] = (x + u2[0] * d, y + u2[1] * d)
                return pts
            d = d0
            while d >= nm(0.05) and not tient(coupe(d), mm(w), t1.GetNetCode(), t1.GetNetname(), c):
                d *= 0.8
            if d < nm(0.05):
                restants.append(f"{t1.GetNetname()} ({mm(x) - OX:.2f} ; {mm(y) - OY:.2f})")
                continue
            pts = coupe(d)
            v_ = lambda p_: pcbnew.VECTOR2I(int(round(p_[0])), int(round(p_[1])))
            for t, o in ((t1, o1), (t2, None)):
                if t.GetStart().x == x and t.GetStart().y == y:
                    t.SetStart(v_(pts[0] if t is t1 else pts[-1]))
                else:
                    t.SetEnd(v_(pts[0] if t is t1 else pts[-1]))
            for p0, p1 in zip(pts, pts[1:]):
                n_ = pcbnew.PCB_TRACK(b)
                n_.SetStart(v_(p0)); n_.SetEnd(v_(p1)); n_.SetWidth(w); n_.SetLayer(c); n_.SetNet(t1.GetNet()); n_.SetLocked(True)
                b.Add(n_)
            faits += 1
            break                                   # the ends have changed: count again
        if faits == n_avant:
            break
    return faits


_coudes = 0
while True:
    _n = chanfreiner()
    _coudes += _n
    if _n == 0:
        break
print(f"{_coudes} coudes ramenes a 45 degres au plus ; restes a angle vif (pas la place) : {restants or 'aucun'}")
segments = [(mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y), mm(t.GetWidth()), t.GetNetname())
            for t in b.GetTracks() if t.Type() != pcbnew.PCB_VIA_T]


# ---------------------------------------------------------------------------------------------------------------
# 2. Ground vias
# ---------------------------------------------------------------------------------------------------------------
def rect(p):
    bb = p.GetBoundingBox()
    return mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())


obstacles = []    # (x0, y0, x1, y1, net) of the pads
for fp in b.GetFootprints():
    for p in fp.Pads():
        obstacles.append(rect(p) + (p.GetNetname(),))
cours = {}       # part outlines, as values (KiCad objects do not survive reloading the board)
for fp in b.GetFootprints():
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    if cy.OutlineCount():
        bb = cy.BBox()
        cours[fp.GetReference()] = (mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))
interdits = []    # via keepout zones: ESP32 antenna (in its footprint), fiducial discs (board)
for z in [z for fp in b.GetFootprints() for z in fp.Zones()] + list(b.Zones()):
    if z.GetIsRuleArea() and z.GetDoNotAllowVias():
        bb = z.GetBoundingBox()
        interdits.append((mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())))
bord = b.GetBoardEdgesBoundingBox()
BX0, BY0, BX1, BY1 = mm(bord.GetLeft()) + 1.0, mm(bord.GetTop()) + 1.0, mm(bord.GetRight()) - 1.0, mm(bord.GetBottom()) - 1.0
vias = []
for vx, vy, vd, vn in vias_fixes:
    vias.append((vx, vy))
    obstacles.append((vx - vd / 2, vy - vd / 2, vx + vd / 2, vy + vd / 2, vn))


def d_rect(x, y, r):
    x0, y0, x1, y1 = r[:4]
    return math.hypot(max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1))


def d_seg(x, y, s):
    x0, y0, x1, y1 = s[:4]
    dx, dy = x1 - x0, y1 - y0
    l2 = dx * dx + dy * dy
    u = 0 if l2 == 0 else max(0, min(1, ((x - x0) * dx + (y - y0) * dy) / l2))
    return math.hypot(x - x0 - u * dx, y - y0 - u * dy)


def libre(x, y, net, ref, rayon, cours_ok=False):
    if not (BX0 < x < BX1 and BY0 < y < BY1):
        return False
    for x0, y0, x1, y1 in interdits:
        if x0 - rayon < x < x1 + rayon and y0 - rayon < y < y1 + rayon:
            return False
    if any(o[4] != net and d_rect(x, y, o) < rayon + ISO for o in obstacles):
        return False
    if any(s[5] != net and d_seg(x, y, s) < rayon + s[4] / 2 + ISO for s in segments):
        return False
    if not cours_ok:
        for autre, (x0, y0, x1, y1) in cours.items():
            if autre != ref and autre != "U5" and x0 < x < x1 and y0 < y < y1:
                return False
    return True


def chemin_libre(xa, ya, xb, yb, net, ref, largeur):
    n = max(2, int(math.hypot(xb - xa, yb - ya) / 0.1))
    return all(libre(xa + (xb - xa) * k / n, ya + (yb - ya) * k / n, net, ref, largeur / 2, True) for k in range(0, n + 1))


def poser_via(x, y, net, depuis, largeur, d=VIA_D, t=VIA_T):
    w = pcbnew.PCB_VIA(b)
    w.SetPosition(pcbnew.VECTOR2I(nm(x), nm(y))); w.SetWidth(pcbnew.F_Cu, nm(d)); w.SetDrill(nm(t))
    w.SetNet(b.FindNet(net)); w.SetLocked(True)
    b.Add(w)
    vias.append((x, y))
    if depuis:
        segments.append((depuis[0], depuis[1], x, y, largeur, net))
        tr = pcbnew.PCB_TRACK(b)
        tr.SetStart(pcbnew.VECTOR2I(nm(depuis[0]), nm(depuis[1]))); tr.SetEnd(pcbnew.VECTOR2I(nm(x), nm(y)))
        tr.SetWidth(nm(largeur)); tr.SetLayer(pcbnew.F_Cu); tr.SetNet(b.FindNet(net)); tr.SetLocked(True)
        b.Add(tr)
    obstacles.append((x - d / 2, y - d / 2, x + d / 2, y + d / 2, net))


# A via in a pad, even of its own net, wicks the solder away (review: 11 vias in the ESP32 grounds)
pastilles = [rect(p) for fp in b.GetFootprints() for p in fp.Pads()]
sans, poses = [], 0
for fp in b.GetFootprints():
    ref = fp.GetReference()
    cx, cy = mm(fp.GetPosition().x), mm(fp.GetPosition().y)
    for p in fp.Pads():
        net = p.GetNetname()
        if net not in MASSES or p.GetAttribute() != pcbnew.PAD_ATTRIB_SMD or ref.startswith("NT") or ref == "U5":
            continue
        px, py = mm(p.GetPosition().x), mm(p.GetPosition().y)
        x0, y0, x1, y1 = rect(p)
        # already connected by hand (ground track drawn above up to a via): nothing to place
        if any(g[5] == net and (x0 <= g[0] <= x1 and y0 <= g[1] <= y1 or x0 <= g[2] <= x1 and y0 <= g[3] <= y1) for g in segments):
            continue
        w, h = x1 - x0, y1 - y0
        ux, uy = px - cx, py - cy
        # First along the long axis of the pad, moving away from the part; then in all directions
        if w > h * 1.2:
            dirs = [(1 if ux >= 0 else -1, 0)]
        elif h > w * 1.2:
            dirs = [(0, 1 if uy >= 0 else -1)]
        else:
            n = math.hypot(ux, uy)
            dirs = [(ux / n, uy / n)] if n > 0.05 else []
        dirs += [(1, 0), (-1, 0), (0, 1), (0, -1), (0.7071, 0.7071), (-0.7071, 0.7071), (0.7071, -0.7071), (-0.7071, -0.7071)]
        larg = 0.5 if net == "GNDPWR" else 0.3
        voulu = MULTI.get((ref, p.GetNumber()), 1)
        faits = 0
        for dx, dy in dirs:
            demi = abs(dx) * w / 2 + abs(dy) * h / 2
            for d in (demi + 0.6, demi + 1.0, demi + 1.5, demi + 2.2, demi + 3.0):
                x, y = px + dx * d, py + dy * d
                xs, ys = px + dx * demi, py + dy * demi      # pad edge: the track starts from there
                if libre(x, y, net, ref, VIA_D / 2) and all(math.hypot(vx - x, vy - y) >= VIA_D + 0.3 for vx, vy in vias) \
                        and all(d_rect(x, y, q) >= VIA_D / 2 + 0.1 for q in pastilles) \
                        and chemin_libre(xs, ys, x, y, net, ref, larg):
                    poser_via(x, y, net, (px, py), larg)
                    faits += 1; poses += 1
                    break
            if faits >= voulu:
                break
        if faits == 0:
            sans.append(f"{ref}.{p.GetNumber()}")
# ESP32 centre pad (9 squares of 1.45 mm at 1.97 pitch, GND): 4 vias at the crossings of the gaps, outside the
# squares (a via in a square wicked its solder away)
u5 = b.FindFootprintByReference("U5")
ux, uy = mm(u5.GetPosition().x), mm(u5.GetPosition().y)
for dx, dy in ((-0.985, -0.985), (0.985, -0.985), (-0.985, 0.985), (0.985, 0.985)):
    poser_via(ux + dx, uy + dy, "GND", None, 0, 0.6, 0.3)
print(f"{poses} vias de masse poses ; sans via : {sans or 'aucune'}")
pcbnew.SaveBoard(PCB, b)

# ---------------------------------------------------------------------------------------------------------------
# 3. No more autorouter (10/11/2026): everything is drawn above. Zones, doubling of the 3.3 V vias, stitching.
# ---------------------------------------------------------------------------------------------------------------
b = pcbnew.LoadBoard(PCB)

# +3V3: a second via at each layer change (Espressif guide: 2 at least; review 2 of 07/11/2026). Placed at 1 mm
# 0.9 to 1.4 mm from the first, on its track on one side, joined on the other side by a segment; only if everything stays 0.25 from
# other nets (pads, tracks, vias, Q1 copper) and outside the keepout zones. The following DRC decides. On the first
# routing of 07/11/2026: 3 layer changes out of 5 doubled, the other 2 without room (near the ESP32, between the measurements).
def doubler_vias(net="+3V3", marge=0.25):
    objets = []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            bb = p.GetBoundingBox()
            couches = {"F", "B"} if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else ({"B"} if p.IsOnLayer(pcbnew.B_Cu) else {"F"})
            objets.append((("r", mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())), couches, p.GetNetname()))
    for tr in b.GetTracks():
        if tr.GetClass() == "PCB_VIA":
            objets.append((("c", mm(tr.GetPosition().x), mm(tr.GetPosition().y), mm(tr.GetWidth(pcbnew.F_Cu)) / 2), {"F", "B"}, tr.GetNetname()))
        else:
            objets.append((("s", mm(tr.GetStart().x), mm(tr.GetStart().y), mm(tr.GetEnd().x), mm(tr.GetEnd().y), mm(tr.GetWidth()) / 2),
                           {"F" if tr.GetLayer() == pcbnew.F_Cu else "B"}, tr.GetNetname()))
    for z in b.Zones():          # copper of a net other than the grounds (Q1 VIN zone)
        if not z.GetIsRuleArea() and z.GetNetname() not in MASSES + (net,):
            bb = z.GetBoundingBox()
            objets.append((("r", mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())), {"F", "B"}, z.GetNetname()))

    # SMD pads of the net: a via never goes into them, even of the same net (the solder would leak into the hole; review 3 of
    # 13/11/2026: 6 second vias moved along their track right into the pad)
    cms = [f for f, c, n in objets if n == net and f[0] == "r" and c != {"F", "B"}]

    def eloigne(x, y, r, couches, via=False):
        if via and any(d_rect(x, y, f[1:5]) < r + 0.1 for f in cms):
            return False
        for f, c, n in objets:
            if n == net or not (c & couches):
                continue
            d = d_rect(x, y, f[1:5]) if f[0] == "r" else math.hypot(x - f[1], y - f[2]) - f[3] if f[0] == "c" else d_seg(x, y, f[1:5]) - f[5]
            if d < r + marge:
                return False
        return BX0 < x < BX1 and BY0 < y < BY1 and not any(x0 - r < x < x1 + r and y0 - r < y < y1 + r for x0, y0, x1, y1 in interdits)

    ajoutes = 0
    vias33 = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() == net]
    for v in vias33:
        vx, vy = mm(v.GetPosition().x), mm(v.GetPosition().y)
        if any(w is not v and math.hypot(mm(w.GetPosition().x) - vx, mm(w.GetPosition().y) - vy) < 1.6 for w in vias33):
            continue                                    # already doubled
        vr = mm(v.GetWidth(pcbnew.F_Cu)) / 2
        fait = False
        for t in [t for t in b.GetTracks() if t.GetClass() == "PCB_TRACK" and t.GetNetname() == net]:
            a, z = (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))
            if math.hypot(a[0] - vx, a[1] - vy) > 0.01:
                a, z = z, a
            longueur = math.hypot(z[0] - a[0], z[1] - a[1])
            if math.hypot(a[0] - vx, a[1] - vy) > 0.01:
                continue
            ux, uy = (z[0] - a[0]) / longueur, (z[1] - a[1]) / longueur
            autre = "B" if t.GetLayer() == pcbnew.F_Cu else "F"
            larg = mm(t.GetWidth())
            for pas in (0.9, 1.0, 1.2, 1.4):
                if longueur < pas + 0.1:
                    continue
                qx, qy = vx + ux * pas, vy + uy * pas
                if not eloigne(qx, qy, vr, {"F", "B"}, via=True) or \
                        not all(eloigne(vx + ux * pas * k / 10, vy + uy * pas * k / 10, larg / 2, {autre}) for k in range(11)):
                    continue
                w = pcbnew.PCB_VIA(b)
                w.SetPosition(pcbnew.VECTOR2I(nm(qx), nm(qy))); w.SetWidth(pcbnew.F_Cu, v.GetWidth(pcbnew.F_Cu)); w.SetDrill(v.GetDrill())
                w.SetNet(v.GetNet()); w.SetLocked(True); b.Add(w)
                tr = pcbnew.PCB_TRACK(b)
                tr.SetStart(pcbnew.VECTOR2I(nm(vx), nm(vy))); tr.SetEnd(pcbnew.VECTOR2I(nm(qx), nm(qy))); tr.SetWidth(t.GetWidth())
                tr.SetLayer(pcbnew.B_Cu if autre == "B" else pcbnew.F_Cu); tr.SetNet(v.GetNet()); tr.SetLocked(True); b.Add(tr)
                objets.append((("c", qx, qy, vr), {"F", "B"}, net))
                ajoutes += 1
                fait = True
                break
            if fait:
                break
    n = sum(1 for t in b.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() == net)
    print(f"{net} : {ajoutes} via(s) double(s), {n} vias en tout")


doubler_vias()

# Stitching vias: link the planes of both sides over the whole board (4 mm pitch), where nothing is in the way. The net is
# the one of the inner plane that contains the point (staircase boundary since 11/11/2026); nothing closer than 1.5 mm
# to the boundary
PLANS = {z.GetNetname(): z.Outline() for z in b.Zones() if not z.GetIsRuleArea() and z.GetLayer() == pcbnew.In2_Cu
         and z.GetNetname() in MASSES}


def plan_en(x, y):
    """Net of the ground plane that contains (x, y) and its whole 1.5 mm neighbourhood, or None near the boundary."""
    trouves = set()
    for dx, dy in ((0, 0), (1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5), (1.06, 1.06), (-1.06, 1.06), (1.06, -1.06), (-1.06, -1.06)):
        q = pcbnew.VECTOR2I(nm(x + dx), nm(y + dy))
        trouves.add(next((n for n, o in PLANS.items() if o.Contains(q)), None))
    return trouves.pop() if len(trouves) == 1 else None


obst = []          # (shape, net): ("r", x0, y0, x1, y1) pad, ("s", x0, y0, x1, y1, half-width) track, ("c", x, y, r) via
for fp in b.GetFootprints():
    for p in fp.Pads():
        bb = p.GetBoundingBox()
        obst.append((("r", mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())), p.GetNetname()))
for tr in b.GetTracks():
    if tr.GetClass() == "PCB_VIA":
        obst.append((("c", mm(tr.GetPosition().x), mm(tr.GetPosition().y), mm(tr.GetWidth(pcbnew.F_Cu)) / 2), tr.GetNetname()))
    else:
        obst.append((("s", mm(tr.GetStart().x), mm(tr.GetStart().y), mm(tr.GetEnd().x), mm(tr.GetEnd().y), mm(tr.GetWidth()) / 2), tr.GetNetname()))


def dist(x, y, f):
    if f[0] == "r":
        return d_rect(x, y, f[1:5])
    if f[0] == "c":
        return math.hypot(x - f[1], y - f[2]) - f[3]
    return d_seg(x, y, f[1:5]) - f[5]


# Nor in a copper zone of another net (Q1 copper): the via would drill a hole there for nothing
cuivres = []
for z in b.Zones():
    if not z.GetIsRuleArea() and z.GetNetname() not in MASSES:
        bb = z.GetBoundingBox()
        cuivres.append((mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())))
# Nor under a silkscreen text: vias are not covered by solder mask, the text would be clipped there
textes = []
for t in b.GetDrawings():
    if t.GetClass() == "PCB_TEXT" and t.GetLayer() == pcbnew.F_SilkS:
        bb = t.GetBoundingBox()
        textes.append((mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())))
coutures = 0
cousus = set()     # positions of the stitching vias: the clean-up may remove them
R = VIA_D / 2
_bb = b.GetBoardEdgesBoundingBox()
for gx in range(3, int(mm(_bb.GetWidth())) - 1, 4):
    for gy in range(3, int(mm(_bb.GetHeight())) - 1, 4):
        x, y = OX + gx, OY + gy
        net = plan_en(x, y)
        if net is None:
            continue
        if not libre(x, y, net, "", R):        # edge, antenna, part outlines
            continue
        if any(x0 - R - 0.3 < x < x1 + R + 0.3 and y0 - R - 0.3 < y < y1 + R + 0.3 for x0, y0, x1, y1 in cuivres + textes):
            continue
        if any(dist(x, y, f) < R + (0.3 if n != net else 0.6) for f, n in obst):
            continue
        poser_via(x, y, net, None, 0)
        cousus.add((round(x, 3), round(y, 3)))
        obst.append((("c", x, y, R), net))
        coutures += 1
print(f"{coutures} vias de couture")

# Teardrops (13/11/2026): at each arrival of a track at the centre of a pad or a via wider
# than it, a copper trapezoid of the same net widens the joint (holds against offset drilling, against tearing). The KiCad 9
# Python API does not have the editor generator: these are copper polygons carrying the net. Never on grounds
# nor on nets with a zone (already buried in copper); a teardrop closer than GOUTTE_ISO to another net is not placed.
GOUTTE_ISO = 0.3


def _d_pt_seg(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    l2 = vx * vx + vy * vy
    k = 0 if l2 == 0 else max(0, min(1, ((px - ax) * vx + (py - ay) * vy) / l2))
    return math.hypot(px - ax - k * vx, py - ay - k * vy)


def _croise(a, b, c, d):
    o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def _d_seg_seg(a, b, c, d):
    if _croise(a, b, c, d):
        return 0
    return min(_d_pt_seg(*a, *c, *d), _d_pt_seg(*b, *c, *d), _d_pt_seg(*c, *a, *b), _d_pt_seg(*d, *a, *b))


def gouttes():
    zones = {z.GetNetname() for z in b.Zones() if not z.GetIsRuleArea()}
    pads, autres = {}, []      # autres: (layers, net, segments [(a, b)], half-thickness)
    for fp in b.GetFootprints():
        for p in fp.Pads():
            bb = p.GetBoundingBox()
            x0, y0, x1, y1 = mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())
            couches = [c for c in (pcbnew.F_Cu, pcbnew.B_Cu) if p.IsOnLayer(c)]
            for c in couches:
                pads[(c, round(mm(p.GetPosition().x), 2), round(mm(p.GetPosition().y), 2))] = (p.GetNetname(), (x1 - x0) / 2, (y1 - y0) / 2, False)
            coins = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            autres.append((couches, p.GetNetname(), list(zip(coins, coins[1:] + coins[:1])), 0))
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            q = (mm(t.GetPosition().x), mm(t.GetPosition().y))
            r = mm(t.GetWidth(pcbnew.F_Cu)) / 2
            for c in (pcbnew.F_Cu, pcbnew.B_Cu):
                pads[(c, round(q[0], 2), round(q[1], 2))] = (t.GetNetname(), r, r, True)
            autres.append(([pcbnew.F_Cu, pcbnew.B_Cu], t.GetNetname(), [(q, q)], r))
        else:
            autres.append(([t.GetLayer()], t.GetNetname(), [((mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y)))],
                           mm(t.GetWidth()) / 2))
    posees = refusees = 0
    for t in list(b.GetTracks()):
        if t.GetClass() == "PCB_VIA" or t.GetNetname() in zones or t.GetNetname() in MASSES:
            continue
        w, couche = mm(t.GetWidth()), t.GetLayer()
        bouts = [(mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))]
        for e, o in (bouts, bouts[::-1]):
            cible = pads.get((couche, round(e[0], 2), round(e[1], 2)))
            lg = math.hypot(o[0] - e[0], o[1] - e[1])
            if not cible or cible[0] != t.GetNetname() or lg < 0.2:
                continue
            _, hx, hy, rond = cible
            ux, uy = (o[0] - e[0]) / lg, (o[1] - e[1]) / lg
            nx, ny = -uy, ux
            droit = abs(ux) < 0.01 or abs(uy) < 0.01
            if rond:
                bord, large, recul = hx, 2 * hx, 0.4 * hx
            elif droit:
                bord, large = (hx, 2 * hy) if abs(uy) < 0.01 else (hy, 2 * hx)
                recul = 0.6 * bord
            else:
                bord, large, recul = min(hx / abs(ux), hy / abs(uy)), 2 * min(hx, hy), 0
            lt = min(1.0, 0.6 * large, lg - bord - 0.05)
            if w >= 0.75 * large or lt < 0.15:
                continue
            hw = min(0.45 * large, 1.0)             # 2 mm wide at most, like the KiCad default setting
            poly = [(e[0] + ux * recul + nx * hw, e[1] + uy * recul + ny * hw),
                    (e[0] + ux * (bord + lt) + nx * w / 2, e[1] + uy * (bord + lt) + ny * w / 2),
                    (e[0] + ux * (bord + lt) - nx * w / 2, e[1] + uy * (bord + lt) - ny * w / 2),
                    (e[0] + ux * recul - nx * hw, e[1] + uy * recul - ny * hw)]
            cotes = list(zip(poly, poly[1:] + poly[:1]))
            if any(couche in cs and net != t.GetNetname() and min(_d_seg_seg(a, c, p, q) for a, c in cotes for p, q in segs) < ep + GOUTTE_ISO
                   for cs, net, segs, ep in autres):
                refusees += 1
                continue
            g = pcbnew.PCB_SHAPE(b)
            g.SetShape(pcbnew.SHAPE_T_POLY)
            g.SetLayer(couche)
            g.SetPolyPoints([pcbnew.VECTOR2I(nm(x), nm(y)) for x, y in poly])
            g.SetFilled(True)
            g.SetWidth(0)
            g.SetNet(t.GetNet())
            b.Add(g)
            posees += 1
    print(f"gouttes d'eau : {posees} posees, {refusees} refusees (a moins de {GOUTTE_ISO} mm d'un autre net)")


gouttes()
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PCB, b)

# Clean-up: orphan vias and track stubs that Freerouting sometimes leaves (DRC warnings via_dangling and
# track_dangling), removed as long as any remain; never the fixed items (power, grounds).
import json
for passe in range(4):
    rapport = os.path.join(T, "drc-nettoyage.json")
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "-o", rapport, PCB], capture_output=True)
    orphelins = [(i["pos"]["x"], i["pos"]["y"]) for v in json.load(open(rapport))["violations"]
                 if v["type"] in ("via_dangling", "track_dangling") for i in v["items"]]
    if not orphelins:
        break
    b = pcbnew.LoadBoard(PCB)
    retires = 0
    for tr in list(b.GetTracks()):
        couture = tr.GetClass() == "PCB_VIA" and (round(mm(tr.GetPosition().x), 3), round(mm(tr.GetPosition().y), 3)) in cousus
        if tr.IsLocked() and not couture:
            continue
        pts = [tr.GetPosition()] if tr.GetClass() == "PCB_VIA" else [tr.GetStart(), tr.GetEnd()]
        if any(abs(mm(q.x) - x) < 0.01 and abs(mm(q.y) - y) < 0.01 for q in pts for x, y in orphelins):
            b.Remove(tr); retires += 1
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(PCB, b)
    print(f"nettoyage {passe + 1} : {retires} orphelin(s) retire(s)")
    if not retires:
        break
n = sum(1 for t in b.GetTracks() if t.GetClass() == "PCB_TRACK")
v = sum(1 for t in b.GetTracks() if t.GetClass() == "PCB_VIA")
print(f"Route : {n} segments, {v} vias")
