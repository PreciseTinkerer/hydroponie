# 5 L canister scale — TAL220 · v11 (2026-10-07)

One XIAO ESP32-C6 per scale: 5 identical scales, no more Mux or I²C cable between them.

Variant with e-paper display (E1): separate folder, `../scale-display/` — this folder stays at v11.

SOURCES, since 22/11/2026: `base.sc`, `lid.sc`, `tray.sc`, `spacer.sc`, `retainer.sc`, `mat.sc` (revision v11), edited by
hand in SolidCraft, assembled with the shared components (`../components/`) in `assembly.sc`. See FREEZE. Before:
Python generators `solidcraft/` (19/11/2026; removed after the freeze, last state at commit 708477b), a faithful rebuild of
`balance_tal220.scad` (OpenSCAD), removed once the fidelity was measured (last .scad: commit 78ead01). See SOLIDCRAFT
REBUILD.

INTERACTIVE 3D VIEW: https://precisetinkerer.com — republish after each change:

```
  sh outils/vue3d.sh
```

## What changes in v11 (XIAO retention — validated on test_xiao.stl on 07/10/2026)

Problem: handling the USB cable levered the XIAO. With the cable pulled downwards, the
socket pivots on the edge of the hole and lifts the opposite end (antenna); with the cable pulled
upwards, it is the USB end that rises. The single hook at the antenna end popped off.

- NEW PART `stl/retainer.stl`: a U placed across the XIAO. Its pad presses on the
  metal shield; its two legs go down into two pockets hollowed in the bottom
  and hook in there with a 1 mm tooth. The board is caught between the seat and the pad:
  no pivoting possible any more, in either direction, lid open or closed.
  The retainer works in tension in its legs: the flat-faced tooth is not
  loaded in the opening direction.
- The retainer IS PRINTED ON ITS EDGE (U profile flat, 6 mm high): the tooth is traced
  by the perimeters, clean, and the legs bend in the plane of the layers.
  A 0.6 mm slot separates each leg from the bar: attached only at the top, it
  gains ~3 mm of free length (bending ~2.7 % when clipping in).
- NO MORE hooks at all on the XIAO. Antenna end: stop and side guides joined into a
  single U, of a single height, 0.1 mm below the top of the board (neither U.FL nor antenna touched).
- USB-C SOCKET FLUSH with the outer face (validated on test_xiao.stl on 09/10): the XIAO
  moves forward 1.9 mm into the wall, its end enters a SLOT (clearance 0.2) that holds it above
  and below over its whole width. 1.3 mm of wall remain in front of the board, the thickness
  that the socket passes through. No more counterbore for the overmould: any cable will do.
  The slot replaces the two lips tried on 07/10. Flush to within ±0.2 mm (clearance of the
  back stop). Socket hole: total clearance 0.5 in width, 0.4 in height.
- XIAO measured at 3.4 mm overall (shield 1.8 mm above the board): height of the pad.
- 2.5 mm passage between the edge of the board and each pocket for the soldered wires.
- Four fixing holes in the bottom, if you want to screw the base down rather than set it on
  magnets: Ø 4.5 mm, countersunk at 90° on the inside (head Ø 8.5 flush), spacing
  100 × 70 mm, symmetrical about the centre of the base. Access with the lid removed.

The BASE changes, plus the new retainer part and the return of the ribbed mat. Lid, tray, spacer: v9.

- Mat: return to the RIBBED mat of v2 to v6 (09/10), without its drainage holes. Skin 1.2 mm,
  ribs 2 × 1.6 mm at a pitch of 10, 4 mm from the edges. Same total thickness (3.2 mm) as the
  flat mat of v7 to v10. Printed skin down; laid upside down, ribs against the tray.

Tests that led there (07/10): lips alone (the downward lever overcomes them); three
hooks at the antenna end (they pop off); U retainer with 0.5 mm teeth printed with the bar flat
(the tooth comes out as a blob with the 0.4 nozzle); hooks in the base + drilled bar (rejected,
hooks judged too fragile); U retainer with 1 mm tooth printed on its edge (chosen).
Views: `png/v11_*`.

## What changes in v10 (feedback from the first assembly, Bloom scale)

- Back stop of the XIAO: plugging in the USB-C plug pushed the board inwards and
  the hook took the load — it broke. (v11: hook removed, U stop.)
