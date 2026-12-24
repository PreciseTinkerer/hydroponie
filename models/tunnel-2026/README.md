# Tunnel — bucket growing tunnel of the hydroponic installation · v1 (2026-11-15)

Timber frame of 2000 × 1264, 2282 high, bent wire mesh, 10 bucket shelves, 2 Ø 50 collectors to a sump

Parametric source: `tunnel.scad` (OpenSCAD). Original reference: `ref/Tunnel_v1.0.STEP`, the original assembly of the
author exported on 14/11/2026. KEPT in the
folder: it is the one `outils/extraire.py` reads.
The bucket, absent from the assembly, comes from `ref/dutch_bucket.STEP`: the original part "dutch bucket" of the
author (bucket Bato 30 × 25 of 12 L, Mapitot), exported on 15/11/2026. KEPT as well (read by `outils/extraire.py`).
v1 = FAITHFUL rebuild: all the drawn parts are redone in OpenSCAD, dimension by dimension, and checked against the
STEP (see *Fidelity*). Differences: the 10 equipped shelves (bucket, lid, insert) and the insert put back into the neck
of the lid (see *Intended differences*). The v1 is the starting point for changes.

## Interactive 3D view

https://precisetinkerer.com — rotation, zoom, one checkbox per part (the
two halves of the lid separately), lengthwise, crosswise and horizontal sections with the cut surfaces filled, preset
views. `#bucket` or `#puisard` at the end of the address: the page opens on that view.
Republished at the same address after each change: `sh outils/vue3d.sh` (render, `vue.json`, publication).
`travail/vue3d/vue3d_autonome.html`: the same page, everything embedded, opens without a server.

## Parts

```
part (tunnel.scad)   qty  piece
ossature              1   timber of 70 × 35: 4 posts of 1685 half-lapped at the top, 2 top rails (y 1615 to
                          1685) and 2 bottom rails (y 155 to 225, fitted on the outside, up to z ±632) of 2000, 2 bottom
                          cross-members on the ground, ridge beam at 2282, 4 rafters (x ±600 to ±635); 10 shelves of
                          145 × 18 (5 per side, x −800 to 800 at a pitch of 400, z ±475 to ±765) edged with 20 cleats.
                          45 timbers
grillage              1   wire Ø 2 at a pitch of 50, 206 wires: 2 sides of 2000 × 1000 (y 623 to 1623, 41 vertical at
                          z ±600, 21 horizontal), 41 hoops (straight legs of 57.5 then half-circle R 600: 1000 of wire
                          from the foot to the ridge) and 41 longitudinal wires on the roof. Longitudinal wires 1.95
                          inwards: 0.05 of overlap at the crossings
collecteur            2   tube Ø 50 × 1.5 × 2000 resting on the shelves (z ±502), offset by 50 towards the sump; one
                          hole Ø 20 on top under each bucket (x −850 to 750)
couvercle            20   bucket lid 249.5 × 300 in two IDENTICAL halves, the second turned by 180° about
                          Y (part "couvercle_b"): plate of 2, chamfered rim 2.5 × 45°, skirt of 2.5, 2 clips with a
                          catch, neck Ø 52 of the cup (bore Ø 48, seat Ø 44), joint: hollow split bead R 3.995 on the
                          +X side, groove R 4.005 on the −X side (clearance 0.005), V notches
goutteur              1   ring dripper Ø 118: hollow channel R 51 to 59 (wall 1.5), open over ±29° on the +X side,
                          rounded ends, 10 holes Ø 1.2 on the crest (none in the opening), 2 openwork arms of 242 in
                          total, barbed fitting Ø 5 / 6 drilled Ø 3.4, fillet R2 against the ring
insert               10   cup insert Ø 48 × 19 (foam), edges R 0.5, 4 slits of 0.25 in a star; in the neck of the
                          lid
seau                 10   bucket Bato 30 × 25 (12 L): truncated pyramid with a 4° draft, 250 × 300 at the rim, 230
                          high, walls of 3, corners R 10 outside and R 7 inside (inclined axes, parallel to the edges);
                          bottom raised by 50 from z 100 (passage of the collector). No drain hole in the STEP
Purchased, frozen (ref/*.3mf, taken from the STEP at a chord deviation of 0.2, not modifiable):
  tub_30l             sump: Utz Rako tub 40 × 30 × 32.5 cm (30 L)
  tub_10l             Utz Rako tub 40 × 30 × 12 cm (10 L), placed on the sump, with tub_10l_lid
  elbow_ht50          HT-50 87° elbow with its lip seal (4)
  tube_ht50_300       HT-50 tube "300" with its seal (2)
  tube_ht50_150       HT-50 tube "150" with its seal (2)
```

