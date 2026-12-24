# Pump box — board C "nutrient-doser" · v2 (2026-10-14)

5 NKP-DA-S06B peristaltic pumps + XIAO ESP32-C6 + Adafruit 6318 board + MINI560 PRO.

Sources, since 21/11/2026: `body.sc`, `lid.sc`, `retainer.sc` (revision v2), edited by hand in SolidCraft 0.45.0,
assembled with the shared components (`../components/`) in `assembly.sc`. See Freeze. Before: Python generators
`solidcraft/` (18/11/2026; removed after the freeze, last state at commit 4836a17 with `ref/xiao.3mf`), a faithful
rebuild of `pompes_nutriments.scad` (OpenSCAD), removed from the repository on 20/11/2026 once fidelity was measured
(last .scad: commit 049311f). See SolidCraft rebuild. The sections from before 18/11 describe that .scad (parts, tools
removed): git history.
Original reference: `pompes-nutriments.STEP` (original assembly), KEPT in the folder: it is the file read by
`outils/extraire.py`.
v1 = faithful rebuild of the original box (deviation 0.006 mm); v2 = the author's changes, see below.

## Interactive 3D view

https://precisetinkerer.com — rotation, zoom, lid in place / lifted / hidden,
one checkbox per component, sections along the length and the width, preset views.
Republished at the same address after each change: `sh outils/vue3d.sh` (from `assembly.sc`, 21/11/2026).

## v2 — what changes (14/10/2026)

- 5 PUMPS IN A ROW on the +X wall, at a pitch of 57.3 (1 mm between neighbouring ears), tubes pointing DOWN (−Y),
  ears along Z. 20 mm from the underside of the box to the bottom of the flanges: tube ends \~10 mm from the
  underside.
  5th pump (v1 only had 4): CALCIUM since the 2027 plan (14/11/2026: pH Up dropped, alkaline tap water; calcium
  nitrate separate). 2027 order of the pumps and of the injections: Micro · Calcium · Grow · Bloom · pH Down.
- NAMES engraved above each flange (0.6 deep, letters 5 high), read from the front, left to right:
  Micro · Calcium · Grow · Bloom · pH Down (Micro at the +Z end), engraving of the 2027 plan since 23/11/2026 (before:
  Micro · Grow · Bloom · pH Down · pH Up). One text per name, centred on its pump and on the cap height
  (sketches `Esq_Nom_5` to `Esq_Nom_1`, from +Z to −Z; Liberation Sans Bold): a name is changed in the app, on the
  text, then the combine feature `Noms_graves` must list all the letter bodies (one per letter, two for i).
  Print 3MF `stl/body_v2.3mf` re-exported on 24/11/2026 with this engraving.
- Flange screws: pilot holes Ø2.5 at ±24.4, inner BOSSES Ø8 × 1.5. Pump wall kept at 4 mm.
  8 mm screws: flange 3.2 + 4.8 of thread, the tip stays in the boss. ⚠️ Beyond 8.7 mm, it comes out.
- CLIPPED LID taken from the measuring box v4: 2 mm plate (Y 33 to 35), 4 mm lip at 0.15 from the walls,
  V groove, 0.4 beads in segments (300 mm in total), lead-in chamfer, screwdriver opening notch on the −X wall.
  Replaces the sliding lid; rails, cornice, ribs and detents removed.
- BOTTOM: 4 magnets 19 × 9 × 4.6 inserted FROM THE OUTSIDE (pockets open at the ±Z ends, scale catch at the
  entrance, inner base that carries the roof) and 2 countersunk screws Ø4.5 at 200 centres, between the board
  and the motors.
- ELECTRONICS, replaces the DevKit V1 and its D4184 modules:
  - XIAO ESP32-C6 and its retainer, modules taken as they are from the measuring box v4 — USB-C socket at the BACK
    (−X wall), recessed by 0.5, z = −50.
  - Adafruit 6318 board (8 AO3406 MOSFET channels, MCP23017 on I2C): SIMPLIFIED model at the dimensions of the
    Adafruit STEP, on 4 posts with RIBBED PINS (holes MEASURED at 2.55; core Ø2.25, 3 ribs that bite by 0.20,
    VALIDATED on test_pions on 17/10/2026), back of the board 4 mm from the bottom, terminal blocks towards the
    pumps. 15 mm from its terminal blocks to the back of the motors for the wires.
  - MINI560 PRO (24 → 5 V for the XIAO) in a clipped CRADLE: 2 rails, 2 walls with a 0.4 lip, stops at the
    corners, short sides open for the wires. Board MEASURED 32.75 × 17.75 (VALIDATED on test_mini560 v2,
    16/10/2026). Between the jack and the board.
  - DC-022B jack (5.5 × 2.1) in the back wall, Ø8.2, at the height of the USB-C socket (8.6 from the underside),
    z = 50.
