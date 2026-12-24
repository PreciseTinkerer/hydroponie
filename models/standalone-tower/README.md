# Hydroponic tower · v1 (2026-11-15)

8 stages of 3 net pots stacked on a column, watering head, Ø 215 tank with the pump at the bottom.

**Sources**, since 22/11/2026: the .sc files in this folder (`stage.sc`, `tank.sc`…: one printed part each, with its
revision), edited by hand in SolidCraft, assembled in `assembly.sc` with the purchased parts, shared components
(`../components/`). See Freeze. Before: Python generators `solidcraft/` (20/11/2026; removed after the freeze, last
state at commit 9ddb8ee), a rebuild of `tour.scad` (OpenSCAD), removed once fidelity was measured (last .scad: commit
e4656f5). See SolidCraft rebuild. Original reference: `ref/Tower_v0.3.STEP`, the author's original assembly (folder
"Hydroponie Tower"), exported on 14/11/2026 at 23:29 (12,453,897 bytes, md5 aacd445b4a7b8900a4222ab9fa251732). KEPT in
the folder: it is the file read by `outils/extraire.py`, `outils/controles.py` and `../tools/solidcraft/step.py`.

v1 = FAITHFUL rebuild: every designed part is remade dimension by dimension and checked against the STEP (see
Fidelity), first in OpenSCAD (`tour.scad`, 15/11/2026), then in SolidCraft. Nothing is modified yet: v1 is the
starting point for changes (v2, branch `tour-hydroponique-v2`, has its own source).

## Interactive 3D view

https://precisetinkerer.com: rotation, zoom, one checkbox per group of parts,
longitudinal, transverse and horizontal sections with the cut surfaces filled, preset views. A starting view is
chosen in the address: `#tete`, `#pied`, `#face`, `#cote`, `#dessus`, `#dessous`.
Republished at the same address after each change: `sh outils/vue3d.sh` (meshes, vue.json, publishing).
Stages, net pots and substrates: a single mesh each (`stage.sc` and the components, own frame), placed 8 or 24 times
by the matrices of their occurrences, read back from `assembly.sc` (`outils/vue3d.py`); the other groups are exported
from `assembly.sc`, in place. Standard quality. These are not print files.
`travail/vue3d/vue3d_autonome.html`: the same page, everything embedded, opens without a server.

## Parts

```
part              qty  (name in the STEP); source: <part>.sc, revision v1
stage              8   stage (tower stage v2.4): Ø 130 × 156, 3 pockets tilted at 45° (60°, 180°, 300°), each one a
                       10° truncated-cone cut extended by two flat flanks, closed by a tray drilled Ø 65 (net pot
                       seat, 4 lugs); above the tray, the wall is hollowed out under a 15° conical roof.
                       Central tube, 3 low ribs, male bayonet underneath, female on top. Every second stage is
                       turned by 180° in the column (pitch 148.1)
top                1   top stage (tower top v1.002): no net pots, bottom drilled with 6 holes and engraved with a
                       gauge (marks, "min" / "max": solidcraft/gravure_top.py, taken from the STEP by
                       outils/gravure.py), closed central tube with 3 windows and 21 sockets
top_centre         1   central head (tower top v1.1): cap of the central tube, 3 oblong windows (water outlets),
                       3 tabs with small bumps that snap into the sockets of the top stage, 3-arm star
                       recessed 0.3 on top
cover              1   cover (tower cover v1.0), 3 ears
down               1   bottom stage (tower down v1.1): no net pots, sits on the tank cover, openwork bottom that
                       carries the filter
mesh               1   filter: foam disc Ø 125 × 20, hole Ø 23
tank               1   tank (tower bac v1.2): reservoir Ø 215, bottom with a ring and 24 ribs, 3 channels, hole Ø 16
tank_cover         1   tank cover (tower bac cover v1.2): crescent-shaped opening around the column
tank_cover_plug    1   crescent plug (second body of tower bac cover v1.2, not in the STEP): closes the opening
                       of the tank cover; 2 mm plate, 1.5 mm skirt 0.3 inside the opening (see Crescent plug)
tank_bottom        1   tank bottom (tower bac down v1.1): 3 bent channels, 3 holes
foot               1   base (tower foot v1.0): openwork platform under the tank, bayonet ring, 3 dovetails
leg                3   legs (tower leg v1.0), tilted at 35°, tenon at the top, groove at the bottom
foot_pad           3   foot pads (tower foot type 2 v1.1): Ø 55 pad, dovetail tenon
plug               1   pocket plug (tower plug): closes a pocket without a net pot, bayonet with 4 tenons
pipe               1   pump pipe (pump pipe): Ø 17 × 226, external thread with a 1.7 pitch
```