- Side rail on the fixed block, on ONE side only (left, -X, seen from above): the load cell is
  pressed against it while tightening the M5, it stays straight. It is also the side towards which tightening
  pushes it (a screw tightened from below drags the load cell anticlockwise seen from above).
  Height 5 mm, entry chamfer. It only runs along the screwed portion: no effect on the measurement.
- NAU7802 hooks: four identical and symmetrical hooks, 3 mm wide
  (v9: 3 mm on the pin side, 1.6 mm on the terminal block side). Common position ±10.05, imposed by the
  terminal block which occupies ±8.25 on its edge: 0.3 mm of clearance, slight overhang into the rounding
  of the corners. Thickness 1.3 mm (+27 % stiffness).
- Rib under the load cell, on its axis, from the fixed block to the front wall (6 mm wide):
  it stiffens the bottom in the plane where the weight of the canister makes it bend. Its top stays
  3 mm below the gauge potting (4.5 mm below the load cell elsewhere): it never touches it.
  Notch of 8 × 4 mm at its foot, 20 mm in front of the centre, for the Qwiic cable NAU -> XIAO.
- Cable anchors removed (load cell cable at the back, Qwiic cable near the XIAO),
  and with them the two cable ties.

The `png/` views without a prefix show v9; `png/v10_*` and `png/v11_*` the modifications.

## Parts to print (per scale, x5 for the 5 scales)

The `stl/` files were exported from the last .scad: same geometry as the SolidCraft parts (deviations < 0.016 mm). New export
only after a go-ahead, from `<part>.sc`, named `stl/<part>_v11.3mf` (`../slicer/exporter_3mf.sh`); lid, tray and
spacer carry the v11 revision of the scale, unchanged since v9 / v7.

```
File                  Qty  Material  Orientation                     Note
stl/base.stl          1    ASA       bottom on the bed               no supports — v11
stl/retainer.stl      1    ASA       on its edge (as is)             no supports — v11, new
stl/lid.stl           1    ASA       roof on the bed (already        no supports
                                     flipped in the STL)
stl/tray.stl          1    ASA       rim facing up                   unchanged since v7
stl/spacer.stl        1    ASA       flat                            8 mm (the old 4 mm one no longer fits)
stl/mat.stl           1    TPU 95A   skin on the bed                 ribbed, no holes — v11

Test parts:
stl/test_loadcell.stl  v10 — the TAL220 pressed against the rail must be straight.
stl/test_xiao.stl      v11 — slot and flush socket, back U, retainer pockets (with stl/retainer.stl)
stl/test_nau.stl       v10 — four 3 mm hooks
stl/test_magnet.stl    unchanged, already validated
```

ASA settings: 0.2 mm layers, 4 perimeters, 6 top/bottom layers,
gyroid 40 % (spacer at 100 %), bed ≥ 110 °C.
TPU settings: 3 perimeters, 3 solid top/bottom layers, gyroid 20 %,
reduced speed.

## Fasteners and hardware (per scale)

```
1  TAL220 10 kg load cell
1  Adafruit NAU7802 module (4538)
1  Seeed XIAO ESP32-C6 (without headers)
1  Qwiic / STEMMA QT cable 15–20 cm, one end cut to bare wires
   wiring to the standard Seeed pinout: WHITE (SDA) on D4, YELLOW (SCL) on D5,
   red 3V3, black GND. See docs/balances.md.
1  USB-C cable, any (flush socket, no more counterbore to respect)
2  M5×20 socket head cap screws       fixed end, from below
2  M4×20 socket head cap screws       load end, from above
4  neodymium magnets 19 × 9 × 4.6 mm
—  option: 4 countersunk screws Ø 4 (wood or M4) to screw the base down instead of the magnets
—  option: self-adhesive U.FL FPC antenna, if the built-in Wi-Fi is not enough
```

For the 5: 1 multi-port USB power supply 5 V, 3 A or more.

## Assembly (summary)

1. TAL220 on the fixed block, pressed against the rail, cable towards the back, 2 × M5×20 from below.
2. Clip in the NAU7802, wire the terminal block (red E+, black E−, green A+, white A−).
3. Solder the Qwiic cable to the XIAO, engage the USB-C socket in the hole of the left
   side wall while sliding the end of the board into the slot, then lay the other end flat in the U.
4. Press the retainer across the XIAO until both teeth click; soldered wires in
   the passage between the board and the pockets. Removal: spread the legs.
5. Connect the cable to the NAU7802 and route it under the load cell through the notch at the
   foot of the rib, flat on the bottom. No cable must touch the load cell.
