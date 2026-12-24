# Measuring box — board D "sondes-atlas" · v4 (2026-10-13)

i4 InterLink + EZO pH / EC / RTD + XIAO ESP32-C6

Sources, since 21/11/2026: `body.sc`, `letters.sc`, `lid.sc`, `retainer.sc` (revision v4), edited by hand in
SolidCraft, assembled with the shared components (`../components/`) in `assembly.sc`. See FREEZE. Before: Python
generators `solidcraft/` (19/11/2026; removed after the freeze, last state at commit 36d230c), a faithful rebuild of
`boite_mesure.scad` (OpenSCAD), removed from the repository once the fidelity was measured (last .scad: commit bc3b241). See
SOLIDCRAFT REBUILD.

Original reference: "Mesure nutriment.STEP" (original assembly, 135 × 30 × 70 mm, i4 held by 4 K30 × 10 screws,
XIAO placed without any retention), deleted on 11/10/2026 once the boards were extracted.

`ref/*.3mf`: i4, the three EZO and the XIAO, taken from this STEP (STL until 19/11/2026, same meshes). Since the freeze,
fidelity references for the shared components i4, EZO and XIAO, which replace them in the view and the checks.

INTERACTIVE 3D VIEW: https://precisetinkerer.com.
Rotation, zoom, lid in place / lifted / hidden, one checkbox per component, sections in height, depth
and width, preset views, dimensions. Republished at the same address after each change: `sh outils/vue3d.sh`
(component groups of `assembly.sc`, dimensions from `vue.json`).

