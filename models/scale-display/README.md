# Scale for 5 L jugs with display — TAL220 · variant E1 (2026-10-09)

PRINTED AND TESTED (19/10/2026): all parts, without mat, NAU7802 on its pins without hooks.
In service under the Micro jug, display included. PUBLISHED ON PRINTABLES on 19/10/2026 (model no. 1883493):
https://www.printables.com/model/1883493-smart-scale-with-e-paper-display-for-5-l-jugs-tal2
Files of the publication: `printables/` (listing: `printables/A_REMPLIR_SUR_PRINTABLES.md`; `outils/step.sh`,
`images.sh` and `nettoyer_source.pl`, removed with the .scad on 19/11/2026: git history). Derived from the published
v11: `../scales/` (unchanged).
SOURCES, since 22/11/2026: `base.sc`, `lid.sc`, `tray.sc`, `spacer.sc`, `retainer.sc` (revision E1), edited by hand in
SolidCraft, assembled with the shared components (`../components/`) in `assembly.sc`. See *Freeze*. Before: Python
generators `solidcraft/` (19/11/2026; removed after the freeze, last state at commit 7af3111), a faithful rebuild of
`balance_tal220_ecran.scad` (OpenSCAD), removed once fidelity was measured (last .scad: commit 78ead01). See
*SolidCraft rebuild*.

This folder is self-contained: source, 3MF of ALL parts (shared ones included) and views.
The parts shared with the v11 (tray, spacer, test_magnet, test_loadcell) were exported from the .scad, identical to the
v11. Since the freeze, each scale has its own .sc: `tray.sc` and `spacer.sc` of the E1 are copies of those of the v11
(same volumes), to be modified on both sides if the shared part changes.

Display: WeAct Studio e-paper 2.13" black/white (250 × 122 px, SSD1680), PCB 72 × 30 × 1.6 mm (thickness
measured on 15/10/2026).

INTERACTIVE 3D VIEW: https://precisetinkerer.com
To republish after each change, at the same address:

```
  sh outils/vue3d.sh
```

Meshes exported from `assembly.sc` (`travail/vue3d/*.3mf.txt`); dimensions of the page: `vue.json` (fixed at the
freeze).

## What changes compared to the v11

- ONE SINGLE SHAPE: the housing extends forwards over its whole width (170 -> 201 mm) and
  ends in a face inclined at 40° (viewing at 50° elevation, validated) that carries the display. In
  plan, the front keeps the 8 mm roundings; the slope cuts them into curved edges. The display is
  on the short side opposite the USB: scale placed with the short side facing the user, USB at the back.
- NO MORE JOINT AT MID-HEIGHT: the walls of the base rise to the top (31.7 mm), the lid
  becomes a RECESSED LID, flush, set in a rebate. Seen from the side, no joint;
  the only one is on top, under the tray. The lid clips on through an inner skirt
  of 5 mm whose beads enter a groove in the walls (7 zones).
- Why the front sticks out: the tray overhangs this side by 15 mm. A display flat
  against the wall would be hidden from above. The face sticks out 16 mm in front of the tray; under the
  tray, nothing protrudes above the top (5 mm clearance kept).
- MODULE HELD WITHOUT SCREWS: it slides along the slope between two cheeks, one at each
  end, down to a bottom stop. Each cheek pinches the PCB over 1 mm, front and back, outside
  the panel (on the ribbon side, it passes clear in front of the notch of the PCB). The panel stays
  0.3 mm from the face, never bearing on it. Lid in place, its front edge passes above the top
  edge of the module: the module can no longer slide back up.
- The TWO MAGNETS ON THE DISPLAY SIDE come out on the long sides (the front covers their former
  face). Same slot, same catch, same distance of 17 mm (slot validated on test_magnet).
- NAU7802 (15/10/2026): its 4 posts carry RIBBED PINS, those of the i4 of the measuring box (core
  Ø hole − 0.3, 3 ribs Ø 0.6 that bite by 0.08, chamfered tip). They centre and hold the board.
  NO MORE HOOKS since 18/10/2026: the pins alone hold it. Interference fit never tried: too tight ->
  `pion_serrage` 0.05. `base.3mf` and `test_nau.3mf` re-exported without hooks on 18/10.
- Interior open up to the display: the ribbon runs from the XIAO to the module without crossing a wall.
  Notch of the rib widened from 8 to 12 mm (Qwiic cable and ribbon pass through it).
- XIAO (18/10/2026): mounting of the pump box (= measuring box v4). No more slot: the B and R buttons
  hit its ceiling. Wall thinned to 1.5 mm by a pocket on the inside, USB-C socket recessed by 0.5 mm,
  end of the PCB 0.3 mm in front of the wall. Retainer v4: bar 5.85 mm above the PCB (soldered wires
  free), bar / tabs slot filled. Checked and exported on 18/10 (base, retainer, test_xiao as 3MF).