6. Check the load cell / base clearance, then clip the lid on all the way round.
7. Magnets pushed firmly into the slots until they click (permanent).
8. 8 mm spacer through the opening of the lid, tray, 2 × M4×20.
9. Mat in the rim, RIBS DOWN against the tray. Check the clearances with a sheet of paper.

To reopen the lid: first remove the tray (2 M4 screws).

## STEP files (10/10/2026) — for Fusion 360, Onshape…

```
step/balance_assemblage.step   complete assembly, 12 named bodies in place: the 6 printed
                               parts + TAL220 load cell, NAU7802 and XIAO boards, magnets, screws
                               (these last five as simplified volumes, for readability)
```

True B-rep, not a converted mesh: exact planes, cylinders and cones, one face per real
face — can be edited by direct modelling (push a face, change a diameter).
A STEP never carries history: the sources are the .sc (SolidCraft).
STEP / STL volume deviation < 0.01 %. AP214, without colours (not exported from the command line).
It was made from the .scad (FreeCAD, `outils/csg2step.py` and `step_pieces.scad`, removed with it on 19/11/2026):
same geometry as the SolidCraft parts. SolidCraft now writes the STEP of each part, native B-rep:
`python3 ../tools/solidcraft/exporter.py <part>.sc --step travail/<part>.step` (not versioned).

Published on Printables on 09/10/2026: https://www.printables.com/model/1870719
(OCL v1.1 + GAtt v1; ESPHome firmware under MIT). Publication folder: `printables/`.

Sources: the .sc of this folder (SolidCraft);
generators `solidcraft/` from 19 to 22/11/2026, `balance_tal220.scad` until 19/11/2026 (git history). Calibration, firmware and wiring: `docs/balances.md`.

## Freeze (22/11/2026)

- The six parts are the .sc produced one last time by the generators (`solidcraft/construire.py`), frozen as they are
  (`solidcraft/geler_balance.py`, removed with them; `../tools/solidcraft/geler.py`): anonymous dimensions d1…dN and fixed
  sketch planes, same bodies and same volumes (base 95,385.21 mm³, lid 47,581.03, tray 240,553.66, spacer
  2,630.06, retainer 970.80, mat 38,022.52). Info sheet (Design properties): revision v11, description, project.
- The purchased parts are the shared components, linked: TAL220 load cell (`sensors/htc-tal220-10kg.sc`), 2 M5×20 socket head cap screws
  (flipped, from below) and 2 M4×20 (`fasteners/socket-head-screw-iso4762.sc`, configurations), NAU7802 (`electronics/adafruit-4538.sc`),
  XIAO, 4 magnets, at the reference frames of the generators (matrices in `assembly.sc`: 26 bodies, 443,867.99 mm³). Load cell, NAU7802
  and magnets identical to the models of the generators; screws: hex socket added. XIAO: the shared component, taken from the
  STEP of the measuring box (board 1.25, overall 3.25; v11 drew the measured XIAO: 1.6 + 1.8 = 3.4).
- `vue.json`: dimensions shown by the 3D view (vue() of param.py) and, under "controles", those of the zones of
  `outils/controles.py` (axes of the NAU7802 holes, Ø of the standoffs), fixed at the freeze. To be redone if the geometry changes.
- Modify a part: open it in SolidCraft, modify, save; then, from the repository,

  ```
    python3 mecanique/outils/solidcraft/liens.py maj        (cache removed from the linked parts, assembly.sc updated)
    python3 mecanique/outils/solidcraft/verifier.py mecanique/balance
  ```

  then checks and 3D view. Revision to be raised (v12) only if the modification is printed.
- ⚠️ A .sc is a zip: never open it on two computers at the same time.

## SolidCraft rebuild (19/11/2026)

History: the generators cited here (`solidcraft/`) have been removed since the freeze, last state at commit 708477b.
Base, lid, tray, spacer, retainer and mat redone in SolidCraft 0.44.1, method of the pump box: sketches
at exact coordinates, automatic constraints then exact dimensions (two passes), each sketch at 0 degrees of
freedom, one named operation per shape. Same parameters, same formulas as `balance_tal220.scad` (`solidcraft/param.py`).
The .scad and its STEP tools (`outils/csg2step.py`, `step_pieces.scad`) were REMOVED once the fidelity was measured
(decision A of the migration, 18/11/2026): last .scad at commit 78ead01.
Fidelity to the FINE OpenSCAD render ($fa = 1, $fs = 0.05), parts in place, distances in both directions (vertices and
centres of the triangles):

