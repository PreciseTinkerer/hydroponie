# Components — purchased and standard parts, one SolidCraft file each

Library shared by all the designs of `mecanique/`: each component is a .sc, edited by hand in SolidCraft (named,
commented parameters), and linked by `component.insert_design` in the assemblies that use it.
Only what can be bought or found in shops; the context (wall, solution, cables, position in a box) stays in its
project: `<project>/context/<name>.sc` (sheet: description, no revision), or a few blocks drawn in the assembly itself
(native component).

## Conventions

- File name: `manufacturer-reference.sc`, ASCII, filed by category (`electronics/`, `sensors/`, `hydraulics/`,
  `roulements/`, `moteurs/`, `fasteners/`, `misc/`).
- Sheet (`document.metadata`): `part_number` = manufacturer's reference (a common name when there is none),
  description; under `io.github.precisetinkerer.composant`: repere, source of the dimensions, known deviations,
  warnings. `verifier.py` refuses a component without a `part_number`.
- Frame: the one of the module it replaces in the generators (same placement), written in the sheet.
- Size families (screws, 2P / 3P / 4P terminal blocks…): one file, one configuration per size; the assembly
  chooses the configuration at insertion (`component.insert_design` configuration).
- NEVER A CACHE: a component is linked, the design that links it records the hash of the whole file. After saving
  from the app: `python3 mecanique/outils/solidcraft/liens.py maj` (removes the cache, updates the designs that link
  it). Check: `verifier.py`.
- Modified component: `liens.py maj` propagates the change; then redo the checks of the projects that link it.

## Inventory (level boxes v1 and v2, pump box v2, valve box v1, measuring box v4, scales v11, E1, filament, Trommel, overwintering probe tubes, camera spacer, hydroponic tower v1, 22/11/2026)

```
File                                          Reference            Placement (R_* frames of the generators, assembly.sc matrices)
electronics/seeed-xiao-esp32c6.sc             113991254            R_XIAO offset by xiao_bed in z
electronics/mini560-pro-5v.sc                 MINI560 PRO 5V       R_MINI offset by mini_rail in z
electronics/jack-dc022b.sc                    DC-022B              R_JACK (z = 0: outer face of the wall)
electronics/jack-dc022b-nut.sc                DC-022B ecrou        R_JACK offset by t_par in z
electronics/terminal-block-3.81-panel.sc      bornier 3.81 facade  (xc, y_face, z0) of PRISES, configuration nP
electronics/plaque-pastilles-5x7.sc           5x7 cm               R_PLAQUE offset by pl_pied in z, Sans trous
electronics/ads1115-module.sc                 ADS1115 module       on the board, (38, 27)
electronics/condensateur-electrolytique.sc    100uF-35V, 10uF-35V  on the board: C1 (12, 38), C4 (34, 9), C7 (46, 9)
electronics/resistance-3w.sc                  3 W axiale           R1: axis 3 mm above the board, (8, 6)
electronics/adafruit-6318.sc                  6318                 R_6318 (c6318_frame, underside of the board on the posts)
electronics/atlas-i4-interlink.sc             i4 InterLink         R_STEP (measuring box, i4_pose): frame of the original STEP
electronics/atlas-ezo-ec.sc                   EZO-EC               R_STEP, in place on the i4 (slot 1)
electronics/atlas-ezo-ph.sc                   EZO-pH               R_STEP, in place on the i4 (slot 2)
electronics/atlas-ezo-rtd.sc                  EZO-RTD              R_STEP, in place on the i4 (slot 3)
electronics/adafruit-4538.sc                  4538                 centre of the board, underside at z = 0, terminal block towards -x:
                                                                   (nau_c, pcb_bot) of the scales; R_NAU (filament)
electronics/weact-epaper-module-2.13.sc       WeAct Epaper 2.13    corner of the board, x of the module (72) along x, front face of the
                                                                   board at z = 0, panel towards +z; inclined face R_NZ (E1),
                                                                   ep() of the housing (filament)
electronics/reolink-e560.sc                   Reolink E Series E560  camera hanging under its wall arm: frame of the spacer
                                                                   (bearing face of the plate at z = 0), R_PLACE on the wall
sensors/atlas-probe-ph-lab.sc                 Lab Grade pH Probe   z axis, tip at z = 0, cable towards +z; probe tubes:
sensors/atlas-probe-ec-k1.0.sc                Conductivity Probe   (x_tube(i), 0, pointe(i)); Ø 12 × 150 shared (ghosts)
                                              K 1.0
sensors/atlas-probe-do-lab.sc                 ENV-40-DOX           same
sensors/atlas-probe-pt1000.sc                 PT-1000 Temperature  z axis, end of the Ø 6 sheath at z = 0, cable towards +z
                                              Probe
hydraulics/atlas-probe-pipe-fitting-1-2npt.sc  Probe Pipe Fitting 1/2"  z axis, end of the thread at z = 0, nut towards +z;
                                                                   probe tubes: (x_tube(i), 0, H − e_npt)
sensors/htc-tal220-10kg.sc                    TAL220 10kg          bar centred, underside at z = 0, fixed end (M5) towards -y:
                                                                   (0, 0, cell_z0) of the scales; lying along X (filament)
fasteners/socket-head-screw-iso4762.sc        ISO 4762             z axis, z = 0 under the head, shank towards -z; configurations
                                                                   M3x6, M3x8, M4x12, M4x20, M5x16, M5x20; screw from below:
                                                                   half turn around x
fasteners/vis-autotaraudeuse-bombee-m3.sc     autotaraudeuse M3    same frame; configurations M3x12, M3x16, M3x20;
                                                                   Trommel: placement of the screw × half turn around x
fasteners/vis-sans-tete-iso4029.sc            ISO 4029             z axis, z = 0 at the end of the socket, body towards -z;
                                                                   configuration M3x10; Trommel: offset by 10 in z
fasteners/ecrou-hex-bas-iso4035-m3.sc         ISO 4035 M3          frame of the Trommel STEP (pinion nuts)
roulements/roulement-608.sc                   608                  frame of the Trommel STEP (8 rollers)
moteurs/jgb37-3350.sc                         JGB37-3350           frame of the Trommel STEP
misc/utz-rako-40x30x12.sc                     Utz Rako 40x30x12    frame of the Trommel STEP; drilled (drain Ø 10)
electronics/inverseur-mts-203.sc              MTS-203              barrel axis z, z = 0 outer face of the wall of the
                                                                   motor cover (Trommel)
hydraulics/gardena-nez-robinet-26.5.sc        Gardena 26,5 (G 3/4) z axis, z = 0 face of the threaded part (sprinkler)
hydraulics/kamoer-nkp-da-s06b.sc              NKP-DA-S06B          (L/2, y, z) of pompes_pos, no rotation
hydraulics/pump-eb-304.sc                     EB-304               frame of the tower STEP (product Pump EB-304)
hydraulics/air-pump-small.sc                  pompe à air (petite) frame of the tower STEP (product air pump petit)
hydraulics/float-valve.sc                     vanne à flotteur     frame of the tower STEP (product Vanne flotteur)
misc/net-pot.sc                               panier de culture    frame of the tower STEP; placed in the pocket
                                                                   frame (m_panier of the tower), 24
misc/substrate-cube-40.sc                     cube 40 x 40 x 40    frame of the tower STEP; m_substrat, 24
misc/neodymium-magnet-19x9x4.6.sc             19x9x4.6             magnet pocket R: x along w, y along u, z along v,
                                                                   origin (0, mag_peau + mag_jeu/2, t_par - mag_l);
                                                                   slot slid in from the side (aimant_fente, measuring box):
                                                                   R frame of the slot offset by mag_peau + mag_jeu/2 in z
```

