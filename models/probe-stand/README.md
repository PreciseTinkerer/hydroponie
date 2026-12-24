# Winter storage probe tubes — Atlas Scientific probes EC K 1.0, pH, DO, PT-1000 · v12 (printed on 14/11/2026; changes of 07/12/2026 not printed)

The probe stays clamped in its Atlas fitting, the “Probe Pipe Fitting 1/2"” (three
units: internal O-ring on the probe, stainless steel compression ring, nut). pH and DO, to be kept in a
liquid: unscrew the fitting from the PVC tee and screw it back in, Teflon tape on the thread, into its tapped probe tube;
the cavity is closed, the solution does not evaporate. EC and PT-1000, stored dry: the probe slides into a
tube without a thread, with or without its fitting.

Four probe tubes side by side on a base (the author: three probes this year, surely four next year:
the DO decided on 09/11/2026).

SOURCES, since 22/11/2026: `probe_tubes.sc`, `cable_back.sc`, `thread_test_ring.sc` (revision v12), edited by hand in
SolidCraft, assembled with the shared components (`../components/`: Atlas probes and fittings, magnets) in
`assembly.sc`. See FREEZE. Before: Python generators `solidcraft/` (19/11/2026; removed after the freeze, last state at
commit 84297f3), a faithful rebuild of `eprouvette_sondes.scad` (OpenSCAD), removed once the fidelity was measured (last
.scad: commit 503646d). See SOLIDCRAFT REBUILD.

INTERACTIVE 3D VIEW: https://precisetinkerer.com — republish after each change:

```
  sh outils/vue3d.sh
```

| Item               | Value                                                                           |
|--------------------|---------------------------------------------------------------------------------|
| Layout             | 4 in a row, 45 apart (15 mm between two fitting nuts, 30 wide)                   |
| Engraved names     | EC · pH · DO · Temp, from left to right seen from the front: order and names of the sockets of the measuring box, DO in slot 3 and RTD in slot 4 |
| Base               | 203 × 60 × 7, corners R10; 45° cone at the foot of each probe tube               |
| Fixing             | 2 holes Ø 3.4 (Ø 3 screw, length ≥ 10: 7 mm of base), one at each end, at ±93.5 from the central axis |
| Magnets            | 4 slots 19 × 9 × 4.6, at x = −86, −45, +45, +86, open at the back (face without the names): slot and clip of the scales (balance_tal220_ecran.scad), 0.6 mm below the magnet. Optional |
| Cable back         | separate part (part "dos"), 190 × 150 × 4 above the base (157 high when in place), 6 mm behind the collars; 2 tenons 8 × 3.6 × 4 in mortises of the base (0.15 radial clearance), behind EC and Temp (x ±67.5), away from the magnet slots; columns of cleats 48 apart (x ±24, ±72), the base keeps 45; held at the top by 2 keyhole clips (see FITTING THE CABLE BACK) |
| Reels              | at the back, per probe: 2 half-disc cleats of radius 18 (bend radius of the cable), 70 apart: ~250 mm per turn, 1 m in 4 turns; 20 mm long (4 turns of the PT-1000 cable, Ø 4.9), chamfered rim of 3. Name engraved in the middle of the loop |
| Plug cradle        | at the top of each column, U open at the top: square pocket plug + 1.5 (SMA: 10.7, 8 mm nut assumed; BNC of the PT-1000: 15.7), 2 × 20 edges on three sides, the plate forms the fourth; 3 mm bottom with a 5.5 slot from the centre to the back edge, 6.5 opening in the back edge: the cable (Ø 2.6 to 4.9) passes, the plug does not |
| Webs               | 1.5 mm, one per tube, from the back of the tube to the front face of the cable back (0.2 mm clearance), from the base to the top of the tube: the cable back rests on them. No more web between the tubes |
| Height             | 74.0 mm (for a protrusion of 43), body Ø 26, collar Ø 32                         |
| Walls              | body 4 mm, collar 4.9 at the root of the thread at the entry, bottom 3 mm        |
| Wet tubes          | pH, DO: tapped, cavity Ø 18 and solution (following rows)                        |
| Dry tubes          | EC, Temp: probe without fitting. Entry probe + 2 mm over 10 mm (the author: it stays straight): EC Ø 14, Temp Ø 8; chamfered, then 45° cone and Ø 16 bore down to the top of the base; 4 drain slots 3 × 5 flush with the bottom, at 45° to the web, opening onto the base. The probe rests on the bottom |
| Probes (datasheets)| EC K 1.0 Ø 12 × 145.5, cable Ø 2.6; pH Ø 12 × 150.6, cable Ø 2.8; DO Ø 16.5 × 105.3 (Ø 12 also dimensioned), cable Ø 2.6; PT-1000 stainless sheath Ø 6 × 30.8, cable Ø 4.9, BNC Ø 14.2. Datasheets read on 14/11/2026 (files.atlas-scientific.com: EC_K_1.0_probe, pH_probe, LG_DO_probe, PT-1000-probe) |
| Thread             | 1/2" NPT (ASME B1.20.1): 14 threads per inch (pitch 1.814), 60°, taper 1:16 on the diameter, right-hand, 20 mm long. Pitch diameter 19.772 at the entry (E1, hand-tight plane) |
| Clearance          | 0.5 mm radial in the model, of which ~0.3 lost in printing (comb of 14/11/2026: bare fitting screwed in ~14.5 mm by hand, locked firm); entry chamfered to Ø 23.8 |
| Fitting engagement | 20 mm at most (limited by the thread): ~14.5 by hand, bare fitting, less with Teflon tape; the fitting has 19.9 mm of thread. The tip keeps its 8 mm from the bottom even when screwed fully in |
| Cavity             | Ø 18 below the thread                                                           |
| Probe              | tip 8 mm from the bottom, 25 mm immersed                                        |
| Solution           | **5.6 mL to pour**, whatever the protrusion (tip always 8 mm from the bottom); 8.1 mL at most below the thread |