```
  base          0.0135 mm  volume −4.4 mm³ (−0.005 %)   274 faces, ~80 s to build
  lid           0.0097 mm  volume +1.9 mm³ (+0.004 %)
  tray          0.0111 mm  volume +4.5 mm³ (+0.002 %)
  spacer        0.0027 mm  volume −0.2 mm³ (−0.008 %)
  retainer      0.0068 mm  volume +0.1 mm³ (+0.008 %)
  mat           0.0148 mm  volume +0.9 mm³ (+0.002 %)
```

The 0.01 deviations are the overlaps e of the .scad (0.01 mm), not carried over (shapes touching), and the polygonal
circles of the .scad ($fn), exact here.
Components of the view (`solidcraft/pieces/achats.py`): load cell 0.014, screws 0.005, NAU7802 0.015, XIAO and magnets exact.
Shared modules (`../tools/solidcraft/modules/`), shared with the scale with display: `balance.py` (NEW: O2 outline,
fixed block, rail, rib, magnet seats, fixings, M5, cable passage, tray, spacer, purchased parts), `xiao.py` (seat,
stop, socket; here without pocket or leg clearance, retainer with slots vr_slot), `aimant_fente.py` (slots, flat-bottomed
entry, catches, magnets), `couvercle.py` (profile of the beads).
Not carried over: test parts (test_loadcell, test_xiao, test_nau, test_magnet: intersections of the base with a box,
printed and validated), in `stl/` and in the git history of the .scad.

## Checks — outils/controles.py (22/11/2026, on assembly.sc)

Clearances and interferences between placed parts, on meshes (`../tools/jeux.py`: vertex–triangle distance in both
directions and vertices of one inside the other): one 3MF per component group of the assembly, base, lid, tray and mat
in fine quality, the rest in standard. Same 35 pairs and 2 zones as the checks of the generators (19/11/2026, the
first ones of v11), same conclusions, except the XIAO (shared model, see ⚠️). 26 min, `travail/controles_solidcraft.txt`.

```
  NAU7802 / base       0      resting on its 4 standoffs; centring pins without contact in the holes. Zone: base outside
                       the standoffs at 0.10 from the board (heads of the hooks above it)
  XIAO / base          0      resting on its seat (Z 5.4); ⚠️ 0.150 of the socket into the bottom edge of its hole and 0.047 of the
                       base into the socket (0 on 19/11); lid / XIAO 3.64 (3.24)
  retainer / base      0      teeth on their bearing; retainer / XIAO 0.200 (0.05 on 19/11: pad on the shield)
  load cell / base     0      fixed block (Z 16); lid / load cell 1.00 (lid_gap_cell)
  base / lid           0      flat contact of the joint (Z 13.5)
  tray / lid 5.00 · spacer 0 (resting) · mat 0 (resting) · screws 0 (heads at the bottom of the counterbores); spacer / lid 2.00;
  M4 screws / spacer 0.24 · mat 0.50; lid / screws 3.70
  magnets / base       0      against the stop at the bottom of their slot
  load cell / screws   0.016  screws in the holes of the TAL220: facets of two coincident cylinders, not an interference
  more than 6 mm       NAU7802 / lid, load cell, XIAO, screws; retainer / lid, load cell, NAU7802; XIAO / load cell;
                       base / tray, mat
  ⚠️ XIAO: the shared component is taken from the STEP of the measuring box (board 1.25, shield 2.0 above, socket
  0.4 lower); v11 was drawn on the MEASURED XIAO (board 1.6, shield 1.8, 3.4 overall) and the printed
  copy is in service. The XIAO deviations above come from the model, not from the scale; same 0.150 in the four
  boxes (level, pumps, valves, measuring).
```

## Tools

```
base.sc, lid.sc, tray.sc,         parts (sources, revision v11), in the frame of the scale, in place
spacer.sc, retainer.sc, mat.sc
assembly.sc                       parts and placed components
vue.json                          dimensions of the 3D view and of the check zones (fixed at the freeze)
  borne python3 -I outils/controles.py      clearances and interferences (../tools/solidcraft/controles_sc.py)
  sh outils/vue3d.sh                        3D view
```

Everything runs from this folder. Shared: `../tools/solidcraft/` (`exporter.py`, `liens.py`, `verifier.py`), `../tools/jeux.py`.
`travail/` (not versioned): intermediate meshes and logs.