## Sources and fidelity (fidelite.py, components placed in the level box v1 against the current purchased parts)

- XIAO ESP32-C6: no STEP from the manufacturer (neither Seeed nor its KiCad library). Primitives at the dimensions
  taken from `ref/xiao.3mf` (mesh of the original STEP of the measuring box; copy in `valve-box/`; those of
  `boite-niveau/` and `nutrient-doser/`, identical, removed on 21/11/2026), which cannot be used as is: open mesh,
  refused by `mesh.convert` and by `component.insert_design`. Board with R1.905 corners with its 14 castellated holes
  and 14 header holes, shield, hollow USB-C socket with tongue, B and R buttons, u.FL, ceramic antenna.
  Mean deviation 0.03 / 0.07 mm; 0.8 mm at most on hidden details (tongue in the socket, pins sunk into the board,
  hollow of the u.FL). Underside of the board 0.005 lower than the mesh.
- 3.81 terminal blocks: identical (0.008 mm), configurations 2P, 3P, 4P. Vendor drawing, dimensions never measured.
- MINI560 PRO: identical. Board measured; coil and regulator indicative.
- DC-022B jack: identical, except the sleeve, opened through (the solid nut of the old model filled it over 2 mm).
- Perfboard: round 1 mm holes (octagons in OpenSCAD). Configuration "Sans trous" where they serve no purpose (level
  box): 432 holes means 1.5 MB of STEP in each design that links it and 263,000 triangles in the 3D view (as
  octagons: 6.8 MB of STEP). ADS1115 (28 × 17.8 assumed), capacitors and resistor: envelopes from the generators,
  without the leads.
- 6318 board: simplified model of the Adafruit STEP, identical to the one of the generators (5,511.30 mm³); holes
  measured at 2.55. Separate bodies: board, 3 terminal blocks, 2 STEMMA QT, MCP23017, pins, capacitor.