Atlas fitting "Probe Pipe Fitting" (datasheet V1.8, files.atlas-scientific.com/probe_pipe_fitting.pdf): “1/2" NPT”,
body and nut in polypropylene, compression ring in 302 stainless steel, Buna-N O-ring (12 × 17 × 2.5) that clamps on the
probe. No seal under the hex: sealing is done on the tapered thread, with Teflon tape. Dimensions of the drawing:
49 long (20.78 + 8 + 19.9: nut, hex, thread, assignment based on the author's photo), 30, 27.3, 12.86.

⚠️ PROTRUSION = length of probe BEYOND THE END OF THE THREAD of the fitting, TO BE MEASURED on each fitted probe. Default:
   43 mm, common to all four. Otherwise, loosen the fitting nut and slide the probe.

⚠️ Cable back: cleat radius 18 and not 25 (proposed first): cleats of 25 would overlap. Columns
   48 apart (07/12/2026): 6 mm between the rims of two neighbouring columns, for the Ø 5 cable of the PT-1000. Cables Ø 2.6 to 4.9 (datasheets); 8 mm SMA nut assumed.

⚠️ Tighten by hand, then 1 to 2 turns at most: polypropylene in printed plastic, a forced NPT splits the
   collar. Teflon tape: 3 or 4 turns, in the direction of the thread.

⚠️ DO (ENV-40-DOX, not yet ordered): 16.5 mm at most according to its datasheet. Cavity Ø 18 (0.75 radial clearance)
   and root of the thread Ø 17.3 (0.4): it fits, just. To be checked on the probe.

## Storage (Atlas Scientific)

| Probe       | In the probe tube                                                                      |
|-------------|----------------------------------------------------------------------------------------|
| pH          | WET: 5.6 mL of Atlas storage solution (the one from the original bottle, pH ~3–4). Datasheet: "pH probes must stay wet and cannot be allowed to dry out". Never demineralised or reverse-osmosis water |
| DO          | WET: 5.6 mL of Zero D.O. solution if possible, otherwise tap water. Datasheet LG_DO_probe: "When not in use, store the probe in its soaker bottle. Fill the soaker bottle with Zero D.O. solution if possible. If not, fill the soaker bottle with tap water." |
| EC K 1.0    | DRY (14/11/2026), rinsed with clean water, in its dry tube. The datasheet says nothing about storage; no electrolyte |
| Temp        | DRY, rinsed, in its dry tube. PT-1000 sealed                                            |

Datasheets read on 14/11/2026: files.atlas-scientific.com/pH_probe.pdf, LG_DO_probe.pdf, EC_K_1.0_probe.pdf.

⚠️ Keep from freezing: a frozen pH probe is lost. The cellar (13–28 °C) is suitable.

Back in service: recalibrate the pH (3 points).

## Printing

Upright, base on the bed: this is the frame of the source. No supports (60° thread, 45° chamfers, names
engraved on the top of the base, ceilings of the magnet slots bridged over 9.5 mm), no brim. ASA on the
CORE One L (asa preset: 4 perimeters, 8 passes in 4 mm of wall, practically solid). Before the first probe: fill with water, leave
24 h on a paper towel.

`stl/`: 3MF exported from the last .scad on 14/11/2026 (recent OpenSCAD, Manifold), same geometry as the SolidCraft parts
(deviation measured at most 0.007 mm on the cable back, 0.06 on the stand and the ring: facets of the threads of the 3MF, exported
in standard fineness; volumes within 0.07 %). `clearance_comb.3mf` (printed, clearance chosen) has no SolidCraft part.
New export only after a go-ahead (skill impression-3d), from `<part>.sc` → `stl/<part>_v12.3mf` (probe_tubes,
cable_back, thread_test_ring), in the frame of the part: probe tubes and ring upright, cable back in its place (hence the -R of its slicing).

```
  bash ../slicer/slice.sh stl/thread_test_ring.3mf -p asa -i l -o travail/bgcode/
  bash ../slicer/slice.sh stl/clearance_comb.3mf -p asa -i l -o travail/bgcode/
  bash ../slicer/slice.sh stl/probe_tubes.3mf -p asa -i l -o travail/bgcode/
  bash ../slicer/slice.sh stl/cable_back.3mf -p asa -i l -R 90,0,0 -o travail/bgcode/
  (cable back: flat on its front face, cleats and cradles facing up, tenons in the plane of the bed.
  orienter.sh does not know the L: "aucune pose exploitable" (no usable orientation), hence the -R given by hand, checked on the thumbnail)
```

⚠️ The probe tube stand needs ~30 min of slicing (dense mesh of the two threads): run it in the
background with a limit of at least 1 h 30, as the support check runs a second slicing.

## 3D view

`sh outils/vue3d.sh`: 3MF of the groups of `assembly.sc` (standard quality) and dimensions in `travail/vue3d/`, plus
`vue3d_autonome.html` (everything embedded). Online: https://precisetinkerer.com.
Probe tubes, Atlas fittings and probes (approximate ghosts), magnets, solution,
axial section by default, orthographic projection by default (#dessus, #face, #filet, #dessous in the address). Exact threads:
226,000 facets for the stand, 7.2 MB for the whole page.

## Freeze (22/11/2026)

- The three parts are the .sc produced one last time by the generators (`solidcraft/construire.py`), frozen as
  they are (`solidcraft/geler_eprouvettes.py`, removed with them; `../tools/solidcraft/geler.py`): anonymous dimensions d1…dN and fixed
  sketch planes, same bodies and same volumes (probe tubes 186,177.55 mm³, cable back 216,208.85, thread test ring 9,632.22 —
  "essai" of the generators, which became `thread_test_ring.sc`). Info sheet (Design properties): revision v12 (not printed),
  description, project.
- The purchased parts are the shared components, linked: 4 Atlas probes (`sensors/atlas-probe-ec-k1.0.sc`, `-ph-lab`, `-do-lab`,
  `-pt1000`), 2 Atlas fittings on the wet tubes (`hydraulics/atlas-probe-pipe-fitting-1-2npt.sc`), 4 magnets, at the
  reference frames of the generators (matrices in `assembly.sc`: 22 bodies, 571,927.34 mm³). Probes and fittings: the ghosts
  of the generators turned into components (approximate envelopes, same volumes and same bounding boxes, deviation 0).
- `context/solution.sc` (storage solution, pH and DO) and `context/cables.sc` (cable loops and plugs in
  their cradles): decoration, info sheet without revision. The thread test ring is not in the assembly.
- `vue.json`: dimensions shown by the 3D view (vue() of param.py) and, under "controles", the heights of the zones of
  `outils/controles.py` (top of the base, bottom of the thread, hex of the fittings, bottom of the cradles), fixed at the freeze.
- Modify a part: open it in SolidCraft, modify, save; then, from the repository,

  ```
    python3 mecanique/outils/solidcraft/liens.py maj        (cache removed from the linked parts, assembly.sc updated)
    python3 mecanique/outils/solidcraft/verifier.py mecanique/eprouvette-sondes
  ```

  then checks and 3D view. Revision to be raised (v13) only if a modified version is printed.
- ⚠️ A .sc is a zip: never open it on two computers at the same time.
- QUICK OPENING (23/11/2026, requested by the author): in `probe_tubes.sc`, the 4 engraved names (Nom_EC, Nom_pH,
  Nom_DO, Nom_Temp) are separate bodies at the end of the tree (one letter = one body), removed by a single cut,
  Noms_graves. Same shape (186,177.55 mm³); opening 48 s → 43 s (SolidCraft 0.46.2; the rest: the
  threads). One letter more or less: a body to add to or remove from the tools of Noms_graves. Direct
  editing (`../tools/solidcraft/editer_sc.py`).

## SolidCraft rebuild (19/11/2026)

History: the generators cited here (`solidcraft/`) have been removed since the freeze, last state at commit 84297f3.
Stand, cable back, thread test ring and ghosts redone in SolidCraft 0.44.1, method of the pump box: sketches at
exact coordinates, automatic constraints then exact dimensions (two passes), each sketch at 0 degrees of freedom, one
named operation per shape. Same parameters, same formulas as `eprouvette_sondes.scad` v12 (`solidcraft/param.py`). The
.scad and its 3D view (`outils/vue3d.sh`, `vue3d.py`) were REMOVED once the fidelity was measured (decision A of the migration,
18/11/2026): last .scad at commit 503646d. Not carried over: the comb (printed, clearance 0.5 chosen), the fine quality setting.

- THREAD: the void of the .scad is a male thread enlarged by the clearance (pitch radius E1/2 + clearance at the entry, 1/32 less per
  mm). A 1:16 cone enlarged by j on the radius is the same cone shifted by 32·j along the axis: this void is therefore EXACTLY
  a standard 1/2" NPT male thread (E0 at its end) whose end is 32·j + L1 = 24.13 mm below the top. Tool
  (commun.taraud): Ø 22.5 shaft threaded by solid.thread "1/2-14 NPT", cut below the bottom of the thread, rotated by
  PHASE = −14.5° to recover the phase of the .scad (measured on the thread test ring: 0.073 mm along the axis), removed from the
  stand. The .scad, for its part, also enlarged the height of the thread with the radius (scale of linear_extrude, +6 % over 21 mm,
  noted as negligible in the .scad): crests and roots up to 0.047 mm from the standard thread. That is the whole deviation.
  The twisted sweep of the .scad (linear_extrude twist + scale) is not possible: SolidCraft limits the twist to 4 turns and
  only holds fractions of a turn (surface too heavy from 360°).
- Engraved names: layout of a recent OpenSCAD (`gravure.py`, "recente" version: the one of the exports in `stl/`).
- ~1.5 min per thread (solid.thread): stand ~6.5 min, ring ~2.5 min, the rest in seconds.

Fidelity to the FINE OpenSCAD render (fin = 3, $fa = 1, $fs = 0.05, Manifold), distances in both directions (vertices and centres
of the triangles):

```
  probe tubes   0.047 mm   volume +4.9 mm³ (+0.003 %)   threads; elsewhere the overlaps e of the .scad (0.01)
  cable back    0.0025 mm  volume −2.6 mm³ (−0.001 %)
  test ring     0.049 mm   volume +0.0 mm³ (+0.000 %)   thread
  ghosts        ≤ 0.040 mm (fittings, probes, solution, cables: standard meshes; magnets exact)
```

## Checks

```
  borne python3 -I outils/controles.py      -> travail/controles_solidcraft.txt (~24 min: fine mesh of the threads)
```

Clearances and interferences (`../tools/jeux.py`, `../tools/solidcraft/controles_sc.py`) on `assembly.sc`, stand and cable back in
fine quality. Result of 22/11/2026, identical to that of the generators (19/11/2026), and again on 07/12/2026
after the columns at 48 and the clips (heads 0.3 from the plate, tabs 0.25 in their slot):

```
  contact  stand / cable back (cable back resting on the base), stand / magnets (in their slots), solution / stand (bottom)
  0.150    tenons of the cable back in the mortises of the base
  0.200    end of the webs against the cable back
  0.750    plugs in the cradles (more than 1 mm from their bottom)
  0.990    probes in the tubes (more than 1 mm from the bottom of the dry tubes)
  > 6 mm   cable back / fittings
  0.011 to 0.043: facets of coincident surfaces by construction (cleat r 18 and cable loop, probes in the
           fittings and in the solution), not interferences
  0.073    hex of the fittings in the top of the stand: approximate component (e_npt 19.973 > thread 19.9), already
           in the .scad
```

No stand / fittings pair: the fitting of the view is a smooth cone at the pitch diameter, it crosses the crests
of the thread by construction (0.6 mm).

## Tools

- `probe_tubes.sc`, `cable_back.sc`, `thread_test_ring.sc`: sources (SolidCraft), revision v12; `assembly.sc`: parts + shared
  components + `context/`; `vue.json`: dimensions of the view and of the check zones (fixed at the freeze).
- `borne python3 -I outils/controles.py`: clearances and interferences, see CHECKS.
- `sh outils/vue3d.sh`: 3MF of the view, vue.json, standalone page.

## Cables

The cable leaves from the top of the probe, goes over the cable back, winds in an oval loop around the two cleats of
its column (about 4 turns for 1 m), and the plug parks in the cradle at the top: it drops in and rests at the
bottom of its cradle, cable through the slot and the back opening.

## Fitting the cable back

The EC and Temp webs end in a 1.5 tab with a T head (5.5 wide, 2 thick, 45° chamfer finished by a 1 flat)
that passes behind the plate. In the cable back, at x ±67.5: slot of 2 (z 37.5 to 54.5) and window of 6.5 × 7
(z 41.5 to 48.5), as a keyhole.

1. Present the cable back 6 mm higher than its place, tenons above the mortises.
2. Push the cable back towards the base: the heads pass through the windows.
3. Lower the cable back by 6 mm: the tenons enter the mortises, the heads pass behind the narrow slot.

Removal: raise by 6 mm, pull backwards. The keyhole avoids the bottom cleat, which a slot
open from below would have met on the way down. Head 0.3 from the back face of the plate.

## Magnets

Push the magnet firmly into its slot, from the back, until it clicks: it passes the ramp of the clip (0.7 mm)
and no longer comes out (PERMANENT, as on the scales). Slot, clip, 0.6 mm skin and 17 mm distance between
the centre of the magnet and the face: those of the scales, validated on test_magnet. They only hold the stand
on steel (galvanised shelf of the tunnel, for example).

## History

- v1 (13/11/2026): one probe tube per probe (pH, EC, RTD), foot Ø 60, G1/2 thread for a “1/2"
  cable gland” (in fact the Atlas fitting, see v5).
- v2 (13/11/2026): four probe tubes on a common base, 45 apart, names EC · pH · DO · Temp.
- v3 (13/11/2026): a Ø 3 screw hole at each end (base lengthened from 195 to 203 for the screw head), webs of
  1.5 mm between the tubes for stiffness.
- v4 (13/11/2026): 4 magnet slots 19 × 9 × 4.6 with clip, taken from the scales, open at the back;
  base thickened from 4 to 7 mm to house them. Check: magnets, cavities and screw holes without intersection
  (`travail/controle_aimants.scad`).
- 13/11/2026: thread test ring sliced in ASA for the CORE One L (asa preset, 14 min, 5.3 g, no supports) and
  placed on its USB stick: bague_essai_filet_0.4n_0.2mm_ASA_COREONEL_14m.bgcode (G1/2 thread, clearance 0.35), printed.
- 14/11/2026: test by the author with the Atlas fitting, lots of Teflon tape: it only goes in partly, "it looks like it's
  tapered". Atlas datasheet V1.8: 1/2" NPT. The "AliExpress cable gland" of the first versions was this fitting.
- v5 (14/11/2026): tapered 1/2" NPT thread (60°, 1:16, E1 19.772, clearance 0.1), 20 mm; thread test ring over the whole
  length of the thread. Check on the mesh: slope 1/16, pitch diameter 19.35 at 10 mm depth (standard
  19.35). Height calculated from the protrusion of the probe beyond the fitting.
- v6 (14/11/2026): EC and PT-1000 stored dry: tubes without thread, Ø 16 bore, Ø 22.5 counterbore for
  the thread of the fitting, 4 drain slots flush with the bottom. pH and DO unchanged (NPT, solution).
- v7 (14/11/2026): cable back with reels (the author's choice among back plate, spools, tray and hooks), separate part with tenons;
  cleats of radius 18, SMA clamp. Checks: cable back / base in simple contact, mortises without contact with magnet
  slots and cavities, cable back without contact with the fittings.
- v8 (14/11/2026): dry tubes: entry Ø 14 (probe + 2 mm, the author's request) instead of the Ø 22.5 counterbore.
- v9 (14/11/2026): probe diameters checked in the Atlas datasheets (the author's question): the PT-1000 has a sheath
  of Ø 6, not Ø 12 → Temp entry Ø 8; cleats of the cable back at 20 mm for its Ø 4.9 cable. No more fitting on the probes
  stored dry in the 3D view.
- v10 (14/11/2026): webs moved: no longer between the tubes, but from each tube towards the cable back, 0.2 mm from
  its front face; the cable back stays separate, with tenons (the author's choice). Check: webs without contact with the cable back.
- v11 (14/11/2026): the flat fork of the connector becomes a U cradle, sized for each plug (the author:
  "raise the edges"); cable back raised from 136 to 150. Check: plugs resting on the bottom, without interference.
- 14/11/2026: v11 sliced in ASA for the CORE One L (asa preset, no brim, no supports), in `travail/bgcode/`:
  bague_essai_filet_0.4n_0.2mm_ASA_COREONEL_25m.bgcode (NPT, 9.1 g, automatic supports: +2.2 %),
  eprouvettes_0.4n_0.2mm_ASA_COREONEL_6h19m.bgcode (149.4 g, +0.5 %),
  dos_enrouleurs_0.4n_0.2mm_ASA_COREONEL_6h23m.bgcode (163.3 g, +0.8 %, -R 90,0,0). All three placed on the USB stick of the L, the ring last (on the screen).
- 14/11/2026: NPT thread test ring (clearance 0.1) printed: the bare Atlas fitting does not go in by one turn (≈ 11 mm expected),
  with 8 to 10 turns of Teflon tape barely more. Printed thread too tight by about 0.6 mm on the diameter (printed hole
  smaller than the model, underside of the 60° threads sagging). The sliced stand (same thread) is NOT to be
  printed. Comb of 3 rings, part "peigne", `stl/clearance_comb.3mf`: radial clearances 0.3 / 0.4 / 0.5, marked by
  1 / 2 / 3 notches, back side. Sliced (peigne_jeux_0.4n_0.2mm_ASA_COREONEL_1h13m.bgcode, 26.9 g, no supports;
  support check not finished, each ring has the geometry of the thread test ring: +2.2 %) and placed on the L.
  Keep the one where the bare fitting goes in by about 6 turns by hand.
- v12 (14/11/2026): comb printed, ring with 3 notches (clearance 0.5) screwed in ~14.5 mm by hand, bare fitting, locked
  firm: clearance 0.5 chosen for the stand. Maximum engagement raised to 20 mm: tubes raised from 70.8 to
  74.0 mm to keep the tip 8 mm from the bottom. `thread_test_ring.3mf` re-exported with the same clearance. Checks redone:
  magnets, cavities, screws, mortises, fittings, webs, plugs without interference. The cable back does not change.
  Sliced: eprouvettes_0.4n_0.2mm_ASA_COREONEL_6h28m.bgcode (153.1 g, no supports or brim; support
  check interrupted by the 2 h limit: geometry of v11, which required +0.5 %).
  Placed on the L during the printing of the cable back. The old eprouvettes_…_6h19m (clearance 0.1) remains on the USB stick: to be ignored.
- SolidCraft rebuild (19/11/2026): same geometry as v12, NPT threads by solid.thread; the .scad is removed
  (see SOLIDCRAFT REBUILD). `stl/` unchanged.
- 07/12/2026 (not printed): the Ø 5 cable of the PT-1000 did not pass between two columns (3 mm): columns of the cable back
  48 apart (6 mm passage), width 190 and base at 45 unchanged; cable decoration shifted the same way.
  2 tenons and 2 mortises (EC, Temp) instead of 4; fitting from the top with keyhole clips.
  Volumes: cable back 216,208.8 → 215,454.4 mm³, stand 186,177.5 → 186,679.8 mm³.
  No reprint: the printed v12 was modified by hand. Printables page of this version in
  `printables/` (the author's choice: publish the modified version, flagged as not printed as is).
  Published on Printables on 07/12/2026: model no. 1945724, https://www.printables.com/model/1945724