Purchased: shared components (`../components/`), exact shapes from the STEP imported as they are (no dimensions),
each one in the own frame of its product; `ref/*.3mf` (FreeCAD meshes of the STEP) kept as reference:

```
  pompe_eb304     hydraulics/pump-eb-304.sc        EB-304 pump (8 bodies), at the bottom of the tank
  pompe_air       hydraulics/air-pump-small.sc     small air pump (2 bodies), under the tank
  vanne_flotteur  hydraulics/float-valve.sc        float valve (2 bodies), in the tank
  panier          misc/net-pot.sc                  net pot (3 bodies), 24, one per pocket
  substrat        misc/substrate-cube-40.sc        40 × 40 × 40 substrate block, 24, one per net pot
```

Assembly frame (the one of the STEP): Y up, column of stages at x = z = 0, tank and base at x = 34, ground (underside
of the foot pads) at y = −139.5. Each part has its own frame (the one of the original part). The placements are
those of the occurrences in `assembly.sc`: at the freeze, the `m_*` matrices of `solidcraft/param.py` (same formulas as
the Assembly section of `tour.scad`), checked against those of the STEP: deviation ≤ 1e-6 mm (3.5e-7 read back by
SolidCraft on 21/11/2026; `assembly.sc`: see Checks). Net pots, substrates and plug are defined there in the pocket
frame (on the front face of the tray, substrate 18.2 lower): the 24 pockets of the STEP follow exactly this rule.

Pocket fillets: The original drawing made them as free-form surfaces (81 B-splines per stage). The rebuild builds them as
rolling-ball fillets, on chains of centres computed in the source (`solidcraft/pieces/chaines.py`: slices [centre,
towards surface 1, towards surface 2]); see SolidCraft rebuild for how. At the upper corners of the tray (faces F153
to F156 and F212 to F215 of the STEP), the ball of the R2 round of the tray rolls, where the front face ends, on the R2
front face / roof fillet (centres 4 from its spine) against the R10 fillet then the R65 cylinder, up to where the two
meet; that fillet itself turns around the end of the R10 round of the roof (`sp_chA`, `sp_chB`). Each chain serves
both faces of the tray, the centres being shared: R2 in front and R0.5 behind, R2 and r3.5.

## Note

- As in the STEP, the plugged pocket (stage 2, pocket at 180°) also has its net pot: the two overlap. Kept as is; the 3D view removes them (outils/vue3d.py, 18/12/2026).

## Fidelity (20/11/2026; stage re-measured on 22/11/2026)

Measured on the parts from the generators (`solidcraft/fidelite.sh`, removed with them), the same as the frozen .sc
files; since the freeze: `sh outils/fidelite.sh [part...]` (export of `<part>.sc`, then the same comparison).
Each SolidCraft part (check mesh in fine quality, own frame) compared to the mesh of the STEP (chord tolerance 0.01):
volume, then exact point / triangle distance from a grid of points (step ≤ 0.6) on each triangle to the surface of the
other mesh, in both directions. Tolerance 0.05. Alongside, the max deviation of the OpenSCAD v1 (15/11/2026, same
tool).