Coordinate system of the assembly (that of the STEP): X along the tunnel (+X on the sump side), Y up (ground at y 0),
Z across; origin on the ground, in the middle of the tunnel. Frame and mesh are drawn in this coordinate system;
collector, lid, dripper, insert and bucket in their own (that of the original part), placed by the `pl_*` at the head
of the source.
Bucket (`pl_seau`: 800, 473, 627): rim at y 473, under the rim of the lid (y 463 + 10), bottom on the shelf (y 243);
turned by 180° about Y, raised bottom towards the aisle: it straddles the collector (z 477 to 527, top at y 293), which
fits into it exactly. Placement deduced, since the bucket is not in the assembly: the four bearing points fall right.
Stations (`postes`, `aux_postes`): bucket, lid and insert copied from the station of the STEP (x 800, z 627) onto the 10
shelves, x −800 to 800 at a pitch of 400, z ±627. On the −Z side, the set is turned by 180° about the axis of the
bucket: the raised bottom stays on the collector side (z −527). The dripper, for its part, is only at the station of the
STEP.

Fillet R2 of the dripper fitting: The original drawing made it with free-form surfaces (BSpline); `tunnel.scad` builds it
exactly, as a rolling ball: centre 4.5 from the axis of the fitting and 2 from the wall R 59. Above the wall
(y > 3.0015, where the 35° flank begins), the ball bears on the edge and not on the flank, as in the STEP
(it cuts into the flank by 0.05). Difference with the STEP: 0.0135.
Dripper TIGHT in the bucket, INTENDED (15/11/2026): the lid wedges it. Its 2 tabs (121 from the axis, from
y 452.5 to 462.5) enter the wall by 0.44 at most, which narrows by 0.07 per mm (4° draft): 7.5 mm3.
Free, it would stop 6.3 higher, where it hits the lid (1,100 mm3): with the lid in place, it is forced into the
draft. Do not "correct" this interference.
Joint of the lid: SOLID bead inside the neck (R 26), split elsewhere; beyond the skirt, stopped at the rim
(y ≥ 10) and cut by the chamfer (plane x + y = 138.25).

## Intended differences with the original drawing

- 10 EQUIPPED SHELVES (15/11/2026): the STEP only equips the shelf x 800, z 627 (lid and dripper,
  without bucket). Bucket, lid and insert are placed on all 10 (see Stations above); dripper only at the station of the
  STEP.
- INSERT IN THE NECK OF THE LID (15/11/2026): the STEP places it at (−802, 476.2, 718.55), above the
  shelf x −800, outside any lid. Put back into the neck (axis x 800, z 627), same orientation, resting by its R 0.5
  rounding on the 45° chamfer of the lower lip (Ø 44 → Ø 48): centre at y 470.707, from 461.2 to 480.2. It sticks out
  of the top of the lid (y 479) by 1.2. The upper lip Ø 47 squeezes the Ø 48 foam by 0.5 on the radius and holds it
  (see *Interferences*). Position calculated in the source (`pl_insert`) from the dimensions of the neck.

## ⚠️ Defects of the original model, kept as they are

- MESH IN THE RIDGE BEAM: the ridge wire (y 2279.57 to 2281.57) is buried in the ridge beam (y 2212 to 2282) over
  its whole length, and the 41 hoops cut into it by 0.48 from above: 7,262 mm3 of interference. The roof (R 600 to
  the axis of the wires, centred at y 1682.52) is 2.5 too low. To correct: lower the ridge beam by 2.5, or raise the roof.
- SUMP NOT DRILLED: the 2 HT-50 return tubes go through the +X wall of the 30 L tub (x 917 to 920, 1,899 mm3).
  Two holes Ø 50 to drill, centred at y 245 and z ±65 (the tubes come in at an angle).
- BUCKET MISSING: the assembly has no bucket; it is taken from `ref/dutch_bucket.STEP` (see above).

## Fidelity — `outils/fidelite.sh` (15/11/2026)

Each rendered part (frame in the coordinate system of the assembly, the others in their own), compared with the mesh of
the STEP (chord deviation 0.01): volume, then exact point / triangle distance from each vertex AND from the centre of
each triangle to the surface of the other mesh, in both directions. Tolerance 0.05; what remains comes from the
tessellation on both sides. Frame: reference merged by FreeCAD (without the contact faces between timbers, like the
union of OpenSCAD).

