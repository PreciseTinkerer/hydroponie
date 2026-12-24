// =====================================================================
//  Scale for a 5 L nutrient jug (Terra Aquatica) — TAL220 load cell
//  Z stack: base -> fixed end | load end -> tray
//  v2: no end stop, TPU mat · v3-v6: magnets (side slots, held by a clip tab)
//  v11 (2026-10-07): the USB cable levered the XIAO -> two rigid lips on the USB side,
//       shorter bed under them, plug hole tightened in height (clearance 0.8 -> 0.4)
//  v10 (2026-10-05, feedback from the first assembly):
//       - rear stop for the XIAO: the force of plugging in the USB-C connector broke the hook
//       - side rail (-X side) on the fixed block: the cell stays straight while the M5s are tightened
//       - NAU7802 hooks: four identical, symmetric 3 mm hooks at ±10.05 (v9: 1.6 mm on the terminal block side)
//       - board hooks slightly stiffer: +0.1 mm thickness (NAU 1.3 · XIAO 1.1)
//       - new test part: test_cellule (fixed block and its rail only)
//       - longitudinal rib under the cell (fixed block -> front wall), notch for the Qwiic cable
//       - cable anchors (and their cable-tie tunnels) removed
//  v9: one XIAO ESP32-C6 per scale — no more Mux or I2C slot; NAU -> XIAO cable anchor
//  v8.2: NAU7802 hooks moved out of the rounded corners (closer to the center, narrow on the terminal block side)
//  v8.1: XIAO — 1.6 mm PCB (lowered bed), hook moved backward and made thinner
//  v8: closed enclosure — base without ribs + lid clipped all around;
//       NAU7802, Qwiic Mux and XIAO ESP32-C6 boards clipped in without screws; XIAO USB-C
//       and I2C cable opening on the short left side; lid closed above the
//       cell, only the load spacer (8 mm) goes through it.
//  the author · 2026-10 · OpenSCAD 2021+
//
//  Parts (`part`): "assemblage" | "eclate" | "coupe" | "socle" | "capot" | "plateau" | "cale"
//                    "verrou" | "tapis" | "test_aimant" | "test_nau" | "test_xiao" | "test_cellule"
//  Axes: X = left-right, Y = back(-) / front(+), Z = vertical.
//  The cell is centered at X=Y=0, LOAD end toward the FRONT (+Y).
// =====================================================================

part  = "assemblage";
bidon = true;

// ---------- Jug ----------
jug_l = 190;  jug_w = 130;  jug_h = 280;  jug_r = 15;  jug_clear = 2;

// ---------- TAL220 load cell (10 kg) ----------
cell_l = 80;  cell_s = 12.7;
hole_end = 5;  hole_pitch = 15;          // HTC datasheet: 5 / 15 / 40 / 15 / 5
fix_d = 5;  load_d = 4;                  // M5 on the base side (cable), M4 on the tray side
pad_len = 24;
pot_zone = [30, 49];  pot_h = 1.5;       // potting of the strain gauges under the cell
// v10: side rail on the fixed block, along the screwed section only (no effect on the reading)
cell_side_clear = 0.25;  cell_rail_t = 2.5;  cell_rail_h = 5;  cell_rail_ch = 0.6;   // clearance, thickness, height, lead-in chamfer
// A single rail, on the -X side (left, seen from above): the cell is pressed against it while tightening.
// It is also the side tightening pushes it toward: an M5 tightened from below turns clockwise
// seen from the head, so counterclockwise seen from above, and drags the cell by its threads; everything
// in front of the screw (toward +Y) moves toward -X, against the rail. Set 1 for the +X side.
cell_rail_side = -1;

// ---------- Vertical stack ----------
floor_t  = 4;      // solid floor of the base (v10: one rib under the cell, see below)
gap      = 3;      // minimum clearance under the cell
cell_z0  = 16;     // underside of the cell

// v10: longitudinal rib under the cell, from the fixed block to the front wall. It stiffens the floor
// in the plane where the jug weight bends it. Top at `gap` below the gauge potting, i.e.
// 4.5 mm below the cell elsewhere: it never touches it, even at full load.
rib_w = 6;  rib_z1 = cell_z0 - pot_h - gap;      // width; top at Z 11.5
// The NAU7802 -> XIAO Qwiic cable runs under the cell: notch at the foot of the rib, placed far
// from the fixed block (where the rib works least) and in line with the XIAO (Y 6 to 24).
rib_notch_y = 20;  rib_notch = [8, 4];           // Y center; width along Y, height above the floor
spacer_t = 8;      // load spacer: 8 mm so the lid passes above the cell
plate_t  = 8;
rim_h = 12;  rim_w = 3;  rim_notch = 16;

// ---------- TPU mat ----------
// v11 (09/10): back to the RIBBED mat of v2 to v6, without its drain holes. 1.2 mm skin,
// 2 mm longitudinal ribs under the skin, against the tray. Same total thickness (3.2 mm)
// as the flat mat of v7 to v10: no other dimension changes.
mat_clear = 0.75;  mat_skin = 1.2;  mat_rib_h = 2.0;  mat_rib_w = 1.6;  mat_pitch = 10;  mat_edge = 4;
mat_t = mat_skin + mat_rib_h;