```
  part          volume     max deviation (source → STEP / STEP → source)   points > 0.05      OpenSCAD
  mesh          +0.008 %   0.0049 / 0.0042                                  0 / 0              0.0049
  foot_pad      +0.021 %   0.0097 / 0.0082                                  0 / 0              0.0079
  leg           −0.003 %   0.0580 / 0.0011                                  7 / 0              0.0362
  plug          +0.005 %   0.0063 / 0.0056                                  0 / 0              0.0056
  foot          +0.007 %   0.0271 / 0.0271                                  0 / 0              0.0272
  down          +0.014 %   0.0111 / 0.0106                                  0 / 0              0.0110
  cover         −0.009 %   0.0097 / 0.0103                                  0 / 0              0.0164
  tank_cover    +0.004 %   0.0126 / 0.0120                                  0 / 0              0.0178
  tank_cover_plug −0.006 % 0.0281 / 0.0237                                  0 / 0              —
  top_centre    +0.008 %   0.0017 / 0.0015                                  0 / 0              0.0082
  top           +0.012 %   0.0111 / 0.0109                                  0 / 0              0.0110
  tank_bottom * −0.022 %   1.0498 / 0.8952                                  6,975 / 67,742     0.0411
  tank *        −0.143 %   1.0498 / 0.8913                                  3,774 / 33,413     0.0340
  pipe          +0.010 %   0.0215 / 0.0216                                  0 / 0              0.0044
  stage *       +0.758 %   1.6314 / 1.2054                                  11,467 / 593,726   0.0391
```

Points beyond 0.05 (source → STEP / STEP → source):

- leg: 7 points at 0.058 at most, source → STEP, at the shared corner of the two 0.5 chamfers of the groove entrance
  (z = ±4.07, near the inner face); in the other direction 0.0011: the whole STEP surface is there.
- \* tank_bottom, tank: remade on 23/11/2026 feature by feature (see Quick-opening rebuild), measured in
  fine quality. Tank volume: −0.143 % on the mesh, the facets; the .sc is −57 mm³ (−0.009 %) from the original
  volume (663,108.1 / 663,165.5 mm³); bottom: −57 mm³ as well (223,622.2 / 223,679.0). Deviations, deliberate
  simplifications (22/11/2026, the author: simplify rather than exact fillets that cost too much):
  - 1.05 at the noses of the outlets, at the corners of the groove (|x| from 4 to 5.6 from the mid-plane): the R1 there
    is the arc of the mid-plane as a prism, where the original drawing makes the ball follow into the R2 fillets of the groove;
    0.89 in the other direction;
  - 0.97 (tank, y = −111.9) and 0.90 (bottom, y = −12): end of the R2 channel / wall fillet, as a vertical prism
    stopped where the original drawing makes it turn into the junction with the skirt or the cone.

  Before, on the parts from the generators: 0.0354 and 0.0409 / 0.1672 (15 points: a chip of 0.01 mm³ under the
  basin).
- pipe: 0.022, the thread core that shaves 0.02 off its root (see SolidCraft rebuild); OpenSCAD: 0.0044.
- \* stage: remade on 23/11/2026 without its ball webs (see Quick-opening rebuild): fillets and rounds of the pocket
  sharp (R10 against the stage, R2 of the front edge, R10 and R2 of the recess, R11.5, R8.5, R0.5 and r3.5 of the
  void), hence +930 mm³ (+0.76 %, 123,587.6 against 122,674.3 in the original drawing) and the deviations: 1.63 at the
  tray / roof / stage corners (y ≈ 29.6), 1.2 in the other direction at the same place; mean 0.015 / 0.062. Before,
  with the webs: −0.011 %, 0.0392 / 0.0346.

Details: `travail/solidcraft/fidelite.txt`, since the freeze `travail/fidelite/fidelite.txt` (untracked). Comparisons
under borne (8 GB cap, only the command is killed), one part at a time per call. `outils/fidelite.py` processes the
points in batches of 200,000, in blocks of at most 2 million pairs counted in advance; without batches, it went up to
13 GB and ran out of memory. Duration: from 1 min (filter) to 1 h 35 (pipe: the thread,
3.4 million points).

