# Schematic of the reservoir board v2 "niveau-pression" (docs/carte-reservoir-pcb.md): writes reservoir-board.kicad_sch.
# The schematic is GENERATED: edit this file, never the .kicad_sch.
#   python3 outils/schema.py && kicad-cli sch erc reservoir-board.kicad_sch
# Connections DRAWN WITH WIRES (04/11/2026, blocks 1 to 11): parts placed by one pin (anchor),
# s.fil / s.rail between the pins, grounds gathered by a common wire and a single symbol (masse), one label
# per named net (the names carry the track classes of the PCB). Labels only between blocks and around
# the ESP32. Block 12 (flags, test points, holes, fiducials) stays with labels.
# After any change: outils/connexions.py compares the netlist with the previous one, pin by pin.
# Grounds: GND (measurement) and GNDPWR (power), joined by NT1 at a single point.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kisch
from kisch import Schema

ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
kisch.LOCALES["carte-reservoir"] = os.path.join(ICI, "library", "reservoir-board.kicad_sym")   # project sym-lib-table
s = Schema("reservoir-board", "Reservoir board v2 · reservoir-board · custom board", "A2")


def g(v):
    return v * 2.54


R0603, C0603, C0805, C1206 = ("Resistor_SMD:R_0603_1608Metric", "Capacitor_SMD:C_0603_1608Metric",
                              "Capacitor_SMD:C_0805_2012Metric", "Capacitor_SMD:C_1206_3216Metric")
R2512, R1206, R0805 = "Resistor_SMD:R_2512_6332Metric", "Resistor_SMD:R_1206_3216Metric", "Resistor_SMD:R_0805_2012Metric"

# Passives in JLC stock, by displayed value (survey of 03/11/2026: docs/carte-reservoir-pcb.md, "Nomenclature JLC").
# 0603 resistors: UNI-ROYAL 0603WAF, all 1 % and Basic. Capacitors: the same value uses the same
# part everywhere (1 uF = 50 V, 10 uF and 22 uF = 25 V): fewer part numbers, fewer loading fees.
LCSC = {"10k": "C25804", "100k": "C25803", "1k": "C21190", "4.7k": "C23162", "5.1k": "C23186", "22": "C23345",
        "12k": "C22790", "100": "C22775", "56k": "C23206", "33k": "C4216", "330": "C17630", "47k": "C25819",
        "100 nF": "C14663", "1 uF": "C15849", "10 uF": "C15850", "22 uF": "C45783", "4.7 uF 50 V": "C29823",
        "10 uF 50 V": "C13585"}
# Same value, other package: one part per (value, footprint) pair
C0402 = "Capacitor_SMD:C_0402_1005Metric"
LCSC_BOITIER = {("10 nF", C0402): "C15195", ("100", R0805): "C17408", ("4.7k", R0805): "C17673", ("300", R1206): "C17887", ("1", R1206): "C17928"}
# Survey of 05/11/2026: no Extended resistor left. The 2512s (150 ohms, 1k) became grouped 300 ohms 1206 Basic
# (0.25 W); Preferred Extended = no loading fee in Economic assembly, same as a Basic part.


def lcsc(code, k):
    k["champs"] = {"LCSC": code, **k.get("champs", {})}
    return k


def R(ref, x, y, val, n1, n2, fp=R0603, angle=0, **k):
    s.composant(ref, "Device:R", g(x), g(y), val, fp, {"1": n1, "2": n2}, angle=angle,
                **lcsc(LCSC_BOITIER.get((val, fp)) or LCSC[val], k))


def C(ref, x, y, val, n1, n2, fp=C0603, **k):
    s.composant(ref, "Device:C", g(x), g(y), val, fp, {"1": n1, "2": n2}, **lcsc(LCSC_BOITIER.get((val, fp)) or LCSC[val], k))


def D(ref, x, y, lib, val, k_net, a_net, fp, code, **k):
    s.composant(ref, lib, g(x), g(y), val, fp, {"1": k_net, "2": a_net}, **lcsc(code, k))


def flag(n, x, y, net):
    s.composant(f"#FLG{n}", "power:PWR_FLAG", g(x), g(y), "PWR_FLAG", "", {"1": net}, sans_bom=True)


def tp(ref, x, y, net, nom):
    s.composant(ref, "Connector:TestPoint", g(x), g(y), nom, "TestPoint:TestPoint_Pad_D1.5mm", {"1": net}, sans_bom=True)


# =====================================================================
# 1 · 24 V input and supplies: DRAWN WITH WIRES (04/11/2026), in the direction of the current, from left to right.
#   top: connector -> Q1 (polarity) -> 24 V rail (TVS, reservoir capacitors) -> R44 / R31 / R32, DZ2 -> 12 V
#   bottom: 24 V -> LMR16006 -> L1 -> 3.3 V (no more 5 V or AP2112K since 05/11/2026)
# Coordinates in grid steps (2.54 mm); anchor = the pin placed at the given point.
# =====================================================================
B = s.b


def P(x, y):
    return (g(x), g(y))


def haut(net, x, y):
    s.alim(net, g(x), g(y), 0, 1)


def bas(net, xy):
    s.alim(net, xy[0], xy[1], 0, -1)


def nom(net, x, y, d=1):
    """Label on a wire, text to the right (d = 1) or to the left (d = -1). Only to connect two distant
    points (same name in two places): a label that connects nothing is just noise (05/11/2026). The
    board scripts refer to these unnamed nets by a reference pad (kpcb.REPERES)."""
    s.etiquette(net, g(x), g(y), d, 0)


def masse(net, pts, y, xs):
    """Grounds joined by a common wire at height y, a single symbol at xs: each point (pin or wire
    corner, in mm) drops vertically to the common wire."""
    for x, yp in pts:
        if abs(yp - g(y)) > 0.01:
            s.fil((x, yp), (x, g(y)))
    s.rail(*[(x, g(y)) for x, _ in pts], P(xs, y))
    s.alim(net, g(xs), g(y), 0, -1)


bx, by = 4, 4
s.cadre(g(bx), g(by), g(100), g(62), "1 · 24 V input, protections, 3.3 V and 12 V")

# Input, valve and pump: the same VH 2P connector (a single JLC part number), 1 = +24 V, 2 = 0 V or return.
VH2 = dict(symbole="Connector_Generic:Conn_01x02", empreinte="Connector_JST:JST_VH_S2P-VH_1x02_P3.96mm_Horizontal",
           champs={"LCSC": "C160355", "MPN": "S2P-VH(LF)(SN)"})
Y1 = by + 10
s.composant("J1", VH2["symbole"], g(bx + 9), g(Y1), "24 V · VH 2P", VH2["empreinte"],
            {"1": "VIN", "2": "GNDPWR"}, champs=VH2["champs"], manuel=True, miroir=True, ancre="1",
            ref_pos=P(bx + 6.2, Y1 - 0.3), val_pos=P(bx + 6.2, Y1 + 0.7), justif="right")