- BOX 90 × 70 × 296 (v1: 140 × 50 × 250), width as tight as possible. Body 296 × 90 × 68.
- No display (decided on 14/10).

## Wiring diagram

`docs/pompes-nutriments-cablage.drawio` (draw.io), made by `outils/schema.py`: jack, MINI560 PRO, SS34 diode, XIAO,
6318 board (0x20) and the 5 pumps on its channels 0 to 4, in the 2027 order (Micro, Calcium, Grow, Bloom, pH Down).
Channels 5 to 7 free. No fuse. Regenerate: `python3 -I outils/schema.py`

## ⚠️ Electronics — know this before wiring

- 6318 board: 3 to 24 V DC at most on the channels, for a "24 V" supply that often gives 24.5 V with no load:
  zero margin. Measure the supply with no load.
- MINI560: the PRO only (7 to 32 V). The plain MINI560 is rated for 20 V at most on its input. Its EN pin
  may need to be tied to VIN depending on the module.
- USB-C and the MINI560 feed the same 5 V of the XIAO: a diode (SS34) on the MINI560 output, or unplug the
  24 V before plugging in the USB. Same rule as board D: never two sources on the same rail.
- Jack: centre positive. No fuse on the 24 V input (the author's choice).
- A shorted MOSFET runs its pump endlessly, the firmware can do nothing about it: a hardware cut-off
  of the 24 V is justified.
- When the XIAO reboots, the MCP23017 switches its outputs back to inputs: check that the gates of the 6318 have
  their pull-down to ground, otherwise a pump can start by itself.
- FIRMWARE: `esphome/doseur-nutriments.yaml` describes the DevKit V1 and 4 pumps on GPIO. v2 needs a
  rewrite (XIAO, MCP23017, 5th pump Calcium) — NOT DONE.

## Checks — outils/controles.sh (14/10/2026, redone on 17/10; on SolidCraft on 19/11, see SolidCraft rebuild)

`outils/jeux.py` (FreeCAD + numpy, removed with the .scad), on the placed meshes of the 3D view: distance between
surfaces (vertices, triangle centres and points every 0.5 mm along the edges, in both directions, up to 6 mm) and
points of one mesh INSIDE the other (ray parity), with their depth. An intended contact gives 0 without interference;
hence also clearances PER ZONE, contacts excluded. 594 s. No unexpected interference.

```
  pumps / body           0      flanges bearing on the wall, nothing inside
  motors / holes         0.94   radial (Ø28 in Ø30, tessellation included)
  pumps between them     1.00   neighbouring ears
  pumps / lid            5.6    top of the flanges / lip
  lid / body             0      plate on the joint; bead at the bottom of the groove: 0.044 (0.05 intended)
  board / body           0      back on the posts; 0.20 into the body = the ribs of the pins, intended
  board / motors         > 6    (15 mm from the terminal blocks to the back of the motors)
  XIAO / body            0.004  sitting on its bed; ⚠️ 0.145 into the lower edge of the USB hole: the socket shell
                                of the STEP, known from the measuring box v4 (fitted without trouble in v3)
  XIAO / retainer        0.195  stud on the shield
  jack / body            0      collar and nut bearing; barrel in the wall: 0.20 radial
  jack / MINI560         3.9    cradle lengthened to 32.75 (17/10)
  board / MINI560        5.8
  MINI560 / body         0      sitting on its rails, nothing inside
  magnets / body         0      against the bottom of the pocket; sides and catch: 0.20
  body / retainer        0      tabs in their pockets, nothing inside
```

The XIAO (mesh of the STEP) is not closed: nothing is tested INSIDE it, only its distance and its points inside
the parts.

## Test parts — printed in ASA, all validated

Same modules as the box (cradle, posts), on a 2 mm base plate. They are not in the 3D view.
Parts of the .scad, NOT rebuilt in SolidCraft (already printed): git history (049311f).

```
part "test_mini560"   39.6 × 24.5 × 6.5   MINI560 PRO cradle. v1 (30 × 18.2, vendor dimensions): too short;
                                          v2 at the measured dimensions (32.75 × 17.75): "perfect" (16/10/2026)
part "test_6318"      53.8 × 21 × 9.1     the 4 posts of the 6318. Interference 0.08 then 0.12: too loose — the real
                                          hole is 2.55, not 2.5 (STEP)
part "test_pions"     42 × 42 × 9.1       5 pins from 0.15 to 0.35, value engraved in hundredths, on a diagonal to
                                          try each one in a corner hole of the board. 0.20 chosen (17/10/2026)
```

Lesson: on Ø2.5 pins, a step of 0.04 is lost in the printing accuracy; a whole range at once (test_pions) settles
it in one print. Measure the real hole before anything else.

## Printing

3MF with thumbnail (`mecanique/slicer/exporter_3mf.sh`), ASA:

```
stl/body_v2.3mf      1   24/11/2026, from body.sc (2027 engraving), BOX FRAME (90 × 68 × 296, upright):
                         bottom on the print bed diagonally through slice.sh -R 90,0,45 (269.6 × 269.6 × 68),
                         checked by PrusaSlicer on 24/11/2026; -R 90,0,0: length along Y        no support
stl/lid.3mf          1   17/10/2026, OpenSCAD: top on the print bed (296 × 90 × 6)              no support
stl/retainer.3mf     1   17/10/2026, OpenSCAD: on its edge, as it is (like the scale)           no support
```

The old `stl/body.3mf` (OpenSCAD, 17/10/2026, pH Up engraving, already oriented for the print bed) was removed on
24/11/2026. The STL files of 14/10 (body, lid, retainer, test_mini560, test_6318) are removed: they had the old
cradle and the old pins. Test parts: parts of the source, to be re-exported if needed.

⚠️ 296 mm: the CORE One (250 × 220) cannot take it. CORE One L (300 × 300), preferably DIAGONALLY
(footprint 273 × 273). The slicer chain (`impression-3d` skill) only targets the CORE One so far: no L profile.
Both test parts fit on the CORE One.

## To validate at printing

- MINI560: board thickness still assumed to be 1.6 (the v2 cradle holds: it is right).
- Jack: measure the barrel received (7.8 to 8 depending on the vendor), adjust `jack_d` (8.2).
- XIAO: that it engages properly, buttons included (same mounting as the measuring box v4).
- Lid: 0.4 beads over a length of 296 mm (the measuring box only has 134).
- Magnets: the catch must still be passable by pushing.
- Tubes: outer diameter to be measured before adding a guide.

## SolidCraft rebuild (18/11/2026)

History: the generators mentioned here (`solidcraft/`) have been removed since the freeze, last state at commit
4836a17.
Body, lid and retainer remade in SolidCraft 0.44.1 (parametric CAD), same method as the Trommel: sketches at exact
coordinates, automatic constraints then exact dimensions in two passes, each sketch at 0 degrees of freedom. Same
parameters, same formulas as `pompes_nutriments.scad` (`solidcraft/param.py`).
The .scad was REMOVED on 20/11/2026 (decision A of the migration), with its 3D view (`outils/vue3d.sh`), its checks
(`outils/controles.sh`, `jeux.py` under FreeCAD) and its fidelity checks (`outils/fidelite.sh` and `fidelite.py`
against the original, `solidcraft/outils/fidelite.sh` against SolidCraft): last .scad at commit 049311f.
3D view: https://precisetinkerer.com (the only view kept up to date).

```
  solidcraft/param.py                parameters (names from the .scad), XIAO / 6318 / MINI560 frames, view dimensions (vue())
  solidcraft/pieces/{corps,couvercle,verrou}.py   one function per part, one named operation per shape
  solidcraft/pieces/achats.py        6318 board, MINI560 and jack for the view (shared module achats.py)
  solidcraft/pieces/commun.py        planes of the box frame, plan_ext and cav2d, frames of the shared modules
  solidcraft/construire.py           → solidcraft/sc/<part>.{json,sc,step} (untracked), travail/solidcraft/
  solidcraft/vue3d.sh                3D view, WITHOUT OpenSCAD (19/11/2026): parts and purchased
                                     parts as 3MF exported by SolidCraft, pump = ref/pompe.3mf, XIAO = ref/xiao.3mf
                                     placed by a matrix (achats.xiao_carte), dimensions from vue() in param.py
  solidcraft/controles.py            clearances and interferences, same pairs and zones as outils/jeux.py (removed),
                                     without FreeCAD (../tools/jeux.py): borne python3 -I solidcraft/controles.py
                                     → travail/controles_solidcraft.txt
  ../tools/solidcraft/               sc.py, construction.py, fidelite.py, gravure.py: shared by the SolidCraft rebuilds
                                     (except fidelite.py and modules/ below: removed in the clean-up of 22/11/2026,
                                     last state at commit 7c46998)
  ../tools/solidcraft/modules/       XIAO (base, socket, pockets and retainer), 6318 posts, MINI560 cradle,
                                     purchased parts (6318 board, MINI560, jack, XIAO placement), clipped lid
                                     (lip, groove, bead profile, lip lead-in; 19/11/2026),
                                     magnets with catch (bases, pockets, catches, model; 19/11/2026, for the valve
                                     box; body remade: 182,259.02 mm³, 777 faces, unchanged):
                                     modules shared by the pump box, the level boxes v1 and v2 and the valve box,
                                     drawn in their own frame (sc.Repere). Body, lid and retainer remade with them on
                                     19/11/2026: same volumes, same faces, same fidelity
```

Fidelity to the OpenSCAD render of `<part>_place`, measured before the removal (distances in both directions,
vertices and triangle centres):

```
  body        0.012 mm   volume −52.8 mm³ (−0.029 %)
  lid         0.003 mm   volume −0.3 mm³
  retainer    0.007 mm   volume +0.1 mm³
  6318 board  0.011 mm   volume −2.2 mm³ (purchased part, view only)
  MINI560     0.000 mm   exact volume (purchased part, view only)
  jack        0.010 mm   volume −0.6 mm³ (purchased part, view only)
```

The deviation of the body comes from the OpenSCAD FACETS, not from SolidCraft: its circles are inscribed polygons
(`$fa = 3`, `$fs = 0.2`; pins `$fn = 32`, ribs `$fn = 12`), which leave more material around the pump holes.
Rendered with `$fa = 1` and `$fs = 0.05`, the OpenSCAD body drops to 182,258.2 mm³, against 182,258.9 for SolidCraft.
The maximum deviations (0.010 to 0.012) are on the ribs of the 6318 pins: Ø0.6 in 12 facets in the .scad.

Pitfalls:

- Engraving: `sketch.text` has no kerning. Letters placed one by one at the ink positions of the `text()` of
  OpenSCAD 2021.01, recomputed without OpenSCAD (`../tools/solidcraft/gravure.py`, 19/11/2026; before:
  `lettres_openscad.json`, SVG export from OpenSCAD, removed): same positions within 5e-5, body within 0.0004 mm³ and
  same faces.
- Lid groove (envelope of two offsets in the .scad): two drafted frustums of 29.36° from the bottom of the groove,
  corners in `preserve_curvature` (sharp mitres, like the envelope). "round" would give arcs, those of an
  `offset(r)`.
- Lip lead-in (rounded offset in the .scad): 45° draft, corners in round.
- `cav2d` only offsets inwards: outwards, a draft on the extrusion.

Checks (19/11/2026, finest meshes from `construire.py`, 54 min): same results as with the OpenSCAD meshes
(`outils/controles.sh`, FreeCAD), up to the facets: motors under the wall 0.946 (0.942), lid lip 0.050 (0.044), jack
in the wall 0.197 (0.200), 6318 pins tight at 0.20 in the board (intended), XIAO open (STEP): clearance only.
`../tools/jeux.py` run again on the OpenSCAD meshes gave exactly the FreeCAD report (same clearances, same points in
interference, same depths).
Not rebuilt: test parts, print 3MF files (`stl/*.3mf` remain the OpenSCAD ones).
The engraved names were those of the .scad (pH Up as 5th) until 23/11/2026, see v2 above.

## Freeze (21/11/2026)

- The three parts are the .sc files produced one last time by the generators (`solidcraft/construire.py`), frozen as
  they are (`solidcraft/geler_pompes.py`, `../tools/solidcraft/geler.py`): anonymous dimensions d1…dN and fixed sketch
  planes, same bodies and same volumes. Sheet (Design Properties): revision v2, description, project.
- The purchased parts are the shared components, linked: XIAO, 6318 board, MINI560, jack and its nut, 5 NKP-DA-S06B
  pumps (solids from the original STEP), 4 magnets. Placed at the frames of the generators (matrices in
  `assembly.sc`); board, MINI560 and parts: volumes and bounding boxes identical to the generators; jack −40.6 mm³
  (sleeve opened through). Deviations: `../components/README.md`.
- `vue.json`: dimensions shown by the 3D view, frozen at the freeze (`vue()` of `param.py`). To be redone if the
  geometry changes.
- Modifying a part: open it in SolidCraft, modify, save; then, from the repository,

  ```
  python3 mecanique/outils/solidcraft/liens.py maj        (cache removed from linked parts, assembly.sc updated)
  python3 mecanique/outils/solidcraft/verifier.py mecanique/pompes-nutriments
  ```

  then checks and 3D view. A modification to PRINT: revision v3 in the sheet, 3MF `stl/<part>_v3.3mf`.
- FAST OPENING (23/11/2026, requested by the author): in `body.sc`, the 5 engraved names (`Nom_1` … `Nom_5`) are
  separate bodies at the end of the tree (one letter = one body), removed by a single cut, `Noms_graves`. Same shape
  (182,259.02 mm³); opening 31 s → 25 s (SolidCraft 0.46.2). One letter more or less in a name: one body to add
  to or remove from the tools of `Noms_graves`. Direct editing (`../tools/solidcraft/editer_sc.py`).
- Checks (21/11/2026, `outils/controles.py` on `assembly.sc`, 639 s instead of 54 min): same results as on 19/11 up
  to the facets (body in fine quality instead of finest, pump at chord tolerance 0.05): motors under the wall 0.933
  (0.946), lid lip 0.050, jack in the wall 0.186 (0.197), 6318 pins tight at 0.20 in the board (intended), magnets:
  sides and catch 0.20, pumps between them 1.00 and 5.6 under the lid, jack / MINI560 3.9, board / MINI560 5.8.
  XIAO: ⚠️ 0.150 into the lower edge of the USB hole (0.145 with the STEP mesh; same value as the level box),
  retainer 0.200; closed solid, so also tested inside (0.046 of the body in its socket).
- Export of the body: \~5 min in standard quality (the SolidCraft mesher does not reach its minimum angle on 39 faces),
  hence \~6 min for the 3D view; in fine quality, 30 s.
- ⚠️ A .sc is a zip: never open it on two computers at the same time.
- ⚠️ `stl/lid.3mf` and `stl/retainer.3mf` are still the OpenSCAD ones (17/10/2026, no revision in the name): to be
  re-exported from the .sc files (`stl/<part>_v2.3mf`) at printing time, on the go-ahead. Body done: `stl/body_v2.3mf`
  (24/11/2026), in the box frame (orientation: `-R` of slice.sh, see Printing).

## Tools

```
body.sc, lid.sc            parts (sources, revision v2), in the box frame, in place
retainer.sc
assembly.sc                parts and components placed
vue.json                   dimensions of the 3D view (frozen at the freeze)
outils/controles.py        clearances and interferences     borne python3 -I outils/controles.py
outils/vue3d.sh            3D view                          sh outils/vue3d.sh
outils/extraire.py         STEP → ref/*.3mf                 python3 outils/extraire.py   (SolidCraft, step.py, since
                                                            21/11/2026; FreeCAD before, last commit ebbe598; the
                                                            tracked ref/*.3mf are the FreeCAD ones, same shapes)
outils/schema.py           wiring diagram (draw.io)         python3 -I outils/schema.py
```

Everything is run from this folder. Removed with the .scad on 20/11/2026 (git history, 049311f): `outils/vue3d.sh`,
`controles.sh`, `jeux.py`, `fidelite.sh`, `fidelite.py`, `solidcraft/outils/fidelite.sh`.
`travail/` (untracked): intermediate meshes and logs.

## References (ref/, 3MF)

```
ref/pompe.3mf              fidelity reference of the component ../components/hydraulics/kamoer-nkp-da-s06b.sc (same
                           frame, 0.027 mm); the pump, in its own frame: origin at the centre of the bore, on the
                           bearing face of the flange; +X leaves the box, tubes towards −Y. 112,000 facets.
                           NKP-DA-S06B with a shape identical to the Adafruit model of the STEP (13/10/2026)
ref/origine_corps.3mf      original body and lid (v1), box frame: the fidelity reference of v1
ref/origine_couvercle.3mf
```

## Views (`part` of the .scad, removed with it)

assemblage, eclate (lid lifted by 60), ouvert (without lid), coupe (plane z = coupe_z), coupe_x (plane x = coupe_x),
comparaison (source in colour, v1 original transparent), `*_place` (box frame), tests_place (test parts next to the
−Z end). Remaining: `png/v2_*.png`; `png/v1_*.png`: the original box.
The 3D view replaces them (lid lifted or hidden, sections).

## History — v1 (13/10/2026)

Faithful rebuild of "Box pompe": 140 × 50 × 250, 4 pumps at z = ±30 and ±90, cable gland Ø13, sliding lid with V
grooves on rails, tab, detents, cornice and ribs. Fidelity measured by `outils/fidelite.sh` (removed; vertices AND
triangle centres, in both directions): body 0.0064 mm, lid 0.0042 mm.
⚠️ The triangle centres are essential: the vertices of a through hole all lie on its edges; a missing hole went
unnoticed with the vertices alone.