## Freeze (22/11/2026)

- The fourteen parts are the .sc files produced one last time by the generators (`solidcraft/construire.py`), frozen
  as they are (`solidcraft/geler_tour.py`, removed with them; `../tools/solidcraft/geler.py`): anonymous dimensions
  d1…dN and fixed sketch planes, same bodies and same volumes. Sheet (Design Properties): revision v1 (nothing
  printed), description, project.
- ⚠️ Without a cache (linked part), a .sc is re-evaluated each time it is opened. Since the rebuilds of 23/11/2026,
  SolidCraft 0.46.2: `stage.sc` 24 s (83 features, 101 KB; before: \~20 min in 0.45, 1,931 features of which \~1,800
  frozen web slices, 4.9 MB), top 66 s, cover 34 s, tank 18 s, top_centre 16 s, tank_bottom 14 s, tank_cover 13 s,
  pipe 10 s, down 8 s, the others less than 5 s. 0.46.2 is about 2 times slower than 0.45.0 on these parts (tank
  10.3 → 17.9 s, bottom 7.4 → 14.5 s).
- Purchased parts: shared components (`../components/README.md`) — `hydraulics/pump-eb-304.sc`, `air-pump-small.sc`,
  `float-valve.sc`, `misc/net-pot.sc`, `substrate-cube-40.sc`: shapes from the STEP in the own frame of their product,
  bounding boxes within 0.023 mm at most of `ref/*.3mf` (FreeCAD chord tolerance). The bodies of the first occurrence
  of each product are exported as STEP after a single `file.insert_step` of the tower STEP (48 s), then re-imported
  through the inverse of their placement: deleting the 18 other products after the import took \~20 min per
  purchased part.
- `assembly.sc`: 77 occurrences (8 stages, top stage, central head, cover, plug, bottom stage, filter, pipe, tank, its
  cover, its crescent plug and its bottom, base, 3 legs, 3 foot pads; EB-304 pump, air pump, float valve, 24 net pots,
  24 substrates), 134 bodies, 5,273,166.99 mm³ (sum of the parts and components); `m_*` placements from `param.py`, all occurrences
  grounded (no moving part). ⚠️ 56.1 MB at the freeze (15.0 MB in git on 20/12/2026): STEP copy of each linked design (stage 27 MB, tank and tank bottom 9 MB
  each, before compression); above the GitHub warning (50 MB), below its limit (100 MB), and each update adds as much
  again to the history.
- `vue.json`: dimensions shown by the 3D view (`vue()` of `param.py`: version, ground, stage, tank) and `"source"`,
  frozen at the freeze; the matrices of the stages, net pots and substrates are no longer in it: `outils/vue3d.py`
  reads them back from `assembly.sc`.
- Modifying a part: open it in SolidCraft, modify, save; then, from the repository,

  ```
  python3 mecanique/outils/solidcraft/liens.py maj        (cache removed from linked parts, assembly.sc updated)
  python3 mecanique/outils/solidcraft/verifier.py mecanique/tour-hydroponique
  ```

  then checks and 3D view. Bump the revision only if the modification is printed.
- ⚠️ A .sc is a zip: never open it on two computers at the same time.

**Checks** (`outils/controles.py`, 22/11/2026, on `assembly.sc`; 5 min): `assembly.sc` against the STEP, nothing
saved.

- placements: each occurrence against the STEP occurrence of the same product (displacement of the corners of a
  200 cube centred on the part origin): 3.5e-7 mm at most, except the plug, 4.0e-5 (angle of `m_plug`, −124.6748°,
  rounded to 1e-4°); no STEP occurrence without a part;
- bodies: bounding box of each of the 133 bodies against that of the closest STEP body: 0.0005 mm at most (legs;
  plug 0.0002, the others 0); since the stage rebuild (23/11/2026), stage 0.60 (pockets without their webs);