// ---------- Base / enclosure ----------
base_x = 170;  base_y_back = 52;  base_y_front = 50;  base_r = 8;
boss_w = 22;  boss_len = 29;
wall_t   = 3.2;    // base wall
joint_z  = 13.5;   // base / lid parting plane (above the USB plug)
lip_h    = 4;      // base lip, covered by the lid skirt
lip_t    = 1.4;
lid_fit  = 0.15;   // lip / skirt clearance
lid_roof = 2.0;
lid_gap_cell = 1.0;            // clearance between the top of the cell and the lid roof
groove_z = joint_z + 2;        // clip groove on the lip
bead_d   = 0.3;                // skirt bead (0.2 if too tight, 0.4 if too loose)
bead_segs = [["-y", -45, 30], ["-y", 45, 30], ["+y", -45, 30], ["+y", 45, 30],
             ["+x", -1, 30], ["-x", -1, 30]];    // [side, position, length] of the clipped zones
cale_clear = 2;                // clearance around the spacer in the roof

// ---------- Magnets (side slots, clip tab) ----------
aimants = true;
mag_l = 19;  mag_w = 9;  mag_t = 4.6;
mag_clear = 0.5;  mag_zclear = 0.4;  mag_skin = 0.6;  mag_cap = 1.2;  mag_wall = 2;
mag_pos = [[-68, -41], [68, -41], [-68, 39], [68, 39]];
mouth_ch = 0.8;
clip_w = 5;  clip_h = 0.7;  clip_gap = 0.25;

// ---------- Clipped boards ----------
standoff = 3.5;                // underside of the NAU and Mux boards at floor_t + standoff
hook_w = 3;  hook_ov = 0.65;  hook_gap = 0.15;  hook_root = 1.0;  hook_head = 1.2;
hook_t = 1.3;                       // v10: +0.1 mm (v9: 1.2) — stiffness goes with t³, i.e. +27 %
// Adafruit 4538 NAU7802 rev. B, rotated: terminal block toward -X, STEMMA QT toward ±Y, VIN..DRDY row toward +X
nau = true;
nau_c = [30.5, -24.75];  nau_b = [22.86, 25.4];  nau_t = 1.6;  nau_comp = 8.5;
nau_hole = 2.5;  nau_holes = [for (sx = [-1, 1], sy = [-1, 1]) [sx*17.78/2, sy*20.32/2]];
// [side, position, width]. v10: four IDENTICAL, SYMMETRIC hooks, 3 mm wide — the width
// of the hooks on the pin side, validated at assembly (v9: 3 mm at ±8.5 on the pin side, 1.6 mm at ±9.3 on the terminal block side).
// The common position is set by the terminal block, which takes ±8.25 on the -x edge: hooks 0.3 mm from
// it (8.55 -> 11.55), hence ±10.05 on both sides. They extend 1.25 mm into the rounded corners
// (r ≈ 2.4, straight edge up to ±10.3): the head still grips 0.15 mm at the end, 0.5 mm elsewhere.
nau_hooks = [["-x", 10.05], ["-x", -10.05], ["+x", 10.05], ["+x", -10.05]];
// SparkFun BOB-16784 v1.1 Qwiic Mux: long side along Y, 4 channels on each ±X side
mux = false;                    // v9: no more Mux (one XIAO per scale) — location removed
mux_c = [-38, -20];  mux_b = [35.56, 54.61];  mux_t = 1.6;
mux_hole = 3.3;  mux_holes = [for (sx = [-1, 1], sy = [-1, 1]) [sx*30.48/2, sy*49.53/2]];
mux_ch_y = [-17.145, -6.985, 3.175, 13.335];
mux_hooks = [["-x", -12.065], ["-x", 8.255], ["+x", -12.065], ["+x", 8.255]];   // between the connectors
// XIAO ESP32-C6: long side along X, USB-C through the left wall
xiao = true;
xiao_b = [21, 17.8];  xiao_t = 1.6;  xiao_can_h = 1.8;     // v8.1: 1.6 mm PCB (measured on test_xiao); v11: 3.4 mm overall measured, shield included
xiao_bed = floor_t + 1.4;                       // underside of the XIAO: bed lowered by 0.6 mm -> plug centered in the hole
// v10: stop against the end of the PCB opposite the USB. Plugging in pushes the XIAO toward +X: in v9
// the hook took that load, and it broke. The stop ends 0.1 mm below the top of the PCB
// (it only touches the edge, never the U.FL or the antenna). v11: hook removed, one-piece stop.
xiao_stop_gap = 0.2;  xiao_stop_t = 2.5;        // PCB/stop clearance, thickness
// v11: USB-C PLUG FLUSH with the outer face (09/10). The XIAO moves into the wall by the full
// difference between the wall thickness and the plug overhang (3.2 - 1.3 = 1.9 mm): the end of the
// PCB enters a SLOT in the wall, which holds it above and below over its full width — it
// replaces the two lips on the USB side. 1.3 mm of wall is left in front of the PCB, just the thickness
// the plug goes through. No more counterbore for the connector overmold: any USB-C cable fits.
// Assembly unchanged: engage the plug in the hole while sliding the PCB into the slot, then set
// the other end in the U. The 0.2 clearance of the rear stop gives ±0.2 mm on the flushness.
xiao_slot_jeu = 0.2;                             // slot clearance: end, sides, top of the PCB
// v11: cable pulled DOWNWARD, the plug levers on the edge of the hole and the OPPOSITE end
// lifts. End hooks then side hooks were tried (tests of 07/10): they pop off. Hence the RETAINER,
// a separate part whose pad presses on the XIAO shield. The board is held between the bed and the pad:
// no pivot possible any more, cable pulled up or down. With it, no hook at all on
// the board — antenna end: stop and side guides only.
// U-shaped retainer: bar along Y above the shield, two legs that go down along two pillars of the
// base and catch with a tooth in a notch, at the bottom of a pocket cut in the floor. The retainer
// works in tension in its legs: the flat-faced tooth is not loaded in the opening direction.
// 4th test: 0.5 mm tooth -> came out as a blob with the 0.4 nozzle, the clip came loose. Fixed by:
//  - 1.0 mm tooth (2.5 lines);
//  - retainer PRINTED ON ITS EDGE: it is a profile extruded along X, laid flat. The tooth is drawn by
//    the perimeters, clean, and the legs flex in the layer plane (no delamination);
//  - legs separated from the bar by a slot, attached only at the top: ~3 mm more free length
//    at equal height (~2.7 % strain when clipping in); pockets 0.5 mm deeper.
// 6th test validated (07/10). Finishing: retainer 1/4 narrower (8 -> 6 mm); pillars removed — they
// only served as a guide above the floor, the tooth catches in the pocket wall, below the floor.
vr_x = 2.5;  vr_w = 6;                 // center along X (XIAO frame, shield from -5.5 to 7.5); profile thickness. 7th test: 1 mm toward the USB
vr_wire = 2.5;  vr_post_t = 2.5;       // wire passage; vr_post_t now only places the pocket wall
vr_leg_t = 1.6;  vr_jeu = 0.1;         // leg (4 lines); leg / pocket wall clearance
vr_slot = 0.6;  vr_web_t = 1.6;        // slot between bar and leg; web that attaches the leg at the top
vr_pad_h = 1.0;  vr_bar_t = 4;         // pad (the bar stays above the pin solder joints); bar
vr_pad_y = 10;  vr_pad_gap = 0.05;     // pad on the shield: width, clearance
vr_tooth = 1.0;  vr_tooth_z = 3.0;     // tooth: depth, height of its catch face (in the pocket)
vr_pocket_z = 1.0;                     // pocket bottom: 1 mm of floor left under them
xiao_y = 15;
usb_r = [8.94, 3.26];  usb_over = 1.3;          // USB-C plug: width, height, overhang beyond the PCB
xiao_c = [-base_x/2 + usb_over + xiao_b[0]/2, xiao_y];   // v11: flush plug, end of the PCB in the wall slot
xiao_lit_x0 = wall_t - usb_over + 0.3;           // v11: the bed starts just after the inner face of the wall
usb_clear = [0.5, 0.4];                         // total clearance of the plug hole (width, height) — v11: 0.8 -> 0.4 in height

