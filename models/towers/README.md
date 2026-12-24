# Hydroponic tower · v2 (2026-11-16)

8 stages of 3 net pots on a bottom stage with filter, outlet base with Ø 50 male end, ring of 6 Gardena drippers,
cover; rotating tower, held by two ring brackets screwed to a 45 × 70 batten.

Parametric source: `tour.scad` (OpenSCAD). Starts from v1 (`../standalone-tower/`), a faithful rebuild of the author's
original assembly (`Tower_v0.3.STEP`, kept in v1 with its extraction and fidelity tools). v1 stays as it is: it is
the original reference.
Rebuilt parts, coordinate frame, placements and fillet construction: see the v1 README, valid here except for what is
listed under Changes since v1.

## Changes since v1

- 16/11/2026 · removed (author's request):
  - at the bottom: tank, tank cover and tank bottom, base, legs, foot pads, EB-304 pump, air pump, float valve, pump
    pipe;
  - at the top: top stage (and its engraving `gravure_top.scad`), central head.

  Kept, unchanged: the pocket plug, the filter, the net pots and substrates (mesh and plug render identical to v1,
  to the bit).
- 16/11/2026 · then removed (author's request):
  - stages: the central tube (it let the pump pipe run up) and its 6 ribs, 3 low ones between the pockets (from the
    wall to the foot of the tube) and 3 high ones (from the corner of each pocket to the tube). The pockets are now
    held by the wall only; the rest of the stage is the v1 one;
  - bottom stage: its central tube; the hub bore that centres the filter is closed, otherwise water falling in the
    centre would pass through it without going through the filter;
  - cover: its 3 drilled ears (the upper bracket holds the tower).
- 16/11/2026 · bottom stage: outer collar added (it sits in the lower bracket); the rest is the v1 one, its male
  bayonet, which went into the tank cover, now goes into the outlet base.
- 16/11/2026 · added: outlet base, dripper ring, lower bracket, upper bracket (New parts).
  Underside of the outlet base at y = 186.8, of the bottom stage at y = 282.9, top of the cover at y = 1,631.5.

## New parts

All of them clip on through the stage bayonets (6 lugs, a quarter turn of 29°), except the brackets, which are
screwed.
Batten: Douglas fir 45 × 70, vertical, 70 face towards the tower, 200 mm from the axis (150 at first, moved 50 further
away at the author's request), on the −Z side: 102 mm free between the rotating net pots (r 97.8) and the batten.
The tower turns freely in the rings of the two brackets, to bring the pockets on the batten side to the front.

```
part (tour.scad)  qty  part
down               1   v1 bottom stage + collar: Ø 146, 45° conical underside (printable upright, without
                       support), 3 mm straight edge. CARRIES THE TOWER, sits in the lower bracket; the tower turns on it.
embase             1   outlet base, clipped under the bottom stage (female bayonet, the one on top of the stages),
                       carrying no load: 45° funnel, male end Ø 50 × 50, wall 3, 15° lead-in chamfer, like a pipe end.
                       The drain pipe (PVC / PP HT DN50) slides onto it by its socket, which carries the seal;
                       the outlet base turns with the tower in this seal. Printed upright, male end on the print bed,
                       without support.
patte_bas          1   lower bracket: ring Ø 164 around the bottom stage, 45° conical seat for the collar (clearance
                       0.3), bore Ø 131.2 for the outlet base; plate 12 thick, flared out to the tangents of the ring,
                       skirt 6 × 25 under its edge; mounting plate 60 × 90 × 8, 3 screws under the skirt, 2 stiffeners
                       6 × 78 from the mounting plate (its full height) to the skirt, 40 high at their end (15 below
                       the skirt, 11.9 radial clearance to what turns). Bending (mesh sections, batten at 200):
                       2.5 MPa at most for a 27.5 kg tower (11 stages), 1.8 for 20 kg (8 stages). Reinforced on
                       19/11/2026 for 11-stage towers (stiffeners of 70, 25 at the end: 3.2 MPa at 20 kg, 4.4 at 27.5,
                       in the arm just after the skirt; the earlier note said 3.0, measured at 100 from the axis
                       only). The first version (straight arm of 60, no skirt) went up to 12.5 MPa at the ring / arm
                       junction and 6.8 on the sides of the ring, too much for plastic under permanent load (creep).
                       Printed with the top of the plate down (mounting plate, skirt and stiffeners pointing up).
couronne           1   dripper ring, on the last stage: male bayonet underneath, female on top (cover), 6 clips for
                       the Gardena "4.6 mm" micro-tube at r 39, plumb above the pockets (Ø 6.1 for a tube estimated at
                       6.3, opening of 5 towards the axis in a flat face, 1 mm of material on each side, outer Ø 10),
                       cantilevered at 45° or more from the wall; 2 passages Ø 7; outside, a smooth cylinder
                       Ø 130 × 45. Printed upright.
patte_haut         1   upper bracket, holds the top without carrying it: closed ring Ø 131 × 12 around the dripper
                       ring (0.5 radial clearance, lead-in chamfer), which slides and turns in it; mounting plate
                       60 × 114 × 8 BELOW the ring, 2 screws behind stage 8 (at 44 and 72 below the ring),
                       2 stiffeners pointing down, like the lower bracket (flipped on 16/11/2026, author's request).
                       Printed with the top of the ring down.
cover              1   v1 cover without its ears, wall raised by 34: Ø 130 × 51 overall above the dripper ring
                       (17 on v1, × 3), wall 1.5. Room to connect the 6 micro-tubes to each other: 56 mm free between
                       the tube ends (5 above the clips) and the underside of the cover, Ø 127. Clips onto the dripper
                       ring as it did onto the former top stage. Printed top down.
```

Checks (16/11/2026): the intersection of each neighbouring pair is zero, except 0.093 mm³ per bayonet, exactly the
overlap between two original stages (STEP geometry). Drippers: no contact with the dripper ring, the last stage or the
cover; clip supports 1 mm below the cover lugs; micro-tube squeezed by 0.1 on the radius in its clip, nothing else.
Complete tower in rotation: smallest radial clearance between the brackets and everything that turns (stages,
pockets, net pots, cover) 0.37 mm in the conical seat, 0.49 in the upper ring; nothing else comes close (below the
rings, the brackets are at least 140 mm from the axis). Thickness (`epaisseur.py`, at least 1 mm, no sharp edge): OK on
the outlet base, bottom stage, dripper ring, cover and both brackets.

## Flow: why 6 drippers (`outils/flux.sh`, 16/11/2026)

As the pockets alternate from one stage to the next, the water leaving a net pot skips the next stage and falls onto
the cube of stage n − 2: two separate cascades, stages 8 → 6 → 4 → 2 and 7 → 5 → 3 → 1. Three drippers, one per
pocket of the last stage, would leave the odd stages dry. The v1 top stage, for that matter, had 6 holes (r 50,
every 60°).

Drippers aligned on the cubes (16/11/2026): every 60°, plumb above the pockets, 3 above the cubes of stage 8, 3
between its pockets, above those of stage 7. Zone where the drop falls STRAIGHT onto the cube, without sliding
(measured on a grid with a 2 mm step, stages 8 and 7 identical): on the pocket axis from r 23.5 to 42, ± 12 mm to the
side between r 31 and 42; from r 42 to 62, the drop only reaches the cube by sliding over the pocket. The first
drippers (r 46, offset by 10°) were in this sliding zone. The drop leaves from the tip of the bevel, facing outwards,
2.5 mm from the dripper axis: clip at r 39 (r 31 at first, moved out by 8 mm at the author's request), drop at
r 41.5, at the edge of the zone. Free fall of 62 mm to the cube of stage 8, of 210 mm to that of stage 7; tip 10.9 mm
below the top of the last stage. Tolerance r ± 4 and ± 10°: 15 / 15 trials on the right cube, for each of the 6
(beyond r 42, by sliding over the pocket). All 6 work whatever the orientation of the stages, and the bevel can turn
in the clip: its tip describes a 2.5 mm circle, from r 36.5 to 41.5, always inside the zone.

Simulation: vertical fall, sliding on upward-facing faces; no water clinging under an overhang.

Rejected variant (16/11/2026, the author keeps the drippers): a cup with 6 holes under a single 8 L/h dripper. At
1.3 L/h per hole, holes of 1 to 1.2 mm (which clog) are needed to get 15 to 30 mm of water above them; at 2 mm, the
water leaves through the lowest hole. A cup only makes sense without a dripper, with the pump feeding it directly
(60 L/h: Ø 3).

## Assembly

1. Lower bracket screwed to the batten (3 countersunk stainless wood screws Ø 5, 5 × 40).
2. Filter in the bottom stage, outlet base locked underneath; the whole lowered into the bracket ring, outlet base
   first, until the collar rests on its seat. Pipe pushed from below onto the male end (leave a few mm under the
   funnel: the pipe must not carry the tower), held by its own clamps.
3. The 8 stages, every second one offset by 60° (pockets staggered).
4. Barbed inlet of each dripper pushed into its micro-tube up to the ribs; tube pressed into its clip, 14 mm of tube
   below the clip, so that the dripper disc passes under the clip support (2.5 mm clearance); the 6 tubes connected
   to each other above the clips (tees), within the height of the cover; supply through one of the passages, with
   enough slack for the tower to turn. Dripper ring locked onto the last stage.
5. Upper bracket put in place from above, ring around the dripper ring, pressed against the batten, screwed (2
   screws): its height sets itself. The screws are behind stage 8: RIGHT-ANGLE screwdriver or bit, passed in from the
   side, tower turned so that no pocket is behind (135 mm between the stage and the batten). Cover.
   For reference: top of the lower bracket plate 1,222.8 mm below the underside of the upper ring (middle of the
   clearance).

Removing the stages: cover and dripper ring taken off from the top, upper bracket unscrewed; the lower bracket stays.

## To buy

Rigid Ø 50 pipe with socket and seal (PVC or PP HT DN50); 6 Gardena end-of-line 2 L/h pressure-compensating drippers
(ref. 13302-20, box of 10: membrane, self-cleaning labyrinth; same flow everywhere without adjustment, dosing is done by
the pump cycles); 4.6 mm micro-tube and fittings (tees or manifold); upstream filter; 5 stainless countersunk wood
screws Ø 5 × 40; Douglas fir batten 45 × 70; right-angle screwdriver or bit (screws of the upper bracket).

⚠️ Gardena "4.6 mm" micro-tube: inside or outside diameter, Gardena does not say. The dripper inlet goes INSIDE it
(ring Ø 4.7 on the 13302, Ø 5.4 on the older 13307): the clip is drawn for 4.6 inside, 6.3 outside (estimated).
Measure before printing: the clips (Ø 6.1) and the passages (Ø 7) depend on it.

⚠️ Pressure-compensating drippers: they need pressure (range not published by Gardena; 0.5 to 4 bar for the older
13307 according to a retailer), i.e. a pump with a head of at least 7 or 8 m; a fountain pump is not enough.

## Interactive 3D view

https://precisetinkerer.com, same page as v1:
rotation, zoom, one checkbox per group of parts, longitudinal, transverse and horizontal sections, preset views
(`#goutteurs`, looking down into the dripper ring, cover hidden; `#plan`, the dripper ring from straight above, cover
hidden; `#haut`, `#pied`, `#face`, `#cote`, `#dessus`, `#dessous`), perspective or orthographic projection (no
vanishing lines: alignments and dimensions read to scale; orthographic by default, `,persp` in the address for
perspective, e.g. `#haut,persp`). Batten and drippers: for reference, not printed; Gardena 13302 dripper taken from the
side view of the Gardena data sheet, dimensioned 29 × 21 × 19 (barbed inlet, star ribs, Ø 19 disc with two tabs,
collar, thread shown as 3 rings, bevelled nozzle): to be measured on receipt. Republished at the same address after
each change: `borne sh outils/vue3d.sh`. Meshes lightened for the phone; they are not print files.

## Files

```
tour.scad          source of the printed parts (stage, down, mesh, plug, embase, patte_bas, couronne, patte_haut,
                   cover) and of the assembly (part "assemblage", "<part>", "vue3d"…)
ref/*.3mf          purchased parts, frozen: net pot, substrate
vue3d.html         3D view page; outils/vue3d.sh, vue3d.py: rendering, vue.json
outils/flux.sh     water flow from the drippers (outils/flux.py): where each drop falls, cascade, tolerance
solidcraft/        SolidCraft rebuild of the parts, purchased parts and assembly (see SolidCraft rebuild)
```

## Printing

Nothing exported or sliced: 3MF and slicing on request (`impression-3d` skill). Outdoors: ASA.

## SolidCraft rebuild (18-19/11/2026, requested by the author)

The v2 parts remade in SolidCraft 0.44.1 (solidcraft-cli), one .sc design per part, plus the purchased
parts and an assembly. Same own frames and same dimensions as `tour.scad`, which `solidcraft/param.py` reads directly
(variables and functions). Sketches at 0 degrees of freedom (checked at build time). `tour.scad` remains the reference
source. Tooling taken from the SolidCraft rebuild of the Trommel (`sc.py`, `construire.py`).
Tracked: `solidcraft/*.py`, `*.sh`, `pieces/`, `outils/`. Untracked: `solidcraft/sc/` (command scripts as .json,
results, .sc, .step) and `travail/solidcraft/` (check meshes, OpenSCAD references, fidelity, view).

```
  solidcraft/pieces/<p>.py    one part per file; pattes.py shared by both brackets; commun.py: revolutions,
                              sectors, bayonets; chaines.py: centre curves of the stage fillets, translated
                              from tour.scad (same lengths, points within 5e-5, checked on 18/11/2026);
                              achats.py: net pot and substrate taken from the v1 STEP, batten, Ø 50 pipe, 5 × 40 screws
  solidcraft/construire.py    python3 solidcraft/construire.py [part…]     (no argument: everything; under borne, 8G)
  solidcraft/assemblage.py    python3 solidcraft/assemblage.py [--controle]  (--controle: tower rotated, intersections)
  solidcraft/outils/references.sh, fidelite.sh   OpenSCAD reference renders, then mesh comparison
  solidcraft/vue3d.sh         3D view: https://precisetinkerer.com
                              (the usual vue3d.html, meshes exported by SolidCraft in standard quality)
```

Durations: stage 30 s (without the webs, see below; 36 min and 5 GB with them), assembly 70 s, parts taken from
the STEP \~2.5 min (the whole STEP is read again), the rest < 3 min.

**Stage without webs** (23/11/2026, requested by the author: the parts should open fast, simplifying is acceptable):
`CONGES = False` in `pieces/stage.py`; the rolling-ball fillets of the pocket, the roof and the tray are sharp edges.
`stage.sc`: 3.4 MB, 252 faces, built in 29 s, linked as is by the assembly (`assembly.sc`: 21.8 → 2.4 MB);
volume 106,650.69 mm3 (+0.9 %: material in the re-entrant corners without fillets). The webs stay in the code,
described below (`CONGES = True`: 119 MB, 36 min, opening takes minutes). Thickness (`epaisseur.py`): OK, nothing
under 1 mm, no sharp edge.

Stage fillets: where `tour.scad` rolls balls (`boule_roulante`), the rebuild does the same; native fillets
(`solid.fillet`) fail at the corners where four faces meet ("Fillet Corner Error", "the fillet is larger than the
faces beside its edges allow") as soon as the R10 fillet of the roof against the stage is added. Native only: R2 of the
front face and R0.5 of the back of the tray, applied to the boss alone, before any join.

Rolling-ball fillet (`toile()`, `pieces/stage.py`): one pentagon per slice of the `tour.scad` chain (contacts, then
beyond the edge), lofted in batches of 50, minus a pipe (`solid.pipe`) along a spline through the centres. 10 webs:
R10 and R11.5 pocket / stage, R10 and R8.5 roof / stage, R2 and r3.5 roof / tray, R2 and R0.5 along the tray (both
sides). Deliberate deviations from OpenSCAD, each one for a SMLib failure:

- ball of r − 0.01 (r + 0.02 for the webs along the tray), contacts 0.04 beyond the pipe: at exactly r, or when two
  balls rolling on each other add up to 12, surfaces become tangent or coincident ("no radial edge use classifies
  the face's edge use", "Face has Coincident Edges", "Bad Loop Orient"); a step of a few hundredths at the joint;
- slices of less than 10° between the two faces left out (chain ends where they become tangent: less than
  0.008 mm of material);
- spline of the centres resampled at a regular step (0.5, 400 intervals at most): through the centres themselves,
  very unevenly spaced, the control net of the pipe folds back ("Control Net doubles back");
- curve of the roof fillet (`sp_TB`) taken in path order: `tour.scad` has its two arms reversed, two jumps of 32 mm
  that `boule_roulante` steps over without harm (stage rendered with the corrected order: 0.03 mm deviation at most).

With the webs, the stage weighs 119 MB as a .sc (11,000 commands), too much for `component.insert_design` ("document
too large"): the assembly and the view then link `sc/stage_corps.sc`, made from its STEP (exact shapes, no history,
18.7 MB; `assemblage.py` does this by itself above 50 MB).

Fidelity to `tour.scad` (SolidCraft "fine" or "finest" mesh against the OpenSCAD render, `outils/fidelite.py` of v1;
max deviation in both directions, tolerance 0.05):

| Part       | Volume (mm3) | Volume deviation | Max deviation | Note                                                                 |
|------------|--------------|------------------|---------------|----------------------------------------------------------------------|
| stage      | 106,645      | +0.904 %         | 1.629         | without webs (23/11): roof / stage corners sharp; with: +0.007 %, 0.039 |
| down       | 95,177       | +0.002 %         | 0.011         |                                                                      |
| mesh       | 237,123      | +0.003 %         | 0.002         |                                                                      |
| plug       | 11,526       | +0.002 %         | 0.001         |                                                                      |
| embase     | 75,682       | +0.002 %         | 0.003         |                                                                      |
| couronne   | 68,661       | +0.007 %         | 0.011         |                                                                      |
| cover      | 55,089       | +0.002 %         | 0.011         |                                                                      |
| patte_bas  | 422,221      | +0.003 %         | 0.013         | reinforced on 19/11/2026                                             |
| patte_haut | 244,904      | +0.001 %         | 0.014         |                                                                      |
| goutteur   | 2,742        | −0.006 %         | 0.093         | OpenSCAD facets at the end of the inlet                              |
| panier     | 18,611       | +0.109 %         | 0.025         | shapes from the STEP, against ref/panier.3mf                         |
| substrat   | 63,895       | 0.000 %          | 0.004         | same                                                                 |
| latte      | 4,960,620    | 0.000 %          | 0.000         |                                                                      |
| tuyau      | 102,363      | +0.020 %         | 0.003         |                                                                      |

5 × 40 screws: schematic (90° countersunk head, Ø 10), no reference.

Assembly (`sc/assembly.sc`): 77 occurrences, 131 bodies, 74 joints, no conflict and no floating part. Grounded:
batten, both brackets, 5 screws; the tower (bottom stage and everything it carries) turns on the lower bracket,
revolute joint `Pivot_Tour`, the rest is rigidly joined to it. Check (`--controle`, 15 min, 19/11/2026; redone on
23/11/2026 with the stage without webs: 3 min, identical results, no pair with the stage):

- tower rotated by 60°: 117 bodies moved; not moved: batten, brackets, screws, and the tower parts that are bodies of
  revolution or have 60° symmetry (bottom stage, filter, outlet base, pipe, dripper ring, cover: bounding box
  unchanged);
- pairwise intersections on exact shapes (159 pairs): the same as in `tour.scad`, volumes recomputed by OpenSCAD
  identically, nothing else:

  | Pair                              | mm³          | Reason                                                                                                     |
  |-----------------------------------|--------------|------------------------------------------------------------------------------------------------------------|
  | bottom stage / filter             | 5,352        | Ø 125 foam wedged in: stage wall r 59.9 to 62.5, hub r 13 in the r 11.5 hole (v1 dimensions and position) |
  | filter / outlet base              | 149          | edge of the outlet base 2 mm into the foam                                                                 |
  | batten / screw (×5)               | 593          | screw in the wood, no pilot hole modelled                                                                  |
  | dripper ring / micro-tube (×6)    | 16.4         | micro-tube squeezed by 0.1 on the radius in its clip                                                       |
  | dripper / micro-tube (×6)         | 0.07         | inlet in the micro-tube                                                                                    |
  | net pot / substrate (×24)         | 2 × 2.6      | purchased parts from the v1 STEP (OpenSCAD: 5.2)                                                           |
  | bodies of the same net pot (×24)  | 28.8         | the STEP net pot is made of 3 bodies that overlap                                                          |
  | net pot / plug (stage 2)          | not checked  | SMLib ("no radial edge use…"); OpenSCAD: 8,398, both occupy the same pocket, as in `tour.scad`             |

  Bayonets (stage / stage, stage / dripper ring): no overlap on exact shapes, against 0.093 mm³ per bayonet on the
  OpenSCAD meshes.

Thickness (`epaisseur.py`, at least 1 mm, no sharp edge) on the SolidCraft meshes: OK on the 10 printed parts (stage
and dripper ring on their "standard" mesh: in "fine", the dripper ring goes over 4 GB); dripper ring: 13 hard edges
without consequence.

Simplified drippers (19/11/2026, requested by the author): thread as 3 rings at the thread pitch (revolution) instead
of the helix, in `tour.scad` (`gt_anneaux`) as in the rebuild. The helix weighed 385,000 facets in the SolidCraft 3D
view (20.7 MB; "standard" is the coarsest quality of solidcraft-cli): 59,600 now, 3 MB.

## 9- and 11-stage variants (19/11/2026, requested by the author)

Same tower, same parts, more stages: only `n_etages` changes (8 in `tour.scad`), through `ETAGES=<n>` in the
environment of all the scripts (OpenSCAD: `-D n_etages=<n>`; SolidCraft: `param.py`, only the batten rebuilt in
`sc/etages_<n>/`). Growing with the number of stages: dripper ring, drippers, upper bracket, cover, batten. Every
second stage stays turned by 180°: with an odd number, the last stage is not turned, with no effect (6-lug bayonet,
drippers every 60°).

```
  ETAGES=11 borne sh outils/vue3d.sh ; ETAGES=11 borne sh outils/flux.sh
  ETAGES=11 python3 solidcraft/construire.py achats ; ETAGES=11 python3 solidcraft/assemblage.py --controle ;
  ETAGES=11 sh solidcraft/vue3d.sh
```

| Stages                                                                 | 8          | 9          | 11         |
|------------------------------------------------------------------------|------------|------------|------------|
| Pockets (one closed by the plug, stage 2)                              | 24         | 27         | 33         |
| Tower, bottom of the outlet base → top of the cover                    | 1,444.7    | 1,592.8    | 1,889.0    |
| Batten (150 below the lower bracket, 100 above the upper ring)         | 1,574.8    | 1,722.9    | 2,019.1    |
| Plate of the lower bracket → upper ring                                | 1,222.8    | 1,370.9    | 1,667.1    |
| Load on the lower bracket (if it follows the number of stages)         | 20 kg      | \~22.5 kg  | \~27.5 kg  |
| Bending of the reinforced lower bracket (sections)                     | 1.8 MPa    | 2.0 MPa    | 2.5 MPa    |
| Dripper cascades (3 drippers each)                                     | 8→2, 7→1   | 9→1, 8→2   | 11→1, 10→2 |

Lower bracket reinforced for 11 stages (19/11/2026, see New parts): 2.5 MPa at most, below the 3.0 of the first
8-stage version (4.4 without reinforcement).

⚠️ Tunnel v2 (`../tunnel-v2/LISEZMOI.txt`, tower raised by 30): upper bracket up to 1,593.4 (8), 1,741.5 (9) or
2,037.7 (11); wall posts at 1,685: 9 stages do not fit; middle posts at 2,212: 11 fit.

Flow (`outils/flux.sh`): each dripper reaches its cube, 15 / 15 within the tolerance (radius ± 4, ± 10°), with 9 as
with 11; all stages watered.

SolidCraft check (`assemblage.py --controle`, 19/11/2026): 9 stages, 84 occurrences, 144 bodies; 11 stages, 98 and
170; no conflict; tower rotated by 60° correct; intersections: exactly those of 8 stages (SolidCraft rebuild), plus
those of the added net pots, nothing else (dripper ring on an unturned last stage: free).

3D views: https://precisetinkerer.com