- NO MORE MAT (18/10/2026): the jug sits directly in the rim of the tray (12 mm). The cushioning
  mat of 17/10 (5 mm TPU plate, 10 % gyroid) is removed, its 3MF too.
- The lid is no longer symmetrical front/back: its STL is TURNED OVER (rotation), never
  mirrored. On the print bed, the opening for the spacer is therefore on the negative Y side; once
  the lid is turned over on the scale, it comes back above the load end.

## Parts to print (per scale)

The `stl/` files were exported from the last .scad: same geometry as the SolidCraft parts (differences < 0.021 mm). New
export only on go-ahead, from `<part>.sc`, named `stl/<part>_E1.3mf` (`../slicer/exporter_3mf.sh`).

```
File                 Qty  Material Orientation                     Note
stl/base.3mf          1   ASA      floor on the bed                no support; 31.7 mm high
stl/lid.3mf           1   ASA      roof on the bed (already        recessed lid
                                   turned over in the STL)
stl/retainer.3mf      1   ASA      on its edge (as is)             retainer v4 = pump box (18/10)
stl/tray.3mf          1   ASA      rim facing up                   = v11
stl/spacer.3mf        1   ASA      flat                            = v11 (8 mm)

Test parts:
stl/test_display.3mf  VALIDATED on 16/10/2026: face, window, cheeks and stop (82 × 37 mm). The display slides between
                      its cheeks down to the stop, the window must fall on the active area. To print
                      first.
stl/test_xiao.3mf     pocket of the wall, recessed socket, rear U, pockets of the retainer (with retainer.3mf):
                      B and R buttons free, the XIAO must sit without forcing (18/10)
stl/test_nau.3mf      ribbed pins (interference 0.08), without hooks since 18/10: the NAU7802 must
                      push in by hand and hold. Too tight: pion_serrage 0.05; too loose: 0.12
stl/test_loadcell.3mf the TAL220 pressed against the rail must be straight
stl/test_magnet.3mf   slot and catch of the magnets, already validated
```

## Checks — `outils/controles.py` (22/11/2026, on `assembly.sc`)

Clearances and interferences between placed parts, on meshes (`../tools/jeux.py`: vertex–triangle distance in both
directions and vertices of one inside the other): one 3MF per component group of the assembly, base, lid and tray in
fine quality, the rest in standard. Same 32 pairs, 2 zones and insertion of the display as the checks of the generators
(19/11/2026), same conclusions, except the XIAO (shared model, see ⚠️). 27 min, `travail/controles_solidcraft.txt`.

```
  NAU7802 / base       0; ribs of the 4 pins in the holes, 0.085 (pion_serrage 0.08), the only intended interference.
                       Zone: base outside the posts at 3.50 from the underside of the board (the floor)
  XIAO / base          0      resting on its bed (Z 5.4); ⚠️ 0.150 of the socket in the bottom edge of its hole and 0.046
                       of the base in the socket (0 on 19/11)
  retainer / base      0      teeth on their seat; retainer / XIAO 0.200 (0.05 on 19/11: post on the shield)
  display / base       0      bearing in the slots of the cheeks; lid / display 1.78
  load cell / base     0      fixed block (Z 16); lid / load cell 1.00 (lid_gap_cell)
  base / lid           0      flat contact, no interference
  tray / base 5.00 · lid 5.00 · spacer 0 (resting) · screws 0; spacer / lid 2.00; M4 screws / spacer 0.24; lid / screws 3.70
  magnets / base       0      against the end of their slot; base / spacer 4.80
  load cell / screws   0.016  screws in the holes of the TAL220: facets of two coincident cylinders, not an interference
  more than 6 mm       NAU7802 / load cell, XIAO, screws; retainer / load cell, NAU7802; XIAO / lid, load cell; lid /
                       magnets (lid / retainer, NAU7802: no facing points)
  insertion            display slid along the slope, 5 to 45 mm above its stop: flat bearing in the
                       slots of the cheeks up to 30 mm, no interference; free beyond (1.40 at 35 mm, 5.23 at 40)
  ⚠️ XIAO: the shared component is taken from the STEP of the measuring box (PCB 1.25, shield 2.0 above, socket
  0.4 lower); the E1 was designed on the MEASURED XIAO (PCB 1.6, shield 1.8, 3.4 overall) and the printed
  copy is in service. The XIAO differences above come from the model, not from the scale (same 0.150 in the v11 and
  in the four boxes).
```

Checks from before the rebuild (OpenSCAD, CGAL and FreeCAD tools, removed):
CHECKS OF 18/10/2026 (NAU7802 without hooks) before export of base and test_nau:

```
  outils/interferences.sh  intersections from the source (part "inter"), logs without ERROR
    empty       lid / NAU7802, load cell / NAU7802, XIAO / NAU7802, retainer / NAU7802
    intended    base / NAU7802: only the ribs of the 4 pins in the holes (Z 7.5 to 9.1)
    contact     base / lid: no volume (0 facets, shared edges)
  outils/jeux.py (FreeCAD, meshes from outils/vue3d.sh)
    NAU7802 / base outside the posts 3.5 mm (underside of the board -> floor) · / lid 15.9 mm ·
    load cell, XIAO, retainer: nothing within 10 mm
```

CHECKS OF 18/10/2026 (XIAO, from the source, logs without ERROR) before export of base, retainer and test_xiao:

```
  empty       retainer / base, retainer / lid (still empty with the retainer raised by 1 mm), retainer / XIAO,
              retainer / load cell, retainer / NAU7802, lid / XIAO, base / lid
  contact     base / XIAO: bearing of the PCB on the bed only (plane Z 5.4)
```

CHECKS OF 16/10/2026 (OpenSCAD/CGAL intersections, PCB 1.6 mm) before export of base.3mf and lid.3mf:

```
  empty       base / lid, lid / module, base and lid / tray, lid / load cell
  contacts    base / module: bearing on the cheeks (0.0003 mm); base / load cell: fixed block (plane Z 16)
  intended    base / NAU7802: the ribs of the 4 pins in the holes (Z 7.5 to 9.1)
  insertion   PCB, panel and plug slid along the slope over 45 mm: nothing touches
```

ASA settings: 0.2 mm layers, 4 perimeters, 6 top/bottom layers,
40 % gyroid (spacer at 100 %), bed ≥ 110 °C.

## Fasteners and hardware (per scale)

Like the v11 (see `../scales/README.md`), plus:

- 1 WeAct Studio e-paper 2.13" black/white display, with its 1.25 mm 8-pin ribbon cable
  (plugged into the back of the module, cut on the XIAO side). The 2×4 holes and the M2 holes are not used.

Proposed wiring (XIAO): VCC 5V · GND GND · SCL D8 · SDA D10 · CS D7 · D/C D9 · RES D3 · BUSY D2.
Complete wiring diagram (load cell, NAU7802, XIAO, display): `../../docs/balance-ecran-cablage.drawio`
PCB 1.6 mm measured; panel + adhesive 1.2 mm assumed, confirmed by fitting on test_display (16/10/2026).

## Assembly (summary)

1. TAL220 on the fixed block, pressed against the rail, cable towards the back, 2 × M5×20 from below.
2. Push the NAU7802 onto its 4 pins, wire the terminal block (red E+, black E−, green A+, white A−).
3. Solder the Qwiic cable AND the display ribbon to the XIAO, engage the USB-C socket in the hole
   of the rear side (PCB tilted), then set the other end in the U.
4. Push the retainer across the XIAO until both teeth click.
5. Qwiic cable and ribbon under the load cell through the notch of the rib, flat on the floor.
   No cable may touch the load cell.
6. Ribbon plugged into the back of the module; module engaged from the top between the cheeks, slid down to
   the stop, panel towards the window.
7. Check the load cell / base clearance, then clip on the lid.
8. Magnets pushed by force into the slots until they click (permanent).
9. 8 mm spacer through the opening of the lid, tray, 2 × M4×20.

To reopen the lid: first remove the tray (2 M4 screws).

Views: `png/` (assembly, view, profile, section, exploded, base, test_display). Redone on 18/10/2026 (without mat or
hooks) by `outils/png.sh` (OpenSCAD, removed), except test_display (test part of 16/10, unchanged).
Sources: the .sc of this folder (SolidCraft); generators `solidcraft/` from 19 to 22/11/2026, `balance_tal220_ecran.scad`
until 19/11/2026 (git history).

## Freeze (22/11/2026)

- The five parts are the .sc produced one last time by the generators (`solidcraft/construire.py`), frozen as they are
  (`solidcraft/geler_ecran.py`, removed with them; `../tools/solidcraft/geler.py`): anonymous dimensions d1…dN and fixed
  sketch planes, same bodies and same volumes (base 136,163.11 mm³, lid 36,502.86 — body "Couvercle" —,
  tray 240,553.66, spacer 2,630.06, retainer 1,225.68). Metadata (Design properties): revision E1, description,
  project.
- The purchased parts are the shared components, linked: TAL220 load cell (`sensors/htc-tal220-10kg.sc`), 2 M5×20
  socket head screws (upside down, from below) and 2 M4×20 (`fasteners/socket-head-screw-iso4762.sc`, configurations),
  NAU7802 (`electronics/adafruit-4538.sc`), XIAO, 4 magnets, e-paper display
  (`electronics/weact-epaper-module-2.13.sc`), at the positions of the generators (matrices in `assembly.sc`:
  29 bodies, 441,726.67 mm³). Boxes identical to those of the generators (difference 0), except the XIAO: shared
  component taken from the STEP of the measuring box (PCB 1.25, overall 3.25; the E1 was drawn on the measured XIAO:
  1.6 + 1.8). Display: x of the module down along the slope, flipped in y (symmetrical module: same shape).