// ---------- Hardware ----------
m5_clear = 5.5;  m5_head_d = 9.5;  m4_clear = 4.5;  m4_head_d = 8;  m4_cbore = 4.5;
// v11: four holes to screw down the base if needed (Ø4 wood screws or M4 countersunk), countersunk at 90°
// on the inner side. Symmetric about the center of the base (which is at Y = bc, not 0), away from the magnets,
// the NAU7802, the XIAO and its retainer, and the Qwiic cable path (Y 6 to 24 on the XIAO side).
socle_vis = [50, 35];  socle_vis_d = 4.5;  socle_vis_tete = 8.5;   // half spacing X, Y; hole; head Ø
m5_seat_engage = 10;  m5_len = 20;  m4_len = 20;    // M4x20 with the 8 mm spacer

$fn = 64;
eps = 0.01;

// ---------- Derived ----------
tray_x = jug_l + 2*jug_clear + 2*rim_w;   tray_y = jug_w + 2*jug_clear + 2*rim_w;
mat_x = tray_x - 2*rim_w - 2*mat_clear;   mat_y = tray_y - 2*rim_w - 2*mat_clear;
cell_z1 = cell_z0 + cell_s;
plate_z0 = cell_z1 + spacer_t;  plate_z1 = plate_z0 + plate_t;
boss_z1 = cell_z0 - gap;
fix_holes  = [-cell_l/2 + hole_end, -cell_l/2 + hole_end + hole_pitch];
load_holes = [ cell_l/2 - hole_end,  cell_l/2 - hole_end - hole_pitch];
m5_seat = cell_z0 + m5_seat_engage - m5_len;
mag_z0 = mag_skin;  mag_z1 = mag_skin + mag_t + mag_zclear;  mag_pad_h = mag_z1 + mag_cap;
mag_px = mag_l + mag_clear;  mag_py = mag_w + mag_clear;
bc = (base_y_front - base_y_back)/2;
pcb_bot = floor_t + standoff;
lid_zin = cell_z1 + lid_gap_cell;  lid_z1 = lid_zin + lid_roof;
usb_z = xiao_bed + xiao_t + usb_r[1]/2;          // USB plug axis
cale_y = [cell_l/2 - pad_len/2 + 1 - (pad_len + 2)/2, cell_l/2 - pad_len/2 + 1 + (pad_len + 2)/2];
echo(str("CAPOT : toit Z ", lid_zin, " -> ", lid_z1, " | jeu cellule ", lid_gap_cell, " mm | jeu sous le plateau ", plate_z0 - lid_z1, " mm"));
echo(str("USB : axe Z ", usb_z, " | prise affleurante, fente du circuit Z ", xiao_bed, " -> ", xiao_bed + xiao_t + xiao_slot_jeu));