# No fuse (05/11/2026): dedicated 24 V supply of 5 A at most, short-circuit protected; on a
# failure, the board is replaced. The outputs protect themselves (BTT6050-1ERA, blocks 10 and 11).
s.composant("Q1", "Transistor_FET:Q_PMOS_GDS", g(bx + 22), g(Y1), "NCE60P50K", "Package_TO_SOT_SMD:TO-252-2",
            {"1": "POL_G", "2": "VIN", "3": "+24V"}, champs={"LCSC": "C130104"}, angle=90, manuel=True, ancre="2",
            ref_pos=P(bx + 24, Y1 - 2.6), val_pos=P(bx + 24, Y1 - 1.6))
D("DZ1", bx + 28, Y1, "Device:D_Zener", "MMSZ5242B", "+24V", "POL_G", "Diode_SMD:D_SOD-123", "C19077426", angle=270, manuel=True, ancre="1")
R("R1", bx + 24, Y1 + 4.5, "100k", "POL_G", "GNDPWR", manuel=True, ancre="1")
D("D1", bx + 34.5, Y1, "Diode:SMAJ28A", "SMAJ28A", "+24V", "GNDPWR", "Diode_SMD:D_SMA", "C19077545", angle=270, manuel=True, ancre="1")
# 24 V reservoir capacitors: 2 x 10 uF 50 V ceramic, each in series with 1 ohm 1206 (R49, R50; review 2 of 07/11/2026). Without
# damping, hot plugging (plug inserted with the supply on) rings at 43-51 V; the 47 uF electrolytic tried on
# 06/11 (real ESR 2 to 4 ohms according to its datasheet, not 0.35) only went down to 42-48 V: removed. With 1 ohm in series
# with each ceramic: 30 V at most in the 60 cases simulated with ideal 10 uF (review 2). Review 3 (13/11/2026): at
# 24 V, C1 / C7 are only 1.35 uF: 30-42 V (48 V worst case) and 2 to 5 times the pulse rating of the 1206s. Kept as
# is: plug the 24 V connector with the supply off.
C("C1", bx + 40, Y1, "10 uF 50 V", "+24V", "AMORT_1", C1206, manuel=True, ancre="1")
C("C7", bx + 47, Y1, "10 uF 50 V", "+24V", "AMORT_2", C1206, manuel=True, ancre="1")
R("R49", bx + 40, Y1 + 4.5, "1", "AMORT_1", "GNDPWR", R1206, manuel=True, ancre="1")
R("R50", bx + 47, Y1 + 4.5, "1", "AMORT_2", "GNDPWR", R1206, manuel=True, ancre="1")
C("C2", bx + 54, Y1, "1 uF", "+24V", "GNDPWR", manuel=True, ancre="1")
# 12 V for the XKC detectors: Zener regulator (05/11/2026), instead of the 78L09 and its input protection.
# XKC-Y25-V datasheet: 5 to 24 V, ripple 200 mV at most, and the -V model only without a strong inductive load on its
# supply (no spike protection): never the pump and valve 24 V directly.
# R44 + R31 + R32, 3 x 300 ohms 1206 in series (900 ohms): (24 - 12) / 900 = 13 mA for 2 x 5 mA at most; sensor
# cable short-circuited: 27 mA, 0.21 W per resistor (0.25 W). DZ2 12 V: XKC in the middle of their range; overvoltage
# at 45 V (TVS): 37 mA, 0.44 W briefly (0.5 W). C9: ~30 dB on the ripple.
R("R44", bx + 56, Y1, "300", "+24V", "R12V_A", R1206, angle=90, manuel=True, ancre="1")
R("R31", bx + 60, Y1, "300", "R12V_A", "R12V_B", R1206, angle=90, manuel=True, ancre="1")
R("R32", bx + 64, Y1, "300", "R12V_B", "+12V", R1206, angle=90, manuel=True, ancre="1")
C("C9", bx + 70, Y1, "4.7 uF 50 V", "+12V", "GND", C1206, manuel=True, ancre="1")
D("DZ2", bx + 77, Y1, "Device:D_Zener", "MMSZ5242B", "+12V", "GND", "Diode_SMD:D_SOD-123", "C19077426", angle=270, manuel=True, ancre="1")
# 12 V monitored by the ESP32 (IO6, ADC1): without it, an unpowered XKC detector can read "normal" (review)
R("R45", bx + 86, Y1, "56k", "+12V", "SENSE_12V", manuel=True, ancre="1")
R("R46", bx + 86, Y1 + 4, "10k", "SENSE_12V", "GND", manuel=True, ancre="1")
C("C32", bx + 90.5, Y1 + 3.5, "1 uF", "SENSE_12V", "GND", manuel=True, ancre="1")       # 19 Hz with the divider (8.5k)
s.rail(B("J1", "1"), B("Q1", "2"))
s.fil(B("J1", "2"), P(bx + 10, Y1 + 1))
s.rail(B("Q1", "3"), B("DZ1", "1"), P(bx + 31, Y1), B("D1", "1"), B("C1", "1"), B("C7", "1"), B("C2", "1"), B("R44", "1"))
s.fil(B("C1", "2"), B("R49", "1"))
s.fil(B("C7", "2"), B("R50", "1"))
s.rail(B("R44", "2"), B("R31", "1"))
s.rail(B("R31", "2"), B("R32", "1"))
s.rail(B("R32", "2"), P(bx + 68.5, Y1), B("C9", "1"), B("DZ2", "1"), P(bx + 82, Y1), B("R45", "1"))
# Power flag of the 12 V (supplied by R32, passive): placed on the wire, without a label
s.composant("#FLG5", "power:PWR_FLAG", g(bx + 68.5), g(Y1), "PWR_FLAG", "", {"1": "+12V"}, sans_bom=True, manuel=True,
            ancre="1", cache_valeur=True)
haut("+24V", bx + 31, Y1)
s.fil(B("Q1", "1"), B("R1", "1"))
s.rail(B("Q1", "1"), P(bx + 25, Y1 + 3), B("DZ1", "2"))
masse("GNDPWR", [P(bx + 10, Y1 + 1)] + [B(r, "2") for r in ("R1", "D1", "R49", "R50", "C2")], Y1 + 9, bx + 24)
masse("GND", [B(r, "2") for r in ("C9", "DZ2", "R46", "C32")], Y1 + 9, bx + 73)
haut("+12V", bx + 82, Y1)
s.rail(B("R45", "2"), P(bx + 86, Y1 + 3.5), B("R46", "1"))
s.rail(P(bx + 86, Y1 + 3.5), P(bx + 86.5, Y1 + 3.5), B("C32", "1"))
nom("SENSE_12V", bx + 86.5, Y1 + 3.5)
s.texte("Polarity: Q1 first conducts through its body diode, then DZ1 / R1 turn it on; reversed supply: blocked.", g(bx + 3), g(by + 23))
s.texte("D1: clamps 24 V surges; R49 / R50 (1 ohm) damp hot plugging. R44 / R31 / R32, DZ2, C9: 12 V for the two XKC sensors, 27 mA at most (shorted cable).", g(bx + 3), g(by + 25))
s.texte("R45 / R46: 12 V -> 1.82 V on IO6. No 12 V = sensors unpowered, so their state is unknown.", g(bx + 3), g(by + 27))