```
  part          volume (diff.)   max diff.   points > 0.05
  ossature      +0.000 %         0.0000      0
  collecteur    +0.005 %         0.0039      0
  couvercle     +0.001 %         0.0103      0
  couvercle_b   +0.001 %         0.0103      0
  goutteur      +0.000 %         0.0135      0
  insert        +0.001 %         0.0105      0
  seau          −0.002 %         0.0008      0       (reference: ref/dutch_bucket.STEP)
```

Mesh (`outils/fidelite_grillage.py`, 3.8 million facets: too many for the mesh check): each wire
of OpenSCAD matched to the solid of the STEP with the nearest box, then compared: exact bounding box, volume, radius,
and for the hoops the centre and radii of the torus.

```
  206 wires matched one to one, no solid left alone; max differences: box 0.0049, volume 0.00022 %, radius 0.0000,
  tori 0.0022; out of tolerance: 0
```

Placements: box of each placed part (collectors, lid of the station x 800 z 627, dripper, sump, HT-50
return) identical to that of the STEP within 0.01. The insert was moved on purpose, the other 9 stations added (see
*Intended differences*).
Detail: `travail/fidelite.txt` (not versioned, redone by `outils/fidelite.sh`).

## Interferences — `outils/interferences.sh` (15/11/2026, pairwise intersections in the assembly, Manifold, $fs 0.2)

```
  frame / mesh                 7,262 mm3: the mesh in the ridge beam (defect of the STEP, see above)
  sump / HT-50 return          1,899 mm3: the tubes through the wall of the 30 L tub (holes to drill)
  collectors / HT-50 return    6 mm3: collector fitted into the elbow up to the seal (x 1050), facets of the elbow
                               model (chord deviation 0.2), not a press fit
  frame / sump                 0 (contact: the tub against the bottom cross-member, x 930)
  bucket / dripper             7.5 mm3 (station x 800, z 627): the tabs of the dripper in the wall, intended tight fit
                               (see above)
  bucket / lids                0 (contact on the 10 stations: the rim of the lid on the rim of the bucket, y 473)
  bucket / collectors, frame   0 (contact: the collector under the raised bottom, the bottom on the shelf)
  bucket / insert, mesh, sump, HT-50 return: empty
  lid A / B                    empty (clearance of 0.005 at the joint)
  lids / dripper               empty
  insert / lids                373.6 + 372.4 mm3 (10 stations, 37.4 + 37.2 each): the upper lip Ø 47 squeezes the
                               Ø 48 foam by 0.5 on the radius (y 476.5 to 478), that is exactly the ring of the lip:
                               the foam is held
  frame, mesh / collectors, HT-50 return, lids, dripper, insert; insert / dripper;
  collectors / sump: empty
```

## Tools

OpenSCAD development build: `openscad --backend=manifold`: all parts,
mesh included, in a few seconds. FreeCAD 1.0 (freecadcmd) to read the STEP.

```
  outils/extraire.py          STEP → travail/loc/<part>.stl (fidelity references, bucket included: ref/dutch_bucket.STEP)
                              and ref/*.3mf (purchased parts)
                              freecadcmd -c "exec(open('outils/extraire.py').read())"     (from this folder)
  outils/inventaire.py        inventory of the STEP: tree, placements, boxes
  outils/solides.py           all the solids: box, volume, centre of gravity, face types (travail/solides.json)
  outils/analyse.py           faces of a part grouped by type and position (reading the dimensions)
  outils/faces.py             one line per face, exact parameters (planes, cylinders, cones, tori, poles of the BSplines)
  outils/coupes.py            outlines of a part in x, y or z planes (lines, circles with centre and radius)
  outils/fidelite.sh          render + outils/fidelite.py for each part, outils/fidelite_grillage.py for the mesh:
                              sh outils/fidelite.sh [part…]
  outils/interferences.sh     pairwise intersections: sh outils/interferences.sh ["a/b" …]
  outils/vue3d.sh             lightened meshes + vue.json + publication of the 3D view (shared functions of
                              ../tools/vue3d.sh and vue3d.py: base64, standalone page)
```

`travail/` is not versioned (meshes, logs, trials).

No 3MF for printing yet (lid, dripper, insert; the bucket is bought): export and slicing on the author's go-ahead
(skill impression-3d).