// =====================================================================
module rrect(x, y, h, r) { linear_extrude(h) offset(r) square([x - 2*r, y - 2*r], center = true); }
// base outline offset by d (d < 0 inward)
module O2(d = 0) { translate([0, bc]) offset(r = d) offset(r = base_r) square([base_x - 2*base_r, base_y_back + base_y_front - 2*base_r], center = true); }
module ring2(d_out, d_in, z0, z1) { translate([0, 0, z0]) linear_extrude(z1 - z0) difference() { O2(d_out); O2(d_in); } }
module frustumO(d0, z0, d1, z1) { hull() { translate([0, 0, z0]) linear_extrude(eps) O2(d0); translate([0, 0, z1 - eps]) linear_extrude(eps) O2(d1); } }

// ---------------------------------------------------------------------
// MAGNETS
// ---------------------------------------------------------------------
module mag_pad(s, x_out) {
    x0 = -(mag_px/2 + mag_wall); x1 = x_out - 0.5;
    translate([s > 0 ? x0 : -x1, -mag_py/2 - mag_wall, 0]) cube([x1 - x0, mag_py + 2*mag_wall, mag_pad_h]);
}
module mag_slot(s, x_out) {
    x0 = -mag_px/2; x1 = x_out + 1;
    translate([s > 0 ? x0 : -x1, -mag_py/2, mag_z0]) cube([x1 - x0, mag_py, mag_z1 - mag_z0]);
    hull() for (k = [0, 1])
        translate([s*(x_out - mouth_ch + k*(mouth_ch + 1)), 0, mag_z0 + ((mag_z1 - mag_z0) + k*(mouth_ch + 1))/2])
            cube([0.01, mag_py + 2*k*(mouth_ch + 1), (mag_z1 - mag_z0) + k*(mouth_ch + 1)], center = true);
}
module magnet() { color("#b8bcc4") translate([-mag_l/2, -mag_w/2, mag_z0]) cube([mag_l, mag_w, mag_t]); }
clip_face = -mag_px/2 + mag_l + clip_gap;
clip_end  = clip_face + 0.3 + 1.5;
module clip_hook(s) mirror([s > 0 ? 0 : 1, 0, 0])
    translate([0, clip_w/2, 0]) rotate([90, 0, 0]) linear_extrude(clip_w)
        polygon([[clip_face, mag_z0 - eps], [clip_face, mag_z0 + clip_h], [clip_face + 0.3, mag_z0 + clip_h], [clip_end, mag_z0 - eps]]);
module test_aimant() {
    L = mag_px + 8 + mag_wall;
    difference() {
        translate([-mag_px/2 - mag_wall, -mag_py/2 - mag_wall, 0]) cube([L, mag_py + 2*mag_wall, mag_pad_h]);
        mag_slot(1, L - mag_px/2 - mag_wall);
    }
    clip_hook(1);
}

// ---------------------------------------------------------------------
// BOARD HOOKS — described for the +X edge of a board, then oriented
// ---------------------------------------------------------------------
module side_frame(side) {
    if (side == "+x") children();
    if (side == "-x") mirror([1, 0, 0]) children();
    if (side == "+y") rotate([0, 0, 90]) children();
    if (side == "-y") rotate([0, 0, -90]) children();
}
function edge_of(side, b) = (side == "+x" || side == "-x") ? b[0]/2 : b[1]/2;
function loc_off(side, off) = (side == "+y") ? -off : off;
module hook_beam(e, o, top, t, w = hook_w) {          // beam + ramped head, root in the floor
    translate([e + hook_gap, o - w/2, hook_root]) cube([t, w, top + 0.1 + hook_head - hook_root]);
    translate([0, o + w/2, 0]) rotate([90, 0, 0]) linear_extrude(w)
        polygon([[e + hook_gap + eps, top + 0.1], [e + hook_gap - hook_ov, top + 0.1], [e + hook_gap + eps, top + 0.1 + hook_head]]);
}
module hook_relief(e, o, t, w = hook_w) {             // relief in the floor around the root
    translate([e + hook_gap - 0.3, o - w/2 - 0.4, hook_root]) cube([t + 1.1, w + 0.8, floor_t - hook_root + 1]);
}
module pcb_hooks(b, hooks, top, t = 1.2, w = hook_w)
    for (h = hooks) side_frame(h[0]) hook_beam(edge_of(h[0], b), loc_off(h[0], h[1]), top, t, len(h) > 2 ? h[2] : w);
module pcb_reliefs(b, hooks, t = 1.2, w = hook_w)
    for (h = hooks) side_frame(h[0]) hook_relief(edge_of(h[0], b), loc_off(h[0], h[1]), t, len(h) > 2 ? h[2] : w);
module pcb_posts(holes, hole_d, post_d) for (p = holes) translate([p[0], p[1], floor_t - eps]) {
    cylinder(d = post_d, h = standoff + eps);
    cylinder(d = hole_d - 0.35, h = standoff + 1.2, $fn = 24);          // centering pin
}