# LMR16006, at the bottom. X version (700 kHz): the Y (2.1 MHz) needs too short an on-time for 24 V -> 3.3 V
# (65 ns, below the 80 ns minimum); the X needs 196 ns. It outputs 3.3 V directly (05/11/2026): no more 5 V
# on the board, no more AP2112K. The 12 V only feeds the XKC detectors (block 7).
Y2 = by + 32
# USB: only for flashing, without the 24 V (05/11/2026). VBUS joins the 24 V rail through D4 (block 2): the
# buck then gets ~4.6 V and still regulates 3.3 V (it starts from 4 V, max threshold in the TI datasheet).
C("C3", bx + 8, Y2, "4.7 uF 50 V", "+24V", "GNDPWR", C1206, manuel=True, ancre="1",
  ref_pos=P(bx + 6.6, Y2 + 1.2), val_pos=P(bx + 6.6, Y2 + 2), justif="right")
R("R2", bx + 16, Y2, "100k", "+24V", "BUCK_EN", manuel=True, ancre="1",
  ref_pos=P(bx + 15.4, Y2 + 1.2), val_pos=P(bx + 15.4, Y2 + 2), justif="right")
s.composant("U1", "Regulator_Switching:LMR16006YQ", g(bx + 21), g(Y2 + 1), "LMR16006XDDCR", "Package_TO_SOT_SMD:SOT-23-6",
            {"1": "BUCK_CB", "2": "GNDPWR", "3": "BUCK_FB", "4": "BUCK_EN", "5": "+24V", "6": "BUCK_SW"},
            champs={"LCSC": "C87080"}, manuel=True, ancre="5")
C("C4", bx + 36, Y2, "1 uF", "BUCK_CB", "BUCK_SW", manuel=True, ancre="1")     # 1 uF: TI 9.2.2.6, Vin close to Vout on USB
D("D2", bx + 40, Y2 + 3, "Diode:SS16", "SS16", "BUCK_SW", "GNDPWR", "Diode_SMD:D_SMA", "C18199176", angle=270, manuel=True, ancre="1")
s.composant("L1", "Device:L", g(bx + 44), g(Y2 + 3), "22 uH", "Inductor_SMD:L_Sunlord_SWPA5040S",
            {"1": "BUCK_SW", "2": "+3V3"}, champs={"LCSC": "C68434", "MPN": "SWPA5040S220MT"}, angle=90, manuel=True, ancre="1")
R("R3", bx + 52, Y2 + 3, "33k", "+3V3", "BUCK_FB", manuel=True, ancre="1")       # 3.29 V = 0.765 x (1 + 33k / 10k)
R("R4", bx + 52, Y2 + 8, "10k", "BUCK_FB", "GNDPWR", manuel=True, ancre="1")
C("C5", bx + 57, Y2 + 3, "22 uF", "+3V3", "GNDPWR", C0805, manuel=True, ancre="1")
C("C6", bx + 62, Y2 + 3, "22 uF", "+3V3", "GNDPWR", C0805, manuel=True, ancre="1")
C("C8", bx + 90, Y2 + 3, "10 uF", "+3V3", "GND", C0805, manuel=True, ancre="1")
# 24 V -> buck input, EN pulled to 24 V by R2
s.rail(P(bx + 5, Y2), B("C3", "1"), B("R2", "1"), P(bx + 19, Y2))
haut("+24V", bx + 5, Y2)
s.fil(P(bx + 19, Y2), P(bx + 19, Y2 + 1), B("U1", "5"))
s.rail(B("R2", "2"), P(bx + 17, Y2 + 3), B("U1", "4"))
# Bootstrap CB - SW, switching node, freewheeling diode, inductor
s.fil(B("U1", "1"), P(bx + 33, Y2 + 1), P(bx + 33, Y2), B("C4", "1"))
s.rail(B("U1", "6"), P(bx + 32, Y2 + 3), B("C4", "2"), B("D2", "1"), B("L1", "1"))
# Buck 3.3 V: feedback divider R3 / R4 to FB, output capacitors, C8 for the board
s.rail(B("L1", "2"), P(bx + 48, Y2 + 3), B("R3", "1"), B("C5", "1"), B("C6", "1"), B("C8", "1"), P(bx + 94, Y2 + 3))
# FB feedback: a wire from the R3 / R4 divider to the FB pin; it crosses the D2 ground drop (no junction)
s.rail(B("R3", "2"), P(bx + 52, Y2 + 7), B("R4", "1"))
s.fil(B("U1", "3"), P(bx + 33, Y2 + 5), P(bx + 33, Y2 + 7), P(bx + 45, Y2 + 7), P(bx + 52, Y2 + 7))
masse("GNDPWR", [B(r, "2") for r in ("C3", "U1", "D2", "R4", "C5", "C6")], Y2 + 13, bx + 26)
haut("+3V3", bx + 94, Y2 + 3)
s.alim("GND", *B("C8", "2"), 0, -1)
s.texte("LMR16006X: 3.29 V = 0.765 V x (1 + 33k / 10k), no other regulator. On USB alone (flashing), D4 puts ~4.6 V on the 24 V rail.", g(bx + 3), g(by + 52))
s.texte("Grounds: GNDPWR for the input and the buck, GND (measurement) for the XKC 12 V, C8 and their capacitors.", g(bx + 3), g(by + 54))

# =====================================================================
# 2 · USB-C: D+ / D- directly to the ESP32; VBUS -> D4 -> 24 V rail (flash without the 24 V). CC by labels.
# USBLC6 (U4) removed on 05/11/2026: USB is only used for flashing, on the bench; the ESP32 has its built-in protection.
# =====================================================================
bx = 102
s.cadre(g(bx), g(by), g(140), g(62), "2 · USB-C: flashing, logs, bench use")
s.composant("J2", "Connector:USB_C_Receptacle_USB2.0_16P", g(bx + 8), g(by + 30), "USB-C", "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12",
            {"A1": "GND", "B1": "GND", "A12": "GND", "B12": "GND", "S1": "GND", "A4": "VBUS", "A9": "VBUS", "B4": "VBUS", "B9": "VBUS",
             "A5": "CC1", "B5": "CC2", "A6": "USB_DP", "B6": "USB_DP", "A7": "USB_DN", "B7": "USB_DN", "A8": None, "B8": None},
            champs={"LCSC": "C165948", "MPN": "TYPE-C-31-M-12"}, manuel=True, ref_pos=P(bx + 4, by + 21.5), val_pos=P(bx + 4, by + 22.5),
            justif="left")