- Kamoer NKP-DA-S06B pump: bought on AliExpress from Buyready Official Store (retailer), listing "Kamoer", variant
  24V-S06; pump label not checked. The 12 solids of the Adafruit model in
  `pompes-nutriments.STEP`, of the same shape, imported as they are (no dimensions: a purchased pump is not edited),
  in the frame of `ref/pompe.3mf`. Deviation from the `ref/pompe.3mf` mesh: 0.027 mm at most (its facets, chord
  tolerance 0.05). The STEP does not name its solids: names based on their shape.
  2.2 MB of STEP in each design that links it (one copy, whatever the number of pumps).
- Magnet: block at the dimensions of the scales, against the bottom of the pocket like the model of the generators.
- TAL220 10 kg, NAU7802 (Adafruit 4538), socket head screws: dimensions from the generators of the scales
  (`balance.cellule`, `nau`, `vis`), identical (volumes and bounding boxes); the screw also has its hex socket (ISO 4762
  dimensions, t min), plain shank at the nominal diameter. TAL220: potting of the gauges on the underside only, like
  the scales (the filament scale draws its two pottings, its bead and its ribbon cable in its
  `context/electrique.sc`).
- WeAct 2.13" display: dimensions of the display scale and the filament scale (board 72 × 30 × 1.6 measured, panel,
  active area, connector on the back), M2 holes and notch at the ribbon-cable end from the display scale. All its
  dimensions are symmetrical in y: the display scale places it with a rotation, its generator flipped it (same
  shape). Active area: body of 0.06 sunk 0.05 into the panel (colour of the view).
- Trommel (22/11/2026): JGB37-3350 motor, 608 bearing (SKF model), ISO 4035 M3 nut and Utz Rako bin: exact shapes
  from the author's original STEP (`trommel/ref/Trommel.STEP`), imported as they are by the Trommel generator
  (`achats.py`), without dimensions; the bin has the Ø 10 drain hole drilled for the Trommel (assumed position).
  MTS-203 switch and Gardena nozzle: schematic, envelopes from the generator. Button-head screws and grub screws:
  simplified shape from `trommel.scad` (head as three frustums, chamfered tip; cylinder and hex socket), same
  volumes; frame of the shared screws (shank towards -z), hence the half turn or the offset at placement.
- Atlas probes and fitting (22/11/2026): APPROXIMATE envelopes of the ghosts of the overwintering probe tubes (body
  Ø 12 × 150 with a 2 chamfered tip for pH, EC and DO; PT-1000: sheath Ø 6 × 30.8 and 110 of cable Ø 4.9; fitting:
  thread as a smooth cone at the pitch diameter, hex of 27.3 across corners assumed, nut Ø 30), named parameters.
  True lengths (Atlas data sheets) in the sheet of each probe: to be redone if a design depends on them.
- Hydroponic tower (22/11/2026): EB-304 pump, air pump, float valve, net pot and substrate cube: exact shapes from
  the author's original STEP (`tour-hydroponique/ref/Tower_v0.3.STEP`), imported as they are, without dimensions.
  Bodies of the first occurrence of each product exported as STEP (`file.export_step`, a single `file.insert_step` of
  the tower STEP), re-imported through the inverse of their placement: own frame of the product, the one of the
  tower's `ref/*.3mf` (bounding boxes within 0.023 mm at most, FreeCAD's 0.05 chord tolerance). The STEP does not
  name the solids: body names = product followed by "(2)"… Purchase references not recorded.
- Reolink E560 (22/11/2026): APPROXIMATE envelopes from the camera spacer (plate, arm, base and dome), same commands
  as its ghosts, no STEP from the manufacturer.
- ⚠️ Component with configurations already linked: add a size in place (`config.row` on the file); recreating it by
  script changes the row identifiers and breaks the links (`component.relink` with configuration to repair).
- i4 InterLink and EZO EC / pH / RTD (Atlas Scientific): no STEP from the manufacturer found. Taken from the
  `ref/*.3mf` meshes of the measuring box (original STEP "Mesure nutriment", deleted on 11/10/2026), in their frame:
  the four boards are in place there, a single matrix places them (R_STEP). i4: board (R4 corners, 4 holes Ø3,
  notches under the SMA), 4 SMA (square body 9.5 × 8, pins, barrel Ø5.30, thread 5.43, bore), 8 female 3-pin headers
  and 2 5-pin headers, at the measured dimensions (named parameters); chips and components larger than 0.5 mm³ as
  blocks at the bounding box of their shell. EZO: each shell larger than 0.5 mm³ as a block (main chip square rotated
  by 45°, centre and diagonal as parameters). Smaller ones left out: chip pins, SMD parts 0.2 to 0.55 mm high.
  Deviation (`fidelite.py`, fine quality): i4 0.014 mm on average, 0.41 at most (chamfers of the headers); EZO 0.011
  to 0.014, 0.32 at most. In the other direction, 1.08 (hollows of the headers, standoff holes: filled) and 0.55 (SMD
  parts left out). Volumes: i4 +1.4 %, EZO +3.6 to +3.8 %. The STEP does not name its solids: names based on their
  shape.
- The bodies are separate (board, coil…), where the generators merged them: same volume, but the contact faces
  exist.