// XIAO: bed, two guides, hook on the antenna side; the USB-C plug goes through the wall
module xiao_mount() {
    // bed set back 2 mm from the long sides: room for the castellated pin solder joints
    // v11: it starts just after the wall; on the USB side, the bottom of the slot carries the PCB
    translate([-xiao_b[0]/2 + xiao_lit_x0, -xiao_b[1]/2 + 2, floor_t - eps]) cube([xiao_b[0] - 0.5 - xiao_lit_x0, xiao_b[1] - 4, xiao_bed - floor_t + eps]);
    // v11: rear stop and side guides joined into a single U around the antenna end.
    // Stop: against the PCB edge, 0.1 mm below its top (U.FL and antenna not touched).
    stop_x1 = xiao_b[0]/2 + xiao_stop_gap + xiao_stop_t;
    translate([xiao_b[0]/2 + xiao_stop_gap, -xiao_b[1]/2 - 1.65, floor_t - eps])
        cube([xiao_stop_t, xiao_b[1] + 3.3, xiao_bed + xiao_t - 0.1 - floor_t + eps]);
    // guides: past the last pin, outside the PCB, extended to the back of the stop
    for (sy = [-1, 1]) translate([8.8, sy > 0 ? xiao_b[1]/2 + 0.15 : -xiao_b[1]/2 - 1.65, floor_t - eps])
        cube([stop_x1 - 8.8, 1.5, xiao_bed + xiao_t - 0.1 - floor_t + eps]);   // same height as the stop (7th test)
}
module usb_cut() {                                     // plug hole, flush (v11) + PCB slot
    translate([-base_x/2 - 1, xiao_y - (usb_r[0] + usb_clear[0])/2, usb_z - (usb_r[1] + usb_clear[1])/2]) cube([wall_t + 2, usb_r[0] + usb_clear[0], usb_r[1] + usb_clear[1]]);
    // slot: from the end of the PCB (minus clearance) to the inner face, PCB width and thickness + clearance.
    // Its bottom is level with the bed: it carries the end of the PCB. Its ceiling is an 18 mm bridge, no support.
    translate([-base_x/2 + usb_over - xiao_slot_jeu, xiao_y - xiao_b[1]/2 - xiao_slot_jeu, xiao_bed])
        cube([wall_t - usb_over + xiao_slot_jeu + 1, xiao_b[1] + 2*xiao_slot_jeu, xiao_t + xiao_slot_jeu]);
}

// v11: XIAO RETAINER — pillars (base), notches (base), retainer (separate part). XIAO frame.
vr_can = xiao_bed + xiao_t + xiao_can_h;                  // top of the shield
vr_post_in = xiao_b[1]/2 + vr_wire;  vr_post_out = vr_post_in + vr_post_t;
vr_leg_in = vr_post_out + vr_jeu;    vr_leg_out = vr_leg_in + vr_leg_t;
vr_bar_z0 = vr_can + vr_pad_gap + vr_pad_h;  vr_top = vr_bar_z0 + vr_bar_t;
vr_leg_z0 = vr_tooth_z - 0.4 - 1.4;                             // bottom of the legs: tooth flat 0.4 + ramp 1.4
module vr_cuts() for (sy = [-1, 1]) mirror([0, sy > 0 ? 0 : 1, 0]) {
    // pocket in the floor, outside the pillar: the leg goes down into it and bends out as the tooth passes
    translate([vr_x - vr_w/2 - 0.3, vr_post_out, vr_pocket_z]) cube([vr_w + 0.6, vr_jeu + vr_leg_t + vr_tooth + 0.4, floor_t]);
    // notch in the pocket wall (continuation of the pillar face); catch face = its top
    translate([vr_x - vr_w/2 - 0.3, vr_post_out - vr_tooth - 0.1, vr_pocket_z]) cube([vr_w + 0.6, vr_tooth + 0.2, vr_tooth_z - vr_pocket_z]);
}
// Retainer profile in the (Z, Y) plane — extruded along X for assembly, laid as is for printing.
module zy_rect(z0, z1, y0, y1) translate([z0, y0]) square([z1 - z0, y1 - y0]);
module verrou_profil() {
    zy_rect(vr_bar_z0, vr_top, -(vr_leg_in - vr_slot), vr_leg_in - vr_slot);                  // bar
    zy_rect(vr_can + vr_pad_gap, vr_bar_z0 + eps, -vr_pad_y/2, vr_pad_y/2);                    // pad
    for (sy = [-1, 1]) mirror([0, sy > 0 ? 0 : 1]) {
        zy_rect(vr_top - vr_web_t, vr_top, vr_leg_in - vr_slot - eps, vr_leg_out);             // web
        zy_rect(vr_leg_z0, vr_top - vr_web_t + eps, vr_leg_in, vr_leg_out);                    // leg
        polygon([[vr_tooth_z, vr_leg_in + eps], [vr_tooth_z, vr_leg_in - vr_tooth],          // tooth: flat face on top
                 [vr_tooth_z - 0.4, vr_leg_in - vr_tooth], [vr_leg_z0, vr_leg_in + eps]]);   //        ramp underneath
    }
}
module verrou() translate([vr_x + vr_w/2, 0, 0]) rotate([0, -90, 0]) linear_extrude(vr_w) verrou_profil();