C("C31", bx + 31, by + 24, "1 uF", "VBUS", "GND", manuel=True, ancre="1")   # VBUS decoupled near the connector (kicad-happy)
D("D4", bx + 34, by + 24, "Diode:SS16", "SS16", "+24V", "VBUS", "Diode_SMD:D_SMA", "C18199176", angle=270, manuel=True, ancre="2")
R("R5", bx + 8, by + 49, "5.1k", "CC1", "GND", manuel=True, ancre="1")
R("R6", bx + 16, by + 49, "5.1k", "CC2", "GND", manuel=True, ancre="1")
# VBUS: connector -> C31 -> D4 -> 24 V rail
s.rail(B("J2", "A4"), P(bx + 17, by + 24), B("C31", "1"), B("D4", "2"))
s.alim("+24V", *B("D4", "1"), 0, 1)        # blocks the 24 V toward the PC if both are connected by mistake
# D- (A7, B7) and D+ (A6, B6): joined at the connector, then to the ESP32
s.rail(B("J2", "A7"), P(bx + 15.5, by + 29), P(bx + 18.5, by + 29))
nom("USB_DN", bx + 18.5, by + 29)
s.fil(B("J2", "B7"), P(bx + 15.5, by + 30), P(bx + 15.5, by + 29))
s.fil(B("J2", "A6"), P(bx + 15.5, by + 31), P(bx + 17.5, by + 31), P(bx + 17.5, by + 30), P(bx + 18.5, by + 30))
nom("USB_DP", bx + 18.5, by + 30)
s.fil(B("J2", "B6"), P(bx + 15.5, by + 32), P(bx + 15.5, by + 31))
# CC1 / CC2: 5.1k to ground (USB-C sink: a charger then supplies its 5 V)
for cc, y in (("CC1", by + 26), ("CC2", by + 27)):
    s.fil(B("J2", "A5" if cc == "CC1" else "B5"), P(bx + 16, y))
    nom(cc, bx + 16, y)
for r, cc in (("R5", "CC1"), ("R6", "CC2")):
    x, y = B(r, "1")
    s.fil((x - g(3), y - g(1)), (x, y - g(1)), (x, y))
    s.etiquette(cc, x - g(3), y - g(1), 1, 0)
masse("GND", [B("J2", "S1"), B("J2", "A1"), B("C31", "2")], by + 41, bx + 24)
masse("GND", [B("R5", "2"), B("R6", "2")], by + 54, bx + 12)
s.texte("D+ and D- of the connector joined (reversible connector), straight to the ESP32. R5 / R6: USB-C sink.", g(bx + 2), g(by + 57))

# =====================================================================
# 3 · ESP32-C6-MINI-1: supply and EN by wires; signals by labels (they go to all the blocks)
# =====================================================================
bx = 142
s.cadre(g(bx), g(by), g(196), g(62), "3 · ESP32-C6-MINI-1-N4")
GND_U5 = ["1", "2", "11", "14"] + [str(n) for n in range(36, 54)]
s.composant("U5", "RF_Module:ESP32-C6-MINI-1", g(bx + 27), g(by + 31), "ESP32-C6-MINI-1-N4", "RF_Module:ESP32-C6-MINI-1",
            # Pinout of 12/11/2026 (power on the left; validated by ESPHome on 13/11, firmware/carte-reservoir-brochage.yaml):
            # left side of the module: valve ADC IO2, valve command IO3, pump ADC IO4, pump command IO5;
            # bottom: 24 V IO0, loop IO1, 12 V IO6, XKC HAUT IO7, USB IO12 / IO13, XKC BAS IO14, IO8 (R9), BOOT IO9,
            # 1-Wire IO18; right side, in J7 order: MOSI IO19, SCK IO20, CS IO21, D/C IO22, RES IO23, BUSY IO17
            # (RXD0), then LED IO16 (TXD0). IO15 (strapping pin) left free: an XKC would drive it at boot
            {"5": "ADC_VALVE", "6": "CMD_VALVE", "9": "ADC_PUMP", "10": "CMD_PUMP",
             "12": "ADC_24V", "13": "ADC_LOOP", "15": "SENSE_12V", "16": "XKC_HIGH", "22": "IO8_PU", "23": "BOOT", "8": "EN",
             "17": "USB_DN", "18": "USB_DP", "19": "XKC_LOW", "20": None, "24": "ONEWIRE", "25": "DISP_MOSI",
             "26": "DISP_SCK", "27": "DISP_CS", "28": "DISP_DC", "29": "DISP_RES", "30": "DISP_BUSY", "31": "LED",       # LED on TXD0 / IO16 (11/11/2026): right side, toward the right edge; blinks at boot (ROM log)
             "3": "+3V3", **{n: "GND" for n in GND_U5}},
            champs={"LCSC": "C5736265"}, manuel={"3", "8", *GND_U5}, ref_pos=P(bx + 28.5, by + 20), val_pos=P(bx + 28.5, by + 21),
            justif="left")
R("R7", bx + 14, by + 19, "10k", "+3V3", "EN", manuel=True, ancre="1")
C("C12", bx + 11, by + 23, "1 uF", "EN", "GND", manuel=True, ancre="1")
s.composant("SW1", "Switch:SW_Push", g(bx + 6), g(by + 23), "RESET", "carte-reservoir:SW_XUNPU_TS-1088", {"1": "EN", "2": "GND"},
            champs={"LCSC": "C720477"}, angle=270, manuel=True, ancre="1", ref_pos=P(bx + 5.2, by + 24.6), val_pos=P(bx + 5.2, by + 25.6),
            justif="right")
C("C13", bx + 37, by + 16, "22 uF", "+3V3", "GND", C0805, manuel=True, ancre="1")   # 22 uF + 100 nF: Espressif reference
C("C14", bx + 42, by + 16, "100 nF", "+3V3", "GND", manuel=True, ancre="1")
# 3.3 V: a single symbol, the 3V3 pin, the EN pull resistor and the two capacitors on the same wire
s.fil(B("U5", "3"), P(bx + 27, by + 16))
s.rail(P(bx + 14, by + 16), P(bx + 22, by + 16), P(bx + 27, by + 16), B("C13", "1"), B("C14", "1"))
s.fil(B("R7", "1"), P(bx + 14, by + 16))
haut("+3V3", bx + 22, by + 16)
masse("GND", [B("C13", "2"), B("C14", "2")], by + 20.5, bx + 40)
# EN: pull resistor R7, delay C12, RESET button
s.rail(B("SW1", "1"), B("C12", "1"), P(bx + 14, by + 23), P(bx + 17, by + 23), B("U5", "8"))
s.fil(B("R7", "2"), P(bx + 14, by + 23))
masse("GND", [B("SW1", "2"), B("C12", "2")], by + 29, bx + 9)
s.fil(B("U5", "1"), P(bx + 27, by + 43))
s.alim("GND", g(bx + 27), g(by + 43), 0, -1)
# Boot and LED, at the bottom: by labels to the ESP32 pins
R("R8", bx + 9, by + 45, "10k", "+3V3", "BOOT", manuel=True, ancre="1")
s.composant("SW2", "Switch:SW_Push", g(bx + 13), g(by + 48), "BOOT", "carte-reservoir:SW_XUNPU_TS-1088", {"1": "BOOT", "2": "GND"},
            champs={"LCSC": "C720477"}, angle=270, manuel=True, ancre="1")