PRINTABLES PUBLICATION: `printables/`, on the model of the scale. Published on 16/10/2026,
model no. 1879428 (https://www.printables.com/model/1879428-atlas-scientific-i4-interlink-enclosure-ph-ec-rtd). 3MF of the parts, STEP, 7 images, description (English), source with ref = false, firmware without API
key. Form fields, checklist to validate before publication and commands to redo everything:
`printables/A_REMPLIR_SUR_PRINTABLES.md`. The published source (`printables/source/`) is the OpenSCAD copy of 16/10/2026,
frozen; the commands of `A_REMPLIR_SUR_PRINTABLES.md` (`outils/step.sh`, 3MF exports) assume `boite_mesure.scad`,
removed: git history (bc3b241).

WIRING DIAGRAM: `docs/boite-mesure-cablage.drawio` (draw.io, 15/10/2026). XIAO ↔ i4 with 4 wires
(3V3, GND, D4 = SDA, D5 = SCL), EZO slots and probes in the order of the front face, USB-C.
Wires of the build: brown 3V3, RED GND, orange SDA, yellow SCL. ⚠️ Red is ground, not +.
I²C connector of the i4, from top to bottom: VCC, GND, SDA, SCL (checked on the board on 15/10/2026).

## What changes in v4 (feedback on the printed v3, 13/10)

- XIAO RETAINER RAISED BY 3 MM (vr_pad_h 1 -> 4, `png/v4_verrou.png`). The wires soldered on D4 and D5
  (SDA, SCL), just under the bar, were crushed against it: 2.85 mm between the board and the bar,
  5.85 now, 8.85 on the sides of the board. The central pad, taller, still presses on the
  shield. 4.2 mm remain between the retainer and the lid (7.2 in v3).
- BAR / LEG SLOTS FILLED (vr_slot 0.6 -> 0), at the author's request, for stiffness: the
  legs, 3 mm longer, now bend only below the bar. Free length 11.65 mm (v3: 11.05
  from the top web) — stiffness of v3 roughly recovered.
- USB-C SOCKET RECESSED BY 0.5 MM (usb_retrait, `png/v4_usb.png`): flush in v3, it protruded after
  printing. Nothing moves inside: the back wall moves back by 0.5 (box of 81.2), the wall
  behind the XIAO goes from 1 to 1.5 mm. The board stays 0.3 mm from it, the socket enters its hole
  by 1 mm as before.
- SMA NAMES ABOVE EACH BARREL, centred on its axis (`png/v4_noms_sma.png`). Engraved to the right of the
  barrel, they ran off the face since the box is now only 23.1 mm wide.
- NAME LETTERS AS A SEPARATE BODY (14/10, part "lettres", `png/v4_lettres_eclate.png`): they fill
  the 1.0 mm engraving up to 0.4 BELOW THE FACE (lettres_retrait, `png/v4_lettres_retrait.png`): printed in
  one go with the body, in a single colour, the names remain readable. 15/10: recess 0.1 -> 0.4 (0.1 could not
  be seen) and engraving 0.5 -> 1.0, to keep letters of 0.6, more than one extrusion line (0.45).
  Behind the engraving, the front wall is only 0.5 mm thick, but the letters fill it. For another colour:
  `stl/body_letters.3mf`, body and
  letters in the SAME object, two named parts, one filament per part. An STL cannot do this: it
  holds only one mesh, which PrusaSlicer can only "split" into shells.
  ⚠️ An MMU or an INDX is needed: the front face is vertical when printed, a filament change
  by layer (M600) would tint a whole slice of the body. The CORE One has neither (PrusaLink: mmu false).

## What changes in v3 (feedback on the printed v2, 12-13/10)

- XIAO BEHIND the i4, at the bottom, 1 mm from its back edge (v2: under the back of the i4). The box gets longer
  by 22 mm, the i4 moves down towards the side wall, the box gets thinner by 11.5 mm.
- i4 on 4 RIBBED PINS, no more clips (`png/v3_pions.png`):
  - C clip of v2, printed in the box: breaks too easily. Its arms, printed upright,
    bend by separating the layers; and its split round head keeps, on each side of the slot, corners
    at 1.74 mm from the axis, which the hole (radius 1.5) crushes instead of making them bend;
  - commercial arrow clip (HC series, closed end) copied: rejected on calculation, 15 % bending strain in ASA;
  - separate flat clips, printed lying flat, slid into a dovetail groove (test_clips_plats,
    variants I to L): working, but still fragile and too small to print.

  The pin does not bend: nothing to break. Core Ø 2.7, 3 ribs Ø 0.6 that bite 0.08 into the Ø 3 hole
  (crushed at the first fitting), chamfered tip, 1.5 mm above the board. The board is clamped by
  the 4 pressure pads of the lid; with the lid open, it holds by the grip of the ribs.
  Variant in the source: pion_type = "lisse" (centring only). "fendu" pin (spring) and fix_i4 = "clip":
  not carried over into SolidCraft, git history of the .scad (bc3b241).
- Back wall thinned to 1 mm behind the XIAO, no more slot (`png/v3_paroi_usb*.png`). In v2 (wall of
  3.2 like the scale), the end of the board entered the slot by 1.9 mm and the B and R buttons, on
  either side of the socket, butted against the wall. The end of the board stays 0.3 mm in front of it; the
  socket holds the USB end in its hole (0.2 clearance at top and bottom), the retainer holds the rest.
  ⚠️ The XIAO model taken from the STEP does not have these buttons: no check could see them.
- Lid beads 0.4 (v2: 0.3): it came off too easily. More than 0.45 requires
  deepening the groove of the lid. If the pressure pads push the lid back: plot_couv_jeu to 0.2.
- Magnets shifted by 1.3 mm towards the side wall and catch ramp shortened to 0.93 (~37°): at 23.1 mm
  wide, the 1.5 ramp protruded 0.57 mm into the lid.

## The box

- Standing tower: 23.1 × 81.2 × 133.8 mm (W × D × H), 250 cm³ (v3: 80.7 deep;
  v2: 34.5 × 58.5 × 133.8, 270 cm³).
  i4 vertical, its 4 SMA in a column on the front face (pitch 17.78), XIAO behind it, USB-C at
  the back, at the bottom. Behind the i4, above the XIAO, an empty column of ~23 × 90 mm remains.
- Thickness: lid, 1 mm, EZO, board, standoffs of 2.5 mm (above the pins under the board, 1.61),
  side wall. Depth: the i4 from the front face, 1 mm, then the XIAO from its stop to the back face (25.5).
- No screws at all in the box any more.
- The SMA enter NOTCHES in the front face, open on the lid side: the board goes straight in.
  A tab of the lid fills the notch under each barrel. The square shoulder of the SMA (9.5 × 8) butts
  against the inner face, at 0.3 mm. Front face of 1.5 mm: 6.0 mm of thread outside, no counterbore.
  Name of each socket engraved above the barrel, centred on its axis, at 7.5 mm (1.0 mm, letters 3 mm high):
  from bottom to top EC, pH, Temp, Libre.
- Lid pressure pads Ø 5.5, 0.05 mm from the component side, around the holes (free area:
  the screw heads of the original box were there). Their end is hollowed (Ø 4.2 over 2.2): the pin fits in it.
- XIAO held EXACTLY as on the scale v11 (modules reused as they are): seat, U-shaped stop at the
  antenna end, USB-C socket recessed by 0.5 mm, U-shaped RETAINER clipped into two pockets in the bottom. The side wall (2 mm) + a
  2 mm sole recreate the 4 mm bottom of the base. Differences: the 1.5 mm wall without a slot, the bar
  of the retainer 3 mm higher and without a slot between bar and legs (v4, see above).
- Underside: 3 magnets 19 × 9 × 4.6 (those of the scales), skin of 0.6 mm like the base, at both ends and
  in the middle. Pockets open on the lid side, a CATCH in front of each magnet (0.7 high): slide them in
  with the box open until the click; the lid also encloses them.
  2 holes Ø 4.5 countersunk at 90° on the inside (head Ø 8.5 flush), 22 mm apart, in the middle.
  ⚠️ Without an access hole, the screwdriver cannot come in on the axis: short bit on an angled wrench
  or right-angle screwdriver, box empty (before the XIAO and the i4).
- Lid clipped on 3 sides (top, bottom, back): 4 mm lip with V groove, beads of
  0.4 mm on the body, 149 mm in total. Opening notch at the back, on the joint, for a screwdriver tip.
- External u.FL antenna removed: the new access point gives −19 dBm. ⚠️ Flash GPIO14 to
  ALWAYS_OFF (`esphome/sondes-atlas.yaml`, done on 11/10) with the antenna still connected, then disconnect it.

## Dimensions of the i4 and the connectors

- saillie_dupont = 25: Dupont beyond the bottom edge of the i4, bend of the wires included (measured on 11/10).
- saillie_prise = 8: female socket beyond the top edge (measured on 11/10; Atlas drawing: ~6.4).
- I2C pins under the board cut flush (≤ 1.6 mm).
- Position of the I2C connectors along the edge: taken from the pads of the Atlas STEP (Y 36.1 to 46.2).
  ⚠️ v3: the XIAO starts at Y 55.7 — the Dupont wires go 2 to 3 cm further than in v2, check their length.
- Hole spacing 75.175 × 45.0, Ø 3.0: confirmed by the Atlas STEP (i4.step), identical to the
  original model. The Atlas PDF drawing (73.4 × 45, Ø 2.9) is wrong.

## Parts to print

```
stl/body_letters.3mf 1   ASA   +X side wall on the bed (opening facing up)       no supports
                         ONE object, 2 named parts: "corps" (body), and "lettres" (letters) 0.4 below the face. In a single
                         colour: print as is. 2nd colour for the letters: MMU or INDX only.
stl/lid.stl          1   ASA   outer face on the bed                             no supports
stl/retainer.stl     1   ASA   on its edge, as is (like the scale)               no supports
```

Files exported from the last .scad (14-16/10/2026, box in service): same geometry as the SolidCraft parts to within
0.011 (SOLIDCRAFT REBUILD). New export only after a go-ahead, from `<part>.sc`, named `stl/<part>_v4.3mf`
(`../slicer/exporter_3mf.sh`; body and letters in one object, `../slicer/pieces_3mf.sh`: `stl/body_v4.3mf`, which
`verifier.py` compares to the revision of the body), print orientation (+X side wall on the bed) to be redone at slicing: the
chain is to be reworked at that time. `stl/body_letters.3mf`, `lid.stl`, `retainer.stl`: print in service, kept.
ASA settings of the scale: 0.2 mm layers, 4 perimeters, 6 top/bottom layers.
Bridges: USB hole (9.4 mm). Pins: ribs of 0.6 mm, to be printed slowly (cooling of the small layers).
`stl/test_clips.stl`: test of the C and D clips of v2, kept for the history.

## Assembly

1. Body open side up. Slide the 3 magnets into their pockets (underside, open side).
   To screw the box down: now, box empty (see ⚠️ above).
2. XIAO: engage the socket in the back hole, then lay the board on the seat; clip the retainer
   over it (its legs go down into the pockets).
3. Connect the XIAO Duponts to the male pin header of the i4 (bottom edge once in place).
4. i4 components facing you (towards the lid): the SMA barrels enter the notches, the holes go on the
   pins; press at each corner until the board rests on the standoffs. To take it out: pull
   gently, one corner after the other.
5. Lid: the tabs go under the barrels, the pads come onto the board; press
   until the click on the 3 sides.

## Checks — outils/controles.py (21/11/2026, on assembly.sc)

Clearances and interferences between placed parts, on meshes (`../tools/jeux.py`: vertex–triangle distance in both
directions and vertices of one inside the other): one 3MF per component group of the assembly, body and lid in fine
quality. Same 32 pairs and 5 zones as the checks of the generators (19/11/2026), same conclusions. i4, EZO and XIAO:
the shared components, CLOSED (on 19/11: meshes from the STEP `ref/*.3mf`, EZO EC and XIAO open: parts were not
searched inside them). 40 min (~80 on 19/11), `travail/controles_solidcraft.txt`.

```
  i4 / body            0      back resting on the 4 standoffs; INTENDED INTERFERENCE of 0.09 at most, in the holes only
                              (1.5-1.6 mm from their axis): the ribs of the pins bite 0.08 (pion_serrage), facets
                              included. Zones: body outside the standoffs at 0.22 from the i4; i4 outside the pins in contact only
                              (back on the ring of the standoffs), no interference
  i4 / lid             0.05   pressure pads on the component side (plot_couv_jeu); elsewhere 0.30 (end
                              of the tabs under the SMA barrels, X 12.53)
  EZO / lid            1.00   all three
  XIAO / body          0      resting on its seat; ⚠️ 0.150 of the socket into the bottom edge of the USB hole (0.145 on 19/11 with
                              the STEP mesh; same value in the level, pump and valve boxes) and,
                              closed solid, 0.046 of the body into the socket (see ⚠️ below)
  XIAO / retainer      0.200  pad on the shield (0.195 on 19/11; 0.05 on the real XIAO: the scale measured 3.4 mm
                              overall)
  I2C / body           0      volume of the Duponts down to the inner underside (Z 6.8): contact
  I2C / lid            1.99
  body / lid           0      flat contact of the joint (X 2.0)
  body / retainer      0      legs in the pockets (X 20.08)
  body / letters       0      flat contact at the bottom and on the sides of the engraving; 5 vertices of the body at 0.011 at most
                              inside the letters (facets: body in fine, letters in standard; 0 on 19/11); face of the
                              letters 0.4 below that of the body
  i4 / letters         0.72   back of the letters at Y 1.0, edge of the board at Y 1.72, 0.5 wall between the two
  lid / letters        1.97
  lid / retainer       0.60   bottom corner of the retainer (X 6.0, Z 8.2) / lid lip on the underside wall.
                              Separated in Z: the lip slides along the retainer when closing
  magnets / body       0      against the stop at the bottom of their slot; off the stop 0.20 (roof of the slot)
  magnets / lid        1.48
  i4 / retainer, EZO / body, retainer and letters, XIAO / lid and letters, I2C / retainer and letters: more than 6 mm.
  Only some of the checks: borne python3 -I outils/controles.py corps:i4 zones → travail/controles_solidcraft_partiel.txt.
  History: until 12/10/2026, the CGAL intersection returned "VIDE" (empty) for the lid, the XIAO and the EZO without
  having computed anything (lid unreadable for CGAL, STEP meshes not closed); the v1 and v2 checks had therefore
  verified nothing for these parts. 19/11/2026: checks of the generators (solidcraft/controles.py, removed at the freeze), same
  values, XIAO / body 0.004 (seat) and 0.145 (socket).
  ⚠️ USB-C SOCKET OF THE STEP: it protrudes 1.51 mm beyond the end of the board, not 1.3 (usb_over, measured on the
  scale). Hence v3, which protruded by 0.21; in v4, 0.29 of recess (0.71 for a true 0.5). The bottom of its
  shell also goes down 0.35 below the top of the board and bites 0.03 to 0.15 mm under the bottom edge of the hole:
  this is the face of the socket, in the wall (8 vertices in the FreeCAD check of v4, 90 points here). v3
  had the same overlap over the thickness of the wall, invisible to the check (no vertex inside), and its
  XIAO was fitted without the socket being reported (photo of 13/10): nothing changed. If it binds in v4:
  usb_clear [0.5, 0.7].
```

Defects of the original box corrected along the way:

- the i4 board bit 0.08 mm into the top wall (edge at Z 33.58, wall at 33.50);
- the XIAO was held by nothing, resting against the wall by its USB socket alone.

## Validated in print (v4, the author, 16/10/2026: "all good")

- Ribbed pins, grip of 0.08: the i4 goes in and holds. Fallback settings (pion_serrage, formerly in
  `solidcraft/param.py`; since the freeze, dimension of the ribs in `body.sc`): too hard, 0.05 ("fendu" pin: history of the
  .scad); board that falls out with the lid open, 0.12.
- XIAO: engages, buttons included, with the 1.5 mm wall; retainer raised, D4 / D5 wires free.
- Lid: beads of 0.4.
- Magnets: the 37° ramp passes when pushed.
- Dupont wires: long enough to reach the XIAO.

BOX IN SERVICE: this v4 print, with the names at the 0.1 recess (barely visible). The author is not reprinting it
(16/10/2026): it is fine as it is. The 0.4 recess of the source (15/10) has therefore never been
printed; the readability of the names at 0.4 remains to be checked at the next print.

## Freeze (21/11/2026)

- The four parts are the .sc produced one last time by the generators (`solidcraft/construire.py`), frozen as
  they are (`solidcraft/geler_mesure.py`, removed with them; `../tools/solidcraft/geler.py`): anonymous dimensions d1…dN and fixed
  sketch planes, same bodies and same volumes (body 41,702.12 mm³, letters 24.01, lid 24,496.02, retainer
  1,225.68). Info sheet (Design properties): revision v4, description, project.
- The purchased parts are the shared components, linked: XIAO, i4 InterLink, EZO EC / pH / RTD (NEW, taken from the meshes
  `ref/*.3mf`), 3 magnets. Placed at the reference frames of the generators (matrices in `assembly.sc`: 98 bodies, 84,359.26 mm³):
  magnets identical; XIAO within 0.005 of `ref/xiao.3mf` placed, i4 0.0025, EZO 0.0005 (bounding boxes). Simplified models
  (blocks, smooth threads): `../components/README.md`.
- Volumes reserved for the I2C connectors (female socket at the top, Duponts and wire bend at the bottom): neither a purchased part nor a part,
  drawn in `assembly.sc` itself, I2C component (3 blocks), to the dimensions of the generators.
- `vue.json`: dimensions shown by the 3D view (vue() of param.py) and, under "controles", those of the zones of
  `outils/controles.py` (axes of the i4 holes, Ø of the standoffs, stop plane of the magnets), fixed at the freeze. To be redone if
  the geometry changes.
- Modify a part: open it in SolidCraft, modify, save; then, from the repository,

  ```
    python3 mecanique/outils/solidcraft/liens.py maj        (cache removed from the linked parts, assembly.sc updated)
    python3 mecanique/outils/solidcraft/verifier.py mecanique/boite-mesure
  ```

  then checks and 3D view. Revision to be raised (v5) only if the modification is printed.
- ⚠️ A .sc is a zip: never open it on two computers at the same time.
- QUICK OPENING (23/11/2026, requested by the author): in `body.sc`, the 4 engraved names (Nom_EC, Nom_pH, Nom_Temp,
  Nom_Libre) are separate bodies at the end of the tree (one letter = one body), removed by a single cut, Noms_graves.
  Same shape (41,702.12 mm³); opening 18 s → 11 s (SolidCraft 0.46.2). One letter more or less: a
  body to add to or remove from the tools of Noms_graves. Direct editing (`../tools/solidcraft/editer_sc.py`).

## SolidCraft rebuild (19/11/2026)

History: the generators cited here (`solidcraft/`) have been removed since the freeze, last state at commit 36d230c.
Body, letters, lid and retainer redone in SolidCraft 0.44.1, method of the pump box: sketches at
exact coordinates, automatic constraints then exact dimensions (two passes), each sketch at 0 degrees of freedom,
one named operation per shape. Same parameters, same formulas as `boite_mesure.scad` (`solidcraft/param.py`).
The .scad, its checks (`outils/interferences.sh`, `controle.scad`, `jeux.py` under FreeCAD), its 3D view (`outils/vue3d.sh`) and
the STEP extraction (`outils/step.sh`, `step.py`) were REMOVED once the fidelity was measured (decision A of the migration,
18/11/2026): last .scad at commit bc3b241. The extracted boards remain in `ref/` (as 3MF).
Fidelity to the FINE OpenSCAD render ($fa = 1, $fs = 0.05) of the *_place parts, distances in both directions (vertices and
centres of the triangles):

```
  body          0.0106 mm  volume +1.5 mm³ (+0.004 %)   460 faces, 125 s to build
  lid           0.0102 mm  volume −0.1 mm³ (−0.000 %)
  letters       0.0028 mm  volume +0.0 mm³ (+0.019 %)
  retainer      0.0068 mm  volume +0.1 mm³ (+0.007 %)
```

The 0.01 deviations are the overlaps e of the .scad (0.01 mm), not carried over (shapes touching), and the hollow of the
pressure pads, a 32-sided polygon in the .scad ($fn = 32), an exact circle here.
Components of the view (`solidcraft/pieces/achats.py`): magnets exact, I2C volumes (Duponts and angled socket) exact.
Shared modules (`../tools/solidcraft/modules/`): `xiao.py` (base, socket, pockets and retainer, like the scale v11),
`couvercle.py` (lip, groove, beads, chamfered entry), `pions.py` (NEW: standoffs with smooth or ribbed pins, taken out
of `c6318.py`, which uses it; scripts of the pump box v2 and of the valve box identical, pump box body at
182,259.02 mm³ and 777 faces, unchanged), `aimant_fente.py` (NEW: slot, chamfered entry, catch and model of
the magnet slid in from the open side, the one of the scales; will be used for their rebuild), `achats.py` (XIAO placed).

Pitfalls:

- Letters: a "new" operation with several disjoint pieces creates as many bodies as pieces ("Lettres (2)").
  The first letter is therefore placed alone (`gravure.py`, argument `seules`), the others are added to it afterwards, in the same
  body, without contact.
- Engraved names: letters placed one by one in the ink of the text() of OpenSCAD 2021.01 (`../tools/solidcraft/gravure.py`), font
  designated by the path of the TTF (Liberation Sans Bold), not by its name.
- Not carried over: "fendu" pin, "clip" fixing of the i4 (hooks, flat clips), test parts for the clips (printed):
  git history of the .scad. pion_type = "fendu" stops the build rather than producing another part.

## Tools

```
body.sc, letters.sc         parts (sources, revision v4), in the frame of the box, in place
lid.sc, retainer.sc
assembly.sc                 parts, placed components, I2C volumes
vue.json                    dimensions of the 3D view and of the check zones (fixed at the freeze)
outils/controles.py         clearances and interferences     borne python3 -I outils/controles.py
outils/vue3d.sh             3D view                          sh outils/vue3d.sh
ref/*.3mf                   i4, EZO pH / EC / RTD, XIAO: meshes from the original STEP (Atlas boards in its frame),
                            fidelity references of the shared components (../components/electronics/)
png/                        OpenSCAD renders of the last .scad (same geometry)
printables/                 Printables page, published OpenSCAD source (frozen)
```

Everything runs from this folder. Shared: `../tools/solidcraft/` (`exporter.py`, `liens.py`, `verifier.py`), `../tools/jeux.py`.
`travail/` (not versioned): intermediate meshes and logs.