// v10: rail on one side of the cell only (cell_rail_side), along the full length of the fixed block.
// (X, Z) profile extruded along Y; lead-in chamfer at the top, on the cell side.
module cell_rails() for (s = [cell_rail_side]) mirror([s > 0 ? 0 : 1, 0, 0]) {
    x0 = cell_s/2 + cell_side_clear;  x1 = x0 + cell_rail_t;
    z0 = cell_z0 - eps;  z1 = cell_z0 + cell_rail_h;
    translate([0, -cell_l/2 - 2 + pad_len + 2, 0]) rotate([90, 0, 0]) linear_extrude(pad_len + 2)
        polygon([[x0, z0], [x1, z0], [x1, z1], [x0 + cell_rail_ch, z1], [x0, z1 - cell_rail_ch]]);
}

// ---------------------------------------------------------------------
// BASE — solid floor, wall + clip lip, no ribs
// ---------------------------------------------------------------------
module socle() {
    by0 = -base_y_back;
    difference() {
        union() {
            linear_extrude(floor_t) O2(0);                                                    // floor
            ring2(0, -wall_t, 0, joint_z);                                                    // wall
            ring2(-(wall_t - lip_t), -wall_t, joint_z - eps, joint_z + lip_h);               // lip
            translate([-boss_w/2, -cell_l/2 - 2, 0]) cube([boss_w, boss_len, boss_z1]);       // fixed block
            translate([-boss_w/2, -cell_l/2 - 2, 0]) cube([boss_w, pad_len + 2, cell_z0]);
            cell_rails();                                                                     // v10: side rail
            translate([-rib_w/2, -cell_l/2 - 2 + boss_len - eps, 0])                         // v10: rib under the cell
                cube([rib_w, base_y_front - wall_t - (-cell_l/2 - 2 + boss_len) + 2*eps, rib_z1]);
            if (aimants) for (p = mag_pos) translate([p[0], p[1], 0]) mag_pad(sign(p[0]), base_x/2 - abs(p[0]));
            if (nau)  translate([nau_c[0], nau_c[1], 0]) pcb_posts(nau_holes, nau_hole, 4.6);
            if (mux)  translate([mux_c[0], mux_c[1], 0]) pcb_posts(mux_holes, mux_hole, 6.3);
            if (xiao) translate([xiao_c[0], xiao_c[1], 0]) xiao_mount();
        }
        if (xiao) translate([xiao_c[0], xiao_c[1], 0]) vr_cuts();                           // v11: retainer pockets and notches
        // V groove on the outside of the lip + lead-in chamfer
        difference() { ring2(0, -(wall_t - lip_t) - 1, groove_z - 0.8, groove_z + 0.8);
                       frustumO(-(wall_t - lip_t), groove_z - 0.8, -(wall_t - lip_t) - 0.45, groove_z);
                       frustumO(-(wall_t - lip_t) - 0.45, groove_z, -(wall_t - lip_t), groove_z + 0.8); }
        difference() { ring2(0, -(wall_t - lip_t) - 1, joint_z + lip_h - 0.5, joint_z + lip_h + 1);
                       frustumO(-(wall_t - lip_t), joint_z + lip_h - 0.5, -(wall_t - lip_t) - 0.5, joint_z + lip_h + eps); }
        if (aimants) for (p = mag_pos) translate([p[0], p[1], 0]) mag_slot(sign(p[0]), base_x/2 - abs(p[0]));
        for (sx = [-1, 1], sy = [-1, 1]) translate([sx*socle_vis[0], bc + sy*socle_vis[1], 0]) {   // v11: base mounting holes
            translate([0, 0, -1]) cylinder(d = socle_vis_d, h = floor_t + 2);
            translate([0, 0, floor_t - (socle_vis_tete - socle_vis_d)/2]) cylinder(d1 = socle_vis_d, d2 = socle_vis_tete, h = (socle_vis_tete - socle_vis_d)/2 + eps);
        }
        for (y = fix_holes) {                                                                // M5 from below
            translate([0, y, -1]) cylinder(d = m5_clear, h = cell_z0 + 2);
            translate([0, y, -1]) cylinder(d = m5_head_d, h = m5_seat + 1);
        }
        translate([-rib_w/2 - 1, rib_notch_y - rib_notch[0]/2, floor_t - eps])               // v10: cable passage
            cube([rib_w + 2, rib_notch[0], rib_notch[1] + eps]);
        if (nau)  translate([nau_c[0], nau_c[1], 0]) pcb_reliefs(nau_b, nau_hooks, hook_t);
        if (mux)  translate([mux_c[0], mux_c[1], 0]) pcb_reliefs(mux_b, mux_hooks, hook_t);
        if (xiao) usb_cut();                                       // v11: no hook on the XIAO any more, so no relief
    }
    if (aimants) for (p = mag_pos) translate([p[0], p[1], 0]) clip_hook(sign(p[0]));
    if (nau)  translate([nau_c[0], nau_c[1], 0]) pcb_hooks(nau_b, nau_hooks, pcb_bot + nau_t, hook_t);
    if (mux)  translate([mux_c[0], mux_c[1], 0]) pcb_hooks(mux_b, mux_hooks, pcb_bot + mux_t, hook_t);
}