R("R9", bx + 24, by + 45, "10k", "+3V3", "IO8_PU", manuel=True, ancre="1")
R("R10", bx + 33, by + 48, "100", "LED", "LED_A", angle=90, manuel=True, ancre="1")   # 2 to 7 mA: LED seen from the side (05/11/2026)
s.composant("D5", "Device:LED", g(bx + 42), g(by + 48), "green LED", "LED_SMD:LED_0805_2012Metric", {"1": "GND", "2": "LED_A"},
            champs={"LCSC": "C2297", "MPN": "KT-0805G"}, angle=180, manuel=True, ancre="2")
for r in ("R8", "R9"):
    haut("+3V3", *[v / 2.54 for v in B(r, "1")])
s.rail(P(bx + 4, by + 48), B("R8", "2"), B("SW2", "1"))
nom("BOOT", bx + 4, by + 48)
s.rail(P(bx + 19, by + 48), B("R9", "2"))
nom("IO8_PU", bx + 19, by + 48)
s.rail(P(bx + 29, by + 48), B("R10", "1"))
nom("LED", bx + 29, by + 48)
s.rail(B("R10", "2"), P(bx + 37, by + 48), B("D5", "2"))
s.fil(B("D5", "1"), P(bx + 47, by + 48))
masse("GND", [B("SW2", "2"), P(bx + 47, by + 48)], by + 53, bx + 13)
s.texte("Strapping pins: IO4 (pump current) and IO5 (pump control) have no effect outside SDIO, IO15 free; IO8 and IO9 pulled up to 3.3 V.", g(bx + 3), g(by + 57))

# =====================================================================
# 4 · Measurements: ESP32-C6 ADC (05/11/2026: ADS1115 removed). Text only: the inputs arrive
#     by labels on IO0, IO1, IO2, IO4 and IO6, their RC filters are in blocks 6, 5, 10, 11 and 1.
# =====================================================================
bx = 198
s.cadre(g(bx), g(by), g(230), g(62), "4 · Measurements: ESP32-C6 ADC")
for k, t in enumerate(("IO1 level, IO0 24 V, IO6 12 V:", "  range 0-3.3 V (12 dB attenuation).",
                       "IO2 valve, IO4 pump: range 0-3.3 V too,", "  current / 1500 into 1k (BTT6050-1ERA).",
                       "Level: 2-point calibration, Wi-Fi on.", "Filter capacitors next to the ESP32.",
                       "Level through 47k: probe cable",
                       "  shorted, 0.1 mA into the ESP32.")):
    s.texte(t, g(bx + 2), g(by + 10 + 3 * k))

# =====================================================================
# 5 · 4-20 mA sensor (TL-136): 24 V -> R13 // R11 + R14 // R12 (limiting) -> sensor -> shunt R15 // R30 -> GND; R16 / C16 -> IO1
# 300 ohms 1206 Basic in parallel pairs (05/11/2026, instead of the 150 ohms 2512 Extended): cable short-circuited,
# 53 mA, 0.21 W per resistor (0.25 W). Shunt: two 1 % in parallel, still 150 ohms at 1 %.
# =====================================================================
bx, by = 4, 64
# Sensors: an XH connector with the exact number of wires (06/11/2026): XKC in 4P, SONDE in 2P, TEMP in 3P. Two
# more JLC part numbers (+6.14 $ per order). Pins in order starting from 1.
XH4 = dict(symbole="Connector_Generic:Conn_01x04", empreinte="Connector_JST:JST_XH_S4B-XH-A_1x04_P2.50mm_Horizontal",
           champs={"LCSC": "C157925", "MPN": "S4B-XH-A(LF)(SN)"})
XH3 = dict(symbole="Connector_Generic:Conn_01x03", empreinte="Connector_JST:JST_XH_S3B-XH-A_1x03_P2.50mm_Horizontal",
           champs={"LCSC": "C157928", "MPN": "S3B-XH-A(LF)(SN)"})
XH2 = dict(symbole="Connector_Generic:Conn_01x02", empreinte="Connector_JST:JST_XH_S2B-XH-A_1x02_P2.50mm_Horizontal",
           champs={"LCSC": "C157931", "MPN": "S2B-XH-A(LF)(SN)"})
s.cadre(g(bx), g(by), g(52), g(108), "5 · TL-136 4-20 mA probe · XH 2P")
s.composant("J3", XH2["symbole"], g(bx + 10), g(by + 20), "PROBE · XH 2P", XH2["empreinte"],
            {"1": "LOOP_P", "2": "LOOP_RET"}, champs=XH2["champs"], manuel=True, miroir=True, ancre="1",
            ref_pos=P(bx + 7.2, by + 20.3), val_pos=P(bx + 7.2, by + 21.3), justif="right")
R("R13", bx + 16, by + 10, "300", "+24V", "BOUCLE_M", R1206, manuel=True, ancre="1")
R("R11", bx + 20, by + 10, "300", "+24V", "BOUCLE_M", R1206, manuel=True, ancre="1")
R("R14", bx + 16, by + 14, "300", "BOUCLE_M", "LOOP_P", R1206, manuel=True, ancre="1")
R("R12", bx + 20, by + 14, "300", "BOUCLE_M", "LOOP_P", R1206, manuel=True, ancre="1")
R("R15", bx + 13, by + 21, "300", "LOOP_RET", "GND", R1206, manuel=True, ancre="1")
R("R30", bx + 17, by + 21, "300", "LOOP_RET", "GND", R1206, manuel=True, ancre="1")
# 47k + 100 nF: 34 Hz, and a short-circuited sensor cable (8 V on the shunt) only sends 0.1 mA into the ESP32
R("R16", bx + 24, by + 21, "47k", "LOOP_RET", "ADC_LOOP", angle=90, manuel=True, ancre="1")
# Measurement filters around 15 to 35 Hz (04/11/2026, the author: 300 Hz to 1.6 kHz before): a water level moves in
# seconds, the buck spikes (700 kHz) and Wi-Fi bursts stay out. Capacitors placed close to the ESP32.
C("C16", bx + 30, by + 21, "100 nF", "ADC_LOOP", "GND", manuel=True, ancre="1")     # 34 Hz with R16
haut("+24V", bx + 16, by + 10)
s.rail(B("R13", "1"), B("R11", "1"))
s.rail(B("R13", "2"), P(bx + 16, by + 13.5), B("R14", "1"))
s.rail(B("R13", "2"), B("R11", "2"))
s.rail(B("R14", "1"), B("R12", "1"))
s.rail(B("R14", "2"), B("R12", "2"))
s.fil(B("R14", "2"), P(bx + 16, by + 20), P(bx + 11, by + 20), B("J3", "1"))
s.rail(B("J3", "2"), B("R15", "1"), B("R30", "1"), B("R16", "1"))
s.rail(B("R16", "2"), B("C16", "1"), P(bx + 32, by + 21))
nom("ADC_LOOP", bx + 32, by + 21)
masse("GND", [B("R15", "2"), B("R30", "2"), B("C16", "2")], by + 27, bx + 21)
s.texte("XH 2P: 1 red + · 2 black -. 300 ohm current limit: 53 mA at most if the cable is shorted.", g(bx + 3), g(by + 36))
s.texte("4 mA -> 0.60 V · 20 mA -> 3.00 V on IO1. Shunt to GND (measurement).", g(bx + 3), g(by + 39))