- 133 bodies, 5,245,505.40 mm³ (5,253,007.70 after the stage rebuild);
- since 20/12/2026, 134 bodies, 5,273,166.99 mm³: the crescent plug is not in the STEP, so it is left out of both
  comparisons (`HORS_STEP`) and checked on its own (see Crescent plug). Run of 20/12/2026: 72 s.

Details: `travail/controles_solidcraft.txt` (untracked).

## Crescent plug (20/12/2026): tank_cover_plug.sc

The plug that closes the crescent opening of the tank cover is the second body of the original part
`tower bac cover v1.2`, removed by its last feature: it is in neither the
STEP nor the final geometry of the part. Recovered on 20/12/2026 from the original part, both bodies
exported as STEP (`travail/bac_cover_2corps.step`, untracked).

- Shape (`step.py analyse`): the opening of `tank_cover.sc` (4 tangent arcs: R 99.9 around the tank axis, two tips
  r 31.708, R 69.5 around the column axis), plate 2 mm thick and 3 mm wider all round, top edge chamfered 1; skirt
  1.5 mm thick, 17.5 mm high, 0.3 inside the opening, bottom outer edge chamfered 0.5. `step.py` reads the column end
  of each tip arc of the skirt as a plane: The original drawing splits the arc there, the mesh points lie on the arc.
- Built by `outils/rebuild/bac_cover_plug.py` (2 sketches fixed, 2 extrusions, 2 chamfers; kept for the record, the
  .sc is the source), in the frame of `tank_cover.sc`, so it sits in `assembly.sc` at the same place as the cover
  (translation 34, 287.6, 0), grounded.
- Checks: volume 20,159.29 mm³ against 20,160.58 in the STEP (−0.006 %), 24 faces as in the STEP; max deviation
  0.0281 / 0.0237 (`fidelite.py`, STEP chord 0.01), no point beyond 0.05; minimum thickness 1 mm, no sharp edge
  (`epaisseur.py`); no interference with the rest of the assembly (`inspect.interference`, the plate rests on the top
  of the cover at y = 287.6).
- 3D view: group `bac_plug`, black like the tank cover (same original part), checkbox of the tank.

## Quick-opening rebuild (23/11/2026): tank.sc, tank_bottom.sc, stage.sc

Remade feature by feature, to open fast:
55 and 42 features instead of 322 and 331. Command lists: `outils/rebuild/bac.py` (step v7) and `bac_down.py` (v2),
kept for the record: the .sc files remain the source, modified in SolidCraft. Method:

- same features as the original drawing, in its frame; sketches fixed (`sketch.constraint.fix`);
- analytic parts, no sweep: the channel and its groove in three pieces (vertical prism, 30° revolution around the
  axis of the bend, straight prism), since a boolean on a swept face slows down all the following ones;
- tools as separate bodies, grouped: one cut before the union (bayonet, holes in the bottom), one union (stops,
  bottom and ribs, boss, channels), one final cut (grooves, hole); each tool on the big body costs ≥ 0.4 s;
- native fillets and chamfers refused or too slow (Chanfrein6: "chamfer larger than faces allow"; R1 of the outlets:
  the ball folds over at |x| = 4.2, 70 s; R2 channel / bottom basin: "Unable to Process Rollover"): ramp of Chanfrein6
  as a triangular prism bounded at the lip; Conge6 (R1) as a prism of the arc of the mid-plane (radius 1.02, it cuts
  wall and ceiling at under 11°), joined to the groove tool before its pattern (free); Conge3 (R2) as a vertical prism
  of the section (radius 2.02); R4.5 and R2 fillets of the channel and the groove in their sections;