// ---------------------------------------------------------------------
// LID — roof above the cell, flush skirt clipped onto the base lip
// ---------------------------------------------------------------------
module bead_mask() for (s = bead_segs) {
    if (s[0] == "-y") translate([s[1] - s[2]/2, -base_y_back - 1, 0]) cube([s[2], 8, 60]);
    if (s[0] == "+y") translate([s[1] - s[2]/2,  base_y_front - 7, 0]) cube([s[2], 8, 60]);
    if (s[0] == "-x") translate([-base_x/2 - 1, s[1] - s[2]/2, 0]) cube([8, s[2], 60]);
    if (s[0] == "+x") translate([ base_x/2 - 7, s[1] - s[2]/2, 0]) cube([8, s[2], 60]);
}
module capot() {
    d_in = -(wall_t - lip_t) + lid_fit;                                // inner face of the skirt
    difference() {
        union() {
            translate([0, 0, lid_zin]) linear_extrude(lid_roof) O2(0);                         // roof
            ring2(0, d_in, joint_z, lid_zin + eps);                                           // skirt
        }
        translate([0, (cale_y[0] + cale_y[1])/2, lid_zin - 1])                                // spacer passage
            rrect(14 + 2*cale_clear, cale_y[1] - cale_y[0] + 2*cale_clear, lid_roof + 2, 2);
    }
    intersection() {                                                   // clip beads
        difference() { ring2(d_in + eps, d_in - bead_d - lid_fit - 0.2, groove_z - 0.6, groove_z + 0.6);
                       frustumO(d_in, groove_z - 0.6, d_in - bead_d - lid_fit, groove_z);
                       frustumO(d_in - bead_d - lid_fit, groove_z, d_in, groove_z + 0.6); }
        bead_mask();
    }
}

// ---------------------------------------------------------------------
// TRAY, SPACER, MAT (unchanged except the spacer: 8 mm)
// ---------------------------------------------------------------------
module plateau() {
    difference() {
        union() {
            rrect(tray_x, tray_y, plate_t, 6);
            translate([0, 0, plate_t - eps]) difference() {
                rrect(tray_x, tray_y, rim_h, 6);
                translate([0, 0, -1]) rrect(tray_x - 2*rim_w, tray_y - 2*rim_w, rim_h + 2, max(1, jug_r - jug_clear));
                for (sx = [-1, 1], sy = [-1, 1])
                    translate([sx*tray_x/2 - (sx > 0 ? rim_notch : 1), sy*tray_y/2 - (sy > 0 ? rim_notch : 1), -1])
                        cube([rim_notch + 1, rim_notch + 1, rim_h + 2]);
            }
        }
        for (y = load_holes) {
            translate([0, y, -1]) cylinder(d = m4_clear, h = plate_t + 2);
            translate([0, y, plate_t - m4_cbore]) cylinder(d = m4_head_d, h = m4_cbore + 1);
        }
        translate([0, 0, -eps]) difference() {
            rrect(tray_x - 10, tray_y - 10, 2, 4);
            translate([0, 0, -1]) rrect(tray_x - 14, tray_y - 14, 4, 2);
        }
    }
}
module cale() {
    difference() {
        translate([0, cell_l/2 - pad_len/2 + 1, 0]) rrect(14, pad_len + 2, spacer_t, 2);
        for (y = load_holes) translate([0, y, -1]) cylinder(d = m4_clear, h = spacer_t + 2);
    }
}
// Print position: skin on the build plate, ribs up. At assembly, flipped: ribs against the tray.
module tapis() {
    n = floor((mat_x - 2*mat_edge) / mat_pitch) + 1;
    x0 = -(n - 1) * mat_pitch / 2;
    rrect(mat_x, mat_y, mat_skin, max(1, jug_r - jug_clear - mat_clear));
    for (i = [0 : n - 1])
        translate([x0 + i*mat_pitch - mat_rib_w/2, -mat_y/2 + mat_edge, mat_skin - eps])
            cube([mat_rib_w, mat_y - 2*mat_edge, mat_rib_h + eps]);
}