# =====================================================================
# 6 · 24 V measurement: divider R17 / R18, filter C17 -> IO0
# =====================================================================
bx = 54
s.cadre(g(bx), g(by), g(74), g(108), "6 · 24 V measurement")
R("R17", bx + 6, by + 10, "100k", "+24V", "ADC_24V", manuel=True, ancre="1")
R("R18", bx + 6, by + 15, "12k", "ADC_24V", "GND", manuel=True, ancre="1")
C("C17", bx + 10, by + 14, "1 uF", "ADC_24V", "GND", manuel=True, ancre="1")         # 15 Hz with the divider (10.7k)
haut("+24V", bx + 6, by + 10)
s.rail(B("R17", "2"), P(bx + 6, by + 14), B("R18", "1"))
s.rail(P(bx + 6, by + 14), B("C17", "1"), P(bx + 13, by + 14))
nom("ADC_24V", bx + 13, by + 14)
masse("GND", [B("R18", "2"), B("C17", "2")], by + 21, bx + 6)
s.texte("24 V -> 2.57 V on IO0", g(bx + 3), g(by + 36))

# =====================================================================
# 7 · XKC-Y25-V detectors: 12 V and ground at the connector, output through a diode to the input pulled to 3.3 V
# =====================================================================
bx = 76
s.cadre(g(bx), g(by), g(158), g(108), "7 · XKC-Y25-V sensors · XH 4P, 12 V")
for i, (nomc, jr, mode, ponte) in enumerate((("LOW", "J4", "JP1", True), ("HIGH", "J5", "JP2", False))):
    ox = bx + 3 + i * 41
    n = 18 + i * 2
    rp, rs = f"R{19 + 2 * i}", f"R{20 + 2 * i}"
    d = f"D{6 + i}"
    s.composant(jr, XH4["symbole"], g(ox + 6), g(by + 14), f"{nomc} · XH 4P", XH4["empreinte"],
                {"1": "+12V", "2": f"XKC_{nomc}_OUT", "3": "GND", "4": f"XKC_{nomc}_MODE"}, champs=XH4["champs"],
                manuel=True, miroir=True, ancre="1", ref_pos=P(ox + 3.2, by + 14.3), val_pos=P(ox + 3.2, by + 15.3), justif="right")
    s.composant(mode, "Jumper:SolderJumper_2_Bridged" if ponte else "Jumper:SolderJumper_2_Open", g(ox + 8), g(by + 19),
                "closed: LOW" if ponte else "open: HIGH",
                "Jumper:SolderJumper-2_P1.3mm_Bridged_RoundedPad1.0x1.5mm" if ponte else "Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm",
                {"1": f"XKC_{nomc}_MODE", "2": "GND"}, sans_bom=True, angle=270, manuel=True, ancre="1",
                ref_pos=P(ox + 7.2, by + 20.2), val_pos=P(ox + 7.2, by + 21.2), justif="right")
    C(f"C{n + 1}", ox + 11, by + 9, "100 nF", "+12V", "GND", manuel=True, ancre="1")
    D(d, ox + 15, by + 15, "Device:D_Schottky", "BAT54WS", f"XKC_{nomc}_OUT", f"XKC_{nomc}_N", "Diode_SMD:D_SOD-323", "C7502694",
      manuel=True, ancre="1")
    R(rp, ox + 24, by + 12, "10k", "+3V3", f"XKC_{nomc}_N", manuel=True, ancre="1")
    C(f"C{n}", ox + 27, by + 15, "100 nF", f"XKC_{nomc}_N", "GND", manuel=True, ancre="1")
    R(rs, ox + 30, by + 15, "1k", f"XKC_{nomc}_N", f"XKC_{nomc}", angle=90, manuel=True, ancre="1")
    # 12 V: upward, decoupled by C19 / C21 as close as possible to the connector
    s.fil(B(jr, "1"), P(ox + 8, by + 14), P(ox + 8, by + 9))
    s.rail(P(ox + 8, by + 9), B(f"C{n + 1}", "1"))
    haut("+12V", ox + 8, by + 9)
    s.alim("GND", *B(f"C{n + 1}", "2"), 0, -1)
    # output -> diode -> node pulled to 3.3 V by R19 / R21, filter C18 / C20, R20 / R22 to the ESP32
    s.rail(B(jr, "2"), P(ox + 7, by + 15), B(d, "1"))
    s.rail(B(d, "2"), P(ox + 18.5, by + 15), B(rp, "2"), B(f"C{n}", "1"), B(rs, "1"))
    haut("+3V3", ox + 24, by + 12)
    s.fil(B(rs, "2"), P(ox + 34, by + 15))
    nom(f"XKC_{nomc}", ox + 34, by + 15)
    # mode: solder jumper to ground; connector ground through the same common wire
    s.fil(B(jr, "4"), P(ox + 8, by + 17), B(mode, "1"))
    s.fil(B(jr, "3"), P(ox + 10, by + 16))
    masse("GND", [B(mode, "2"), P(ox + 10, by + 16), B(f"C{n}", "2")], by + 24, ox + 10)
s.texte("Supplied plug: 1 brown +12 V · 2 yellow output · 3 blue GND · 4 black mode.", g(bx + 3), g(by + 36))
s.texte("JP1 closed: LOW, inverted mode (water = output low). JP2 open: HIGH, direct mode (water = output high).", g(bx + 3), g(by + 39))
s.texte("Normal state = input low; sensor unplugged or cable cut = input high = alarm.", g(bx + 3), g(by + 42))

# =====================================================================
# 8 · DS18B20 sensor: 3.3 V through R23 (C24), data through R24 to ONEWIRE pulled by R25, TVS D8
# =====================================================================
bx = 160
# XH 3P (06/11/2026), pinout 1 DATA, 2 GND, 3 3.3 V: the order of 04/11 without the empty pin, the sensor is crimped
# the same way. A narrower plug fits askew into a wider connector (XH: no per-pin keying). The 3P sensor
# in an XKC connector (4P) pushed to the pin 1 side: DATA on +12 V (900 ohms), ~26 mA into its protection
# diode, sensor probably destroyed; pushed to the other side, no damage. Connectors and cables labelled.
s.cadre(g(bx), g(by), g(198), g(108), "8 · DS18B20 probe · XH 3P")
bx += 3
s.composant("J6", XH3["symbole"], g(bx + 6), g(by + 15), "TEMP · XH 3P", XH3["empreinte"],
            {"1": "TEMP_DATA", "2": "GND", "3": "TEMP_VCC"}, champs=XH3["champs"], manuel=True, miroir=True, ancre="1",
            ref_pos=P(bx + 3.2, by + 15.3), val_pos=P(bx + 3.2, by + 16.3), justif="right")