- opening without a cache (bench-open): tank 147 s → 11.7 s, bottom \~7 min → 7.4 s; SMLib validation: 3 s of the
  tank (9.8 s without, the app's "Validation" preference, experimental); thickness OK at 1 mm (`epaisseur.py`).

Stage (`stage.sc`): the original part cannot be copied: drafted stage stopped at the cylinder and 15° recess go
through, but R10 / R2 fillets ("Vertex Computation Failure", "fillet larger than the faces allow"; they only go
through without SMLib validation, which the app does) and 1.5 shell ("gap in its offset's loops") are refused, even
without fillets. Taken from the generator of the SolidCraft rebuild (commit 9ddb8ee, `pieces/stage.py`: envelope minus
void, the shell by hand) with `CONGES = False`, frozen as in the Freeze: 83 features, same bodies and colour, pocket
fillets sharp (Fidelity). Opening 24 s in 0.46.2 (before: \~20 min in 0.45).
`assembly.sc` does not have their copies yet (`liens.py maj`: a single update at the end, each one making the history
heavier).

## SolidCraft rebuild (20/11/2026)

History: the generators mentioned here (`solidcraft/`) have been removed since the freeze, last state at commit
9ddb8ee.
The 14 parts remade in SolidCraft 0.44.1. `solidcraft/param.py` keeps the names and formulas of `tour.scad`
(dimensions, profiles, assembly matrices), `solidcraft/pieces/chaines.py` its chains of centres (`sp_TA`, `sp_TB`,
`sp_chA`, `sp_chB`: same formulas, same steps, same bisections). One part per file in `solidcraft/pieces/`; shared
tools in `pieces/commun.py` (revolution profiles around Y, sectors, prisms, envelopes, bayonets), taken from the v2
rebuild. Sketches at exact coordinates, one named operation per shape, each part in its original frame.
Same breakdown as `tour.scad`; where it rolls a ball (`boule_roulante`, envelopes of balls):

- SolidCraft native fillet when it goes through (small bumps of the central head, front round of the pocket bosses,
  arcs of the tank bottom profile);
- otherwise a WEB (`stage.py`, `toile()`: 11 fillets and rounds of the pocket; removed from `stage.sc` on 23/11/2026,
  see Quick-opening rebuild): one slice per step of the chain of centres, the corner between the ball and the edge as a
  pentagon, lofted from slice to slice, minus the pipe of the ball along a spline through the centres. Slices FROZEN
  since 22/11/2026 (`sketch.constraint.fix`, without dimensions): dimensioned, the \~1,800 slices of the stage made
  14,000 parameters, and SolidCraft 0.45 refuses to open a document with more than 10,000 ("document too large");
  301 since. Same shape (Fidelity).
  Ball of r − 0.01: at exactly r, the pipe is tangent to both faces and the booleans fail ("no radial edge use
  classifies"); the fillet joins it with a step of a few hundredths;
- (tank and tank bottom: replaced on 23/11/2026, see Quick-opening rebuild) R2 channel / basin fillet: loft of the
  ball sections (`bac_down.py`, `conge_g2`), arc of r + 0.02 that cuts the two walls at 8° instead of being tangent to
  them;
- (same) R1 round of the edge of the outlets of the tank and of its bottom: native fillet refused ("rolling ball folds
  over itself"; fit: reduce, more than 30 min without a result), because at the end of the lip the path of the
  centres turns on a radius of 0.73 mm, less than the ball. BRUSH web (`bac_down.py`, `arrondi_sorties`): slices in
  half-planes around a line through the middle of the outlet (the planes of the true slices crossed each other on the
  edge side, 16 pairs out of 93), minus a pipe of r − 0.01 where the path turns wide, and spheres of r − 0.005 every
  0.17 mm in the 4 tight bends (hollow of 0.003 between two spheres; a pipe folds over there: "Control Net doubles
  back");
- thread of the pipe: the tooth swept along the helix (`solid.coil`) on an R5.70 core, which shaves 0.02 off the root
  of the thread (a core tangent to the R0.25 fillet of the root makes the join fail).

Engraving of the top stage: outlines from the STEP in `solidcraft/gravure_top.py` (`outils/gravure.py`, regenerated on
20/11/2026: same data as `gravure_top.scad`).
Build: \~40 min for the 14 under borne, SolidCraft 0.45 (22/11/2026: stage 19 min, 68 before the frozen slices; tank
and tank bottom 6 to 7 min; the others less than 2 min).

## Tools

```
<part>.sc             printed parts (sources, revision in the sheet), each in its own frame
assembly.sc           76 placed occurrences (parts and purchased parts), all grounded
vue.json              dimensions of the 3D view (frozen at the freeze)
  borne python3 -I outils/controles.py      placements and bounding boxes of assembly.sc against the STEP (see Checks)
  sh outils/vue3d.sh                        3D view (outils/vue3d.py: matrices of the repeated parts)
  sh outils/fidelite.sh [part...]           fidelity of the .sc files to the STEP (outils/fidelite.py), per part
```

Everything is run from this folder.

```
outils/extraire.py     STEP → ref/*.3mf (purchased parts, own frame) and travail/loc/*.stl (parts, fidelity reference)
                       python3 outils/extraire.py   (TW_REF=0: without ref/; the tracked ref/*.3mf are the FreeCAD
                       ones, same shapes within the 0.05 chord tolerance)
outils/fidelite.py     volume, distances and zones between two meshes
outils/rebuild/        bac.py, bac_down.py: commands of the 23/11/2026 rebuild; stage_sans_toiles.sh: the stage
                       (generator of 9ddb8ee without webs, then freeze); history, see Quick-opening rebuild
outils/gravure.py      outlines of the cut of the top stage at Y −15.8 → travail/gravure_top.py (survey; before the
                       freeze, solidcraft/gravure_top.py, read by the generator: the engraving is in top.sc)
```

Surveys of the STEP: `python3 ../tools/solidcraft/step.py <command> ref/Tower_v0.3.STEP ...`, commands inventaire
(tree, placements, face types), placements (→ `travail/placements.json`), analyse and faces (faces of a body grouped or
one by one, edges), coupe (outlines of a plane cut). Body names: those of the STEP products, "tower top v1.1 (2)" for
the top stage ("tower top v1.002" in FreeCAD). SolidCraft reads the STEP since 21/11/2026 (before: FreeCAD,
`outils/inventaire.py`, `placements.py`, `analyse.py`, `faces.py`, `coupe_y.py`, last commit ebbe598). Shared tools:
`../tools/solidcraft/` (`sc_cli.py`, `step.py`, `exporter.py`, `liens.py`, `verifier.py`), `../tools/vue3d.sh` and
`vue3d.py`.
Removed with the .scad: `tour.scad`, `gravure_top.scad` and the OpenSCAD development renders (`--backend=manifold`); with the generators: `solidcraft/` (`construire.py`,
`fidelite.sh`, `vue3d.sh`, `param.py`, `pieces/`).
`travail/` is not tracked (meshes, logs, trials).

## History

- 15/11/2026: v1 in OpenSCAD (`tour.scad`), faithful rebuild of the STEP. Fidelity at the time: volumes within
  0.018 % at worst, max deviation 0.0411 (tank bottom), no point beyond 0.05 (27 min for the 14).
- 20/11/2026: SolidCraft rebuild, `tour.scad` removed (geometry unchanged).
- 22/11/2026: freeze (see Freeze): .sc sources, purchased parts as shared components, `assembly.sc`; web slices of
  the stage frozen so that `stage.sc` opens (geometry unchanged).
- 23/11/2026: `tank.sc` and `tank_bottom.sc` remade from the original part (Quick-opening rebuild): opening 12 and 7 s,
  max deviation 1.05 (noses of the outlets, simplified). `stage.sc` without its webs: opening 24 s instead of
  \~20 min, max deviation 1.63 (pocket fillets, sharp).
- 20/12/2026: crescent plug of the tank cover (`tank_cover_plug.sc`), recovered from the original part (see
  Crescent plug).

## Printing

Nothing exported or sliced: 3MF and slicing on request (`impression-3d` skill), from `<part>.sc` →
`stl/<part>_v1.3mf`.