// ---------------------------------------------------------------------
// Visualization
// ---------------------------------------------------------------------
module tal220() {
    translate([-cell_s/2 + 1, -cell_l/2 + pot_zone[0], -pot_h]) cube([cell_s - 2, pot_zone[1] - pot_zone[0], pot_h + eps]);
    difference() {
        translate([-cell_s/2, -cell_l/2, 0]) cube([cell_s, cell_l, cell_s]);
        for (y = fix_holes)  translate([0, y, -1]) cylinder(d = fix_d,  h = cell_s + 2);
        for (y = load_holes) translate([0, y, -1]) cylinder(d = load_d, h = cell_s + 2);
        rotate([0, 90, 0]) translate([-cell_s/2, 0, -cell_s]) hull() {
            translate([0, -6, 0]) cylinder(d = 8, h = 2*cell_s);
            translate([0,  6, 0]) cylinder(d = 8, h = 2*cell_s);
        }
    }
}
module screw(d, l, head_d, head_h, up = true) {
    color("#3a3a3a") if (up) { translate([0, 0, -l]) cylinder(d = d, h = l); cylinder(d = head_d, h = head_h); }
    else { cylinder(d = d, h = l); translate([0, 0, -head_h]) cylinder(d = head_d, h = head_h); }
}
module jug() { color([1, 1, 1, 0.25]) translate([0, 0, plate_z1 + mat_t]) rrect(jug_l, jug_w, jug_h, jug_r); }
module cut(sec) {
    if (sec) intersection() { children(); translate([0, -300, -100]) cube([600, 600, 600]); }
    else children();
}
module nau_pcb() {
    z = pcb_bot;
    color("#1b1b1b") difference() {
        translate([-nau_b[0]/2, -nau_b[1]/2, z]) cube([nau_b[0], nau_b[1], nau_t]);
        for (p = nau_holes) translate([p[0], p[1], z - 1]) cylinder(d = nau_hole, h = 4, $fn = 20);
    }
    color("#3fae6a") translate([-nau_b[0]/2 - 0.2, -8.25, z + nau_t]) cube([7.8, 16.5, nau_comp]);   // 4-way terminal block, 3.81 pitch (measured)
    color("#f2f2f2") for (s = [-1, 1]) translate([-3, s > 0 ? nau_b[1]/2 - 4.3 : -nau_b[1]/2, z + nau_t]) cube([6, 4.3, 2.9]);
}
module mux_pcb() {
    z = pcb_bot;
    color("#c8202a") difference() {
        translate([-mux_b[0]/2, -mux_b[1]/2, z]) cube([mux_b[0], mux_b[1], mux_t]);
        for (p = mux_holes) translate([p[0], p[1], z - 1]) cylinder(d = mux_hole, h = 4, $fn = 20);
    }
    color("#f2f2f2") {
        for (y = mux_ch_y, s = [-1, 1]) translate([s > 0 ? mux_b[0]/2 - 4.7 : -mux_b[0]/2 + 0.5, y - 3, z + mux_t]) cube([4.2, 6, 2.9]);
        for (s = [-1, 1]) translate([-3, s > 0 ? mux_b[1]/2 - 4.7 : -mux_b[1]/2 + 0.5, z + mux_t]) cube([6, 4.2, 2.9]);
    }
}
module xiao_pcb() {
    z = xiao_bed;
    color("#1b1b1b") translate([-xiao_b[0]/2, -xiao_b[1]/2, z]) cube([xiao_b[0], xiao_b[1], xiao_t]);
    color("#c9cdd2") translate([-5.5, -6.5, z + xiao_t]) cube([13, 13, xiao_can_h]);
    color("#9aa0a6") translate([-xiao_b[0]/2 - usb_over, -usb_r[0]/2, z + xiao_t]) cube([7.5, usb_r[0], usb_r[1]]);
}

module assemblage(ex = 0, show_jug = true, sec = false) {
    color("#4f6d8a") cut(sec) socle();
    if (aimants) for (p = mag_pos) translate([p[0] + sign(p[0])*2*ex, p[1], 0]) magnet();
    if (nau)  translate([nau_c[0], nau_c[1], 0.6*ex])  nau_pcb();
    if (mux)  translate([mux_c[0], mux_c[1], 0.6*ex])  mux_pcb();
    if (xiao) translate([xiao_c[0], xiao_c[1], 0.6*ex]) xiao_pcb();
    if (xiao) color("#e0833a") cut(sec) translate([xiao_c[0], xiao_c[1], 1.2*ex]) verrou();      // v11
    color("#d8d8d8") cut(sec) translate([0, 0, cell_z0 + ex]) tal220();
    color("#c9a227", 0.55) cut(sec) translate([0, 0, 1.6*ex]) capot();
    color("#e0833a") cut(sec) translate([0, 0, cell_z1 + 2.2*ex]) cale();
    color("#9fb86a") cut(sec) translate([0, 0, plate_z0 + 3*ex]) plateau();
    color("#2f7f86") cut(sec) translate([0, 0, plate_z1 + mat_t + 4.5*ex]) mirror([0, 0, 1]) tapis();   // ribs down
    for (y = fix_holes) cut(sec) translate([0, y, m5_seat - ex]) screw(5, m5_len, 8.5, 5, up = false);
    for (y = load_holes) cut(sec) translate([0, y, plate_z1 - m4_cbore + 4*ex]) screw(4, m4_len, 7, 4, up = true);
    if (show_jug && ex == 0) jug();
}

// ---------------------------------------------------------------------
module flip(z) translate([0, 0, z]) mirror([0, 0, 1]) children();
if      (part == "assemblage") assemblage(show_jug = bidon);
else if (part == "eclate")     assemblage(ex = 25, show_jug = false);
else if (part == "coupe")      assemblage(show_jug = false, sec = true);
else if (part == "socle")      socle();
else if (part == "capot")      flip(lid_z1) capot();                 // roof on the build plate
else if (part == "plateau")    plateau();
else if (part == "cale")       cale();
else if (part == "tapis")      tapis();
else if (part == "test_aimant") test_aimant();
else if (part == "test_nau")   intersection() { socle(); translate([nau_c[0] - 16, nau_c[1] - 17, -1]) cube([32, 34, 30]); }
else if (part == "verrou")     linear_extrude(vr_w) verrou_profil();  // on its edge: profile flat, tooth drawn by the perimeters
else if (part == "test_xiao")  intersection() { socle(); translate([-base_x/2 - 1, xiao_y - 17, -1]) cube([30, 34, joint_z + 1]); }
else if (part == "test_cellule") intersection() { socle(); translate([-boss_w/2 - 1, -cell_l/2 - 3, -1]) cube([boss_w + 2, pad_len + 4, cell_z0 + cell_rail_h + 2]); }