# R23 in 0805: 0.11 W if the sensor 3.3 V is short-circuited in the cable (0603: 0.1 W)
R("R23", bx + 21, by + 25, "100", "+3V3", "TEMP_VCC", R0805, angle=270, manuel=True, ancre="1")
C("C24", bx + 11, by + 25, "100 nF", "TEMP_VCC", "GND", manuel=True, ancre="1")
s.composant("D8", "Device:D_TVS", g(bx + 14), g(by + 15), "H3V3SD3B", "Diode_SMD:D_SOD-323", {"1": "TEMP_DATA", "2": "GND"},
            champs={"LCSC": "C20615802"}, angle=270, manuel=True, ancre="1")      # bidirectional, 3.3 V, 1 pF (Preferred)
R("R24", bx + 18, by + 15, "100", "TEMP_DATA", "ONEWIRE", angle=90, manuel=True, ancre="1")
R("R25", bx + 24, by + 12, "4.7k", "+3V3", "ONEWIRE", manuel=True, ancre="1")
s.fil(B("R23", "1"), P(bx + 23, by + 25))
haut("+3V3", bx + 23, by + 25)
haut("+3V3", bx + 24, by + 12)
# 3.3 V from below, left of the ground: no crossing
s.fil(B("J6", "3"), P(bx + 8, by + 17), P(bx + 8, by + 25))
s.rail(P(bx + 8, by + 25), B("C24", "1"), P(bx + 12.5, by + 25), B("R23", "2"))
s.alim("GND", *B("C24", "2"), 0, -1)
s.rail(B("J6", "1"), P(bx + 8, by + 15), B("D8", "1"), B("R24", "1"))
s.rail(B("R24", "2"), B("R25", "2"), P(bx + 27, by + 15))
nom("ONEWIRE", bx + 27, by + 15)
s.fil(B("J6", "2"), P(bx + 10, by + 16))
masse("GND", [P(bx + 10, by + 16), B("D8", "2")], by + 21, bx + 12)
s.texte("1 DATA · 2 GND · 3 red 3.3 V", g(bx + 3), g(by + 40))
s.texte("colours from the listing, to be checked", g(bx + 3), g(by + 42.5))

# =====================================================================
# 9 · E-paper display: XH 8P connector, 5 V decoupled by C25, SPI by labels
# =====================================================================
bx = 200
s.cadre(g(bx), g(by), g(230), g(108), "9 · E-paper display 2.13\" · XH 8P vertical")
bx += 3
# VERTICAL connector (04/11/2026): the display is in the lid, just above; the cable goes straight up
s.composant("J7", "Connector_Generic:Conn_01x08", g(bx + 7), g(by + 12), "DISPLAY · XH 8P",
            "Connector_JST:JST_XH_B8B-XH-A_1x08_P2.50mm_Vertical",
            {"1": "+3V3", "2": "GND", "3": "DISP_MOSI", "4": "DISP_SCK", "5": "DISP_CS", "6": "DISP_DC", "7": "DISP_RES", "8": "DISP_BUSY"},
            champs={"LCSC": "C157972", "MPN": "B8B-XH-A(LF)(SN)"}, manuel=True, miroir=True, ancre="1",
            ref_pos=P(bx + 4.2, by + 15), val_pos=P(bx + 4.2, by + 16), justif="right")
C("C25", bx + 21, by + 12, "1 uF", "+3V3", "GND", manuel=True, ancre="1")
s.rail(B("J7", "1"), P(bx + 15, by + 12), B("C25", "1"))
haut("+3V3", bx + 15, by + 12)
s.fil(B("J7", "2"), P(bx + 18, by + 13))
masse("GND", [P(bx + 18, by + 13), B("C25", "2")], by + 22, bx + 18)
for k, net in enumerate(("DISP_MOSI", "DISP_SCK", "DISP_CS", "DISP_DC", "DISP_RES", "DISP_BUSY")):
    s.fil(B("J7", str(k + 3)), P(bx + 10, by + 14 + k))
    nom(net, bx + 10, by + 14 + k)
s.texte("WeAct module connector, 1 to 8: BUSY RES D/C CS SCL SDA GND VDD.", g(bx + 3), g(by + 40))
s.texte("J7 pin n = module pin 9 - n (SDA = MOSI, SCL = SCK).", g(bx + 3), g(by + 42.5))

# =====================================================================
# 10 and 11 · Valve and pump outputs: smart high-side switch on +24 V BTT6050-1ERA (05/11/2026)
# =====================================================================
# Valve and pump: EXACTLY the same circuit, interchangeable outputs, 24 V / 3 A each. Load between the output and
# GNDPWR: the connector no longer has +24 V permanently. The BTT6050-1ERA (PROFET+ 24V, Infineon) replaces the UCC27524A driver,
# MOSFET, shunt and freewheeling diode: direct 3.3 V command (high threshold 2 V), 50 mohm, current limit 38 A min,
# overtemperature shutdown (latched: restart by command low then high), load demagnetisation absorbed
# (60 mJ at 4.5 A starting from 150 C). Rated 48 V, 65 V peak (load dump): the hot-plug spike (43-51 V
# simulated without damping) is brought down to ~30 V by R49 / R50 (review 2 of 07/11/2026).
# Sensing: IS outputs the load current / 1500 (+-9 % at 2 A, +-25 % at 0.5 A). On a fault, IS rises up to
# 1 to 3.5 V below 24 V and stays there until the command has toggled: R_a then limits the current (~4 mA,
# 80 mW, hence the 0805) and 47k the injection into the ESP32 (~20 uA). R_b 1k alone sets the scale (R_a plays no part).
# DEN at 3.3 V: sensing always active (0.5 mA per chip). Chip GND on GNDPWR: it sits on the power side;
# IS is a current drawn from the 24 V, it does not depend on this ground. R_b and the ADC stay on GND (measurement).
U_SORTIE = dict(lib="carte-reservoir:BTT6050-1ERA", empreinte="carte-reservoir:Infineon_PG-TDSO-14",
                champs={"LCSC": "C534868", "MPN": "BTT6050-1ERA"})