- `vue.json`: dimensions displayed by the 3D view (`vue()` of `param.py`) and, under `"controles"`, those of the zones
  and of the insertion of `outils/controles.py` (axes of the NAU7802 holes, Ø of the posts, direction of the slope), fixed
  at the freeze. To redo if the geometry changes.
- To modify a part: open it in SolidCraft, modify, save; then, from the repository,

```
    python3 mecanique/outils/solidcraft/liens.py maj        (cache removed from linked parts, assembly.sc updated)
    python3 mecanique/outils/solidcraft/verifier.py mecanique/balance-ecran
```

  then checks and 3D view. Revision to bump (E2) only if the modification is printed.
- ⚠️ A .sc is a zip: never open it on two computers at the same time.

## SolidCraft rebuild (19/11/2026)

History: the generators cited here (`solidcraft/`) have been removed since the freeze, last state at commit 7af3111.
Base, lid, tray, spacer and retainer rebuilt in SolidCraft 0.44.1, with the method of the pump box: sketches at exact
coordinates, automatic constraints then exact dimensions (two passes), each sketch at 0 degrees of freedom, one named
operation per shape. Same parameters, same formulas as `balance_tal220_ecran.scad` (`solidcraft/param.py`).
The .scad and its tools (`interferences.sh`, `jeux.py`, `vue3d.sh`, `png.sh`, `step.sh`, `step.py`, `images.sh`,
`nettoyer_source.pl`) were REMOVED once fidelity was measured (decision A of the migration, 18/11/2026): last .scad at
commit 78ead01.
Fidelity to the FINE OpenSCAD render (`$fa = 1`, `$fs = 0.05`), parts in place, distances in both directions (vertices
and triangle centres):

```
  base          0.0201 mm  volume +4.5 mm³ (+0.003 %)   289 faces, ~45 s of build time
  lid           0.0097 mm  volume −0.5 mm³ (−0.001 %)
  tray          0.0111 mm  volume +4.5 mm³ (+0.002 %)
  spacer        0.0027 mm  volume −0.2 mm³ (−0.008 %)
  retainer      0.0068 mm  volume +0.1 mm³ (+0.007 %)
```

The 0.01 differences are the `e` overlaps of the .scad (0.01 mm), not carried over (flush shapes), and the polygonal
circles of the .scad (`$fn`), exact here. The 0.020 of the base are at the end of the ribs of the NAU7802 pins (12-sided
cones in the .scad, which here stick out of the cone of the tip, `pion_sail` 1.0).
Components of the view (`solidcraft/pieces/achats.py`): load cell 0.014, screws 0.005, NAU7802 0.015, XIAO and magnets
exact, display 0.021 (16-sided M2 holes in the .scad).
How the inclined front is rebuilt: the face and the cheeks of the module are a TOOL BODY (`Piece.outil`, `sc.py`),
trimmed by the outline of the base (`Piece.garder`: intersection) then joined to the base (`Piece.combiner`), like
`avant()` in OpenSCAD; the groove of the lid and its entry chamfer, limited to behind x = jupe_x1 + 2, are a second
tool body, removed from the base. Outlines stopped in x (`o2(..., x_max)`, `jusqua_x` in OpenSCAD): sharp corners on
that side.
Shared modules (`../tools/solidcraft/modules/`), shared with the v11: `balance.py` (NEW), `xiao.py` (bed, stop, socket
and its pocket, pockets of the retainer with clearance, retainer of the measuring box v4), `aimant_fente.py`
(flat-bottomed entry), `pions.py` (ribbed pins of the NAU7802, those of the i4 of the measuring box), `couvercle.py`
(profile of the beads).
Not rebuilt: test parts (test_display, test_xiao, test_nau, test_loadcell, test_magnet: intersections of the base with
a box, printed and validated), in `stl/` and in the git history of the .scad.

## Tools

```
base.sc, lid.sc, tray.sc,         parts (sources, revision E1), in the frame of the scale, in place
spacer.sc, retainer.sc
assembly.sc                       parts and components placed
vue.json                          dimensions of the 3D view, of the check zones and of the insertion (fixed at the freeze)
  borne python3 -I outils/controles.py      clearances and interferences, insertion of the display (../tools/solidcraft/controles_sc.py)
  sh outils/vue3d.sh                        3D view
```

Everything runs from this folder. Shared: `../tools/solidcraft/` (`exporter.py`, `liens.py`, `verifier.py`),
`../tools/jeux.py`.
`travail/` (not versioned): intermediate meshes and logs.