for k, (nv, bx) in enumerate((("VALVE", 4), ("PUMP", 82))):
    by = 110
    s.cadre(g(bx), g(by), g(bx + 76), g(161), f"{10 + k} · {nv.capitalize()} output · 24 V / 3 A · VH 2P")
    j, u = f"J{8 + k}", f"U{7 + k}"
    ra, rb, rs, rcmd = (f"R{26 + 12 * k + i}" for i in range(4))
    cs, cvs = f"C{27 + 2 * k}", f"C{28 + 2 * k}"
    s.composant(u, U_SORTIE["lib"], g(bx + 30), g(by + 19), "BTT6050-1ERA", U_SORTIE["empreinte"],
                {"4": f"CMD_{nv}", "5": "+3V3", "6": f"{nv}_IS", "15": "+24V", "3": "GNDPWR",
                 "10": f"{nv}_OUT", "11": f"{nv}_OUT", "12": f"{nv}_OUT"}, champs=U_SORTIE["champs"], manuel=True, ancre="4",
                ref_pos=P(bx + 38.5, by + 24), val_pos=P(bx + 38.5, by + 25), justif="left")
    C(cvs, bx + 38, by + 13, "100 nF", "+24V", "GNDPWR", manuel=True, ancre="1")
    s.composant(j, VH2["symbole"], g(bx + 60), g(by + 20), f"{nv} · VH 2P", VH2["empreinte"], {"1": f"{nv}_OUT", "2": "GNDPWR"},
                champs=VH2["champs"], manuel=True, ancre="1")
    R(rcmd, bx + 18, by + 15, "4.7k", f"CMD_{nv}", "GND", manuel=True, ancre="1")
    R(ra, bx + 27, by + 22, "4.7k", f"{nv}_IS", f"{nv}_ISM", R0805, manuel=True, ancre="1")
    R(rb, bx + 27, by + 26, "1k", f"{nv}_ISM", "GND", manuel=True, ancre="1")
    R(rs, bx + 19, by + 26, "47k", f"ADC_{nv}", f"{nv}_ISM", angle=90, manuel=True, ancre="1")
    C(cs, bx + 15, by + 26, "100 nF", f"ADC_{nv}", "GND", manuel=True, ancre="1")       # 34 Hz with 47k
    # 24 V on the thermal pad (VS), decoupled as close as possible
    haut("+24V", bx + 34, by + 12)
    s.rail(B(u, "15"), P(bx + 34, by + 13), P(bx + 34, by + 12))
    s.rail(P(bx + 34, by + 13), B(cvs, "1"))
    s.alim("GNDPWR", *B(cvs, "2"), 0, -1)
    # Output -> connector -> load -> GNDPWR
    # 47k pull resistor from the output to GNDPWR (review of 06/11/2026): output off = 0 V even with the load unplugged, so IS at
    # rest only reads the "24 V present on the output" case (cable or chip short-circuited, connectors swapped)
    rpd = f"R{47 + k}"
    R(rpd, bx + 48, by + 20, "47k", f"{nv}_OUT", "GNDPWR", manuel=True, ancre="1")
    # 10 nF on the output (Infineon, BTT6050-1ERA table 11: protection against discharges and disturbances that
    # come back through the load cable; review 3 of 13/11/2026)
    cout = f"C{34 + k}"
    C(cout, bx + 53, by + 20, "10 nF", f"{nv}_OUT", "GNDPWR", C0402, manuel=True, ancre="1")   # 0402: 1.2 mm between the 47k and the connector
    s.rail(B(u, "10"), B(rpd, "1"), B(cout, "1"), B(j, "1"))
    s.alim("GNDPWR", *B(rpd, "2"), 0, -1)
    s.alim("GNDPWR", *B(cout, "2"), 0, -1)
    s.fil(B(j, "2"), P(bx + 57, by + 21), P(bx + 57, by + 23))
    s.alim("GNDPWR", g(bx + 57), g(by + 23), 0, -1)
    # Command from the top, pull-down to ground: GPIO3 / GPIO5 have no internal pull; 4.7k holds the input low until
    # the firmware drives it (reset, boot, flashing; review 3)
    s.fil(B(u, "4"), P(bx + 28, by + 19), P(bx + 28, by + 15))
    s.rail(P(bx + 14, by + 15), B(rcmd, "1"), P(bx + 28, by + 15))
    nom(f"CMD_{nv}", bx + 14, by + 15, -1)
    s.alim("GND", *B(rcmd, "2"), 0, -1)
    # DEN: sensing always active
    s.fil(B(u, "5"), P(bx + 25, by + 20))
    haut("+3V3", bx + 25, by + 20)
    # IS -> R_a -> sense point -> R_b to GND; 47k + 100 nF to the ADC
    s.fil(B(u, "6"), P(bx + 27, by + 21), B(ra, "1"))
    s.rail(B(ra, "2"), B(rb, "1"))
    s.rail(B(rs, "2"), B(rb, "1"))
    s.rail(P(bx + 12, by + 26), B(cs, "1"), B(rs, "1"))
    nom(f"ADC_{nv}", bx + 12, by + 26, -1)
    masse("GND", [B(cs, "2"), B(rb, "2")], by + 31, bx + 21)
    s.alim("GNDPWR", *B(u, "3"), 0, -1)
    s.texte(f"BTT6050-1ERA: high-side switch on +24 V, driven directly at 3.3 V. {nv.capitalize()} between the output and GNDPWR.", g(bx + 3), g(by + 38))
    s.texte(f"Current: output / 1500 into 1k -> IO{2 if k == 0 else 4} (0-3.3 V): 0.25 A -> 0.17 V, 2.5 A -> 1.67 V, 4.5 A -> 3.0 V.", g(bx + 3), g(by + 40.5))
    s.texte("Fault (short circuit, overheating): IS rises towards 24 V, read above 3.1 V outside inrush and when 24 V >= 21.2 V; 4.7k and 47k limit current and injection.", g(bx + 3), g(by + 43))
    s.texte("Overheat shutdown is latched: the control input must go low, then high again. 4.7k to GND: off during a reset.", g(bx + 3), g(by + 45.5))
    s.texte(f"{rpd} 47k: output held at 0 V when off, even without a load; when off, IS high = 24 V present on the output.", g(bx + 3), g(by + 48))

# =====================================================================
# 12 · Misc: ground tie, flags, test points, holes
# =====================================================================
bx, by = 160, 110
s.cadre(g(bx), g(by), g(230), g(150), "12 · Grounds, mounting holes")
s.composant("NT1", "Device:NetTie_2", g(bx + 10), g(by + 11), "GND - GNDPWR", "NetTie:NetTie-2_SMD_Pad2.0mm", {"1": "GND", "2": "GNDPWR"},
            sans_bom=True)
s.texte("NT1: the only common point of the two grounds, under the board.", g(bx + 22), g(by + 11.5))
for i, net in enumerate(("+24V", "GNDPWR", "GND", "+3V3")):   # +3V3: leaves the buck through L1 (passive)
    flag(i + 1, bx + 6 + 9 * i, by + 18, net)
# Test points TP1 to TP6 removed (10/11/2026)
VIS = True       # 12/11/2026: 3 M2.6 self-tapping screws (stainless Torx, domed head) into bosses of the box
for i in range(3 if VIS else 0):
    s.composant(f"H{i + 1}", "Mechanical:MountingHole", g(bx + 8 + 10 * i), g(by + 32), "M2.6 self-tapping", "MountingHole:MountingHole_3mm", sans_bom=True)
# Fiducials for placement at JLC (kicad-happy review, 04/11/2026): 3, in an irregular triangle, top side
for i in range(3):
    s.composant(f"FID{i + 1}", "Mechanical:Fiducial", g(bx + 46 + 8 * i), g(by + 32), "Fiducial", "Fiducial:Fiducial_1mm_Mask2mm",
                sans_bom=True)

if s.erreurs:
    print("\n".join(s.erreurs)); sys.exit(1)
s.ecrire(os.path.join(ICI, "reservoir-board.kicad_sch"))
uniques = [n for n, c in s.nets.items() if c < 2]
print(f"{len(s.refs)} composants, {len(s.nets)} nets" + (f" ; nets a une seule connexion : {uniques}" if uniques else ""))
