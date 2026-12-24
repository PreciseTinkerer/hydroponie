// =====================================================================
//  Scale for a 5 L jug, with e-paper display — TAL220 load cell, NAU7802 ADC, XIAO ESP32-C6
//  A single shape: the sloped front carries a black/white WeAct 2.13" e-paper, on the short side opposite
//  the USB. Recessed flush lid, clipped; display slid between two cheeks; boards without screws.
//  Z stack: base -> fixed end | load end -> tray
//  OpenSCAD 2021+
//
//  Parts (`part`): "assemblage" | "eclate" | "coupe" | "socle" | "capot" | "plateau" | "cale"
//                    "verrou" | "test_aimant" | "test_nau" | "test_xiao" | "test_cellule"
//                    "test_ecran" (the front only, to validate the display) | "coupe_ecran"
//  Axes: X = left-right, Y = back(-) / front(+), Z = vertical.
//  The cell is centered at X=Y=0, LOAD end toward the FRONT (+Y).
// =====================================================================

part  = "assemblage";
bidon = true;
// PNG views: base and lid precomputed by render(), otherwise the OpenSCAD preview exceeds its
// normalization limit (100,000 elements) and outputs an empty image. Colors and transparency stay those of the preview.
png = false;
module lourd() if (png) render() children(); else children();
// Interference check from the source (part "inter"): two parts in place.
// Names: socle, capot, plateau, cellule, nau, xiao, verrou, ecran, aimants (same placements as the vue_*).
inter = ["socle", "nau"];

// ---------- Jug ----------
jug_l = 190;  jug_w = 130;  jug_h = 280;  jug_r = 15;  jug_clear = 2;

// ---------- TAL220 load cell (10 kg) ----------
cell_l = 80;  cell_s = 12.7;
hole_end = 5;  hole_pitch = 15;          // HTC datasheet: 5 / 15 / 40 / 15 / 5
fix_d = 5;  load_d = 4;                  // M5 on the base side (cable), M4 on the tray side
pad_len = 24;
pot_zone = [30, 49];  pot_h = 1.5;       // potting of the strain gauges under the cell
// Side rail on the fixed block, along the screwed section only (no effect on the reading)
cell_side_clear = 0.25;  cell_rail_t = 2.5;  cell_rail_h = 5;  cell_rail_ch = 0.6;   // clearance, thickness, height, lead-in chamfer
// A single rail, on the -X side (left, seen from above): the cell is pressed against it while tightening.
// It is also the side tightening pushes it toward: an M5 tightened from below turns clockwise
// seen from the head, so counterclockwise seen from above, and drags the cell by its threads; everything
// in front of the screw (toward +Y) moves toward -X, against the rail. Set 1 for the +X side.
cell_rail_side = -1;

// ---------- Vertical stack ----------
floor_t  = 4;      // solid floor of the base (one rib under the cell, see below)
gap      = 3;      // minimum clearance under the cell
cell_z0  = 16;     // underside of the cell

// Longitudinal rib under the cell, from the fixed block to the front wall. It stiffens the floor
// in the plane where the jug weight bends it. Top at `gap` below the gauge potting, i.e.
// 4.5 mm below the cell elsewhere: it never touches it, even at full load.
rib_w = 6;  rib_z1 = cell_z0 - pot_h - gap;      // width; top at Z 11.5
// The NAU7802 -> XIAO Qwiic cable runs under the cell: notch at the foot of the rib, placed far
// from the fixed block (where the rib works least) and in line with the XIAO (Y 6 to 24).
rib_notch_y = 20;  rib_notch = [12, 4];          // Y center; width along Y, height above the floor
                                                 // 12 mm: the display ribbon cable also passes there
spacer_t = 8;      // load spacer: 8 mm so the lid passes above the cell
plate_t  = 8;
rim_h = 12;  rim_w = 3;  rim_notch = 16;

// ---------- Base / enclosure ----------
base_x = 170;  base_y_back = 52;  base_y_front = 50;  base_r = 8;   // rear outline; extended toward +X by the front
boss_w = 22;  boss_len = 29;
wall_t   = 3.2;    // base wall
// No parting plane at mid-height: the walls go up to the roof (Z 31.7), the sloped front
// that carries the display takes the full width, and the lid becomes a recessed, flush LID.
// Seen from the side, the scale is a single part; the only joint is on top, under the tray.
// The lid sits in a rebate at the top of the walls and clips in with an inner skirt
// whose beads enter a groove cut in the inner face of the walls.
joint_z  = 13.5;   // only used for the height of test_xiao
reb_w    = 1.6;    // rebate: width taken from the wall, 1.6 mm of solid wall remains outside
lid_fit  = 0.15;   // lid / wall clearance
lid_roof = 2.0;
lid_gap_cell = 1.0;            // clearance between the top of the cell and the lid roof
jupe_h = 5;  jupe_t = 1.4;     // inner skirt of the lid: height below the roof, thickness
jupe_x1 = 88;                  // the skirt stops before the sloped front
groove_dz = 2.5;  groove_d = 0.6;   // groove: depth below the rebate; recess in the wall
bead_d   = 0.3;                // skirt bead (0.2 if too tight, 0.4 if too loose)
bead_segs = [["-y", -45, 30], ["-y", 35, 30], ["-y", 78, 16], ["+y", -45, 30], ["+y", 35, 30], ["+y", 78, 16],
             ["-x", -1, 30]];   // [side, position, length] of the clipped zones
cale_clear = 2;                // clearance around the spacer in the roof

// ---------- Magnets (side slots, clip tab) ----------
aimants = true;
mag_l = 19;  mag_w = 9;  mag_t = 4.6;
mag_clear = 0.5;  mag_zclear = 0.4;  mag_skin = 0.6;  mag_cap = 1.2;  mag_wall = 2;
// [X, Y, face where the slot opens]. The nose covers the +X side: the two magnets on that side
// come out on the long sides, same slot, same clip tab, same distance (17 mm) to their face.
mag_pos = [[-68, -41, "-x"], [-68, 39, "-x"], [68, -35, "-y"], [68, 33, "+y"]];
mouth_ch = 0.8;
clip_w = 5;  clip_h = 0.7;  clip_gap = 0.25;

// ---------- Clipped boards ----------
standoff = 3.5;                // underside of the NAU and Mux boards at floor_t + standoff
hook_w = 3;  hook_ov = 0.65;  hook_gap = 0.15;  hook_root = 1.0;  hook_head = 1.2;
hook_t = 1.3;                       // hook thickness
// Adafruit 4538 NAU7802 rev. B, rotated: terminal block toward -X, STEMMA QT toward ±Y, VIN..DRDY row toward +X
nau = true;
nau_c = [30.5, -24.75];  nau_b = [22.86, 25.4];  nau_t = 1.6;  nau_comp = 8.5;
nau_hole = 2.5;  nau_holes = [for (sx = [-1, 1], sy = [-1, 1]) [sx*17.78/2, sy*20.32/2]];
// [side, position, width] of the hooks: none. The board is held by its 4 ribbed pins (pcb_posts).
nau_hooks = [];
// SparkFun BOB-16784 v1.1 Qwiic Mux: long side along Y, 4 channels on each ±X side
mux = false;                    // no Mux: one XIAO per scale
mux_c = [-38, -20];  mux_b = [35.56, 54.61];  mux_t = 1.6;
mux_hole = 3.3;  mux_holes = [for (sx = [-1, 1], sy = [-1, 1]) [sx*30.48/2, sy*49.53/2]];
mux_ch_y = [-17.145, -6.985, 3.175, 13.335];
mux_hooks = [["-x", -12.065], ["-x", 8.255], ["+x", -12.065], ["+x", 8.255]];   // between the connectors
// XIAO ESP32-C6: long side along X, USB-C through the left wall
xiao = true;
xiao_b = [21, 17.8];  xiao_t = 1.6;  xiao_can_h = 1.8;     // 1.6 mm PCB; 3.4 mm overall, shield included
xiao_bed = floor_t + 1.4;                       // underside of the XIAO: bed lowered by 0.6 mm -> plug centered in the hole
// Stop against the end of the PCB opposite the USB: plugging in pushes the XIAO toward +X. It ends
// 0.1 mm below the top of the PCB (it only touches the edge, never the U.FL or the antenna).
xiao_stop_gap = 0.2;  xiao_stop_t = 2.5;        // PCB/stop clearance, thickness
// USB-C plug: the wall is thinned to paroi_usb (1.5) behind the XIAO by a pocket on the inner side, the
// plug is recessed by usb_retrait (0.5) from the outer face, and the end of the PCB stays 0.3 mm in front of
// the wall, inside the box. No slot: the B and R buttons, on either side of the plug, stay free.
// The plug alone holds the USB end, in its hole; the retainer holds the rest.
usb_retrait = 0.5;  paroi_usb = 1.0 + usb_retrait;
// RETAINER: cable pulled downward, the plug would lever on the edge of the hole and lift the opposite end.
// The retainer, a separate part, presses on the shield with a pad: the board is held between the bed and the pad,
// no pivot possible any more. Antenna end: stop and side guides only.
// U-shaped retainer: bar along Y above the shield, two legs that catch with a tooth in the wall
// of a pocket cut in the floor. It works in tension in its legs.
//  - 1.0 mm tooth (2.5 lines), clean with the 0.4 nozzle;
//  - PRINTED ON ITS EDGE: profile extruded along X, laid flat. The tooth is drawn by the perimeters,
//    and the legs flex in the layer plane (no delamination).
vr_x = 2.5;  vr_w = 6;                 // center along X (XIAO frame, shield from -5.5 to 7.5); profile thickness
vr_wire = 2.5;  vr_post_t = 2.5;       // wire passage; vr_post_t now only places the pocket wall
vr_leg_t = 1.6;  vr_jeu = 0.1;         // leg (4 lines); leg / pocket wall clearance
// Raised bar (vr_pad_h 4, 5.85 mm above the PCB): the soldered wires pass underneath.
vr_slot = 0;  vr_web_t = 1.6;          // slot between bar and leg (filled); web that attaches the leg at the top
vr_pad_h = 4.0;  vr_bar_t = 4;         // pad (the bar passes above the soldered wires); bar
vr_pad_y = 10;  vr_pad_gap = 0.05;     // pad on the shield: width, clearance
vr_tooth = 1.0;  vr_tooth_z = 3.0;     // tooth: depth, height of its catch face (in the pocket)
vr_pocket_z = 1.0;                     // pocket bottom: 1 mm of floor left under them
xiao_y = 15;
usb_r = [8.94, 3.26];  usb_over = 1.3;          // USB-C plug: width, height, overhang beyond the PCB
xiao_c = [-base_x/2 + usb_retrait + usb_over + xiao_b[0]/2, xiao_y];   // plug recessed by 0.5, PCB in front of the wall
xiao_lit_x0 = wall_t - usb_retrait - usb_over;   // the bed starts at the inner face of the wall (1.4 mm from the end of the PCB)
usb_clear = [0.5, 0.4];                         // total clearance of the plug hole (width, height)

// ---------- Display: black/white WeAct 2.13" e-paper, short +X side ----------
// The tray overhangs the +X side by 15 mm (X 85 -> 100): a display flat on the wall would be
// hidden as soon as you look at it from above. So the enclosure extends forward, over its full width, and
// ends with a SLOPED FACE that comes out from under the tray: the active area starts at X ~98,
// visible up to ~75° elevation. Under the tray, nothing goes above the roof (Z 31.7): 5 mm clearance unchanged.
// In plan view, the front keeps the 8 mm rounded corners of the outline: the slope cuts them into curved edges.
// HELD WITHOUT SCREWS: the module slides down the slope between two cheeks, one at each end, down to a
// bottom stop. Each cheek grips the PCB over 1 mm, front and back, outside the glass panel. With the lid in
// place, its front edge passes above the top edge of the module: it can no longer slide up.
// Printed with the base, floor on the build plate: the face leans 40°, the cheeks too, no support.
// Module (WeAct "Board Shape" drawing): 72 × 30 PCB, YRD0213 panel 59.2 × 29.2 × 1.0, active area
// 48.55 × 23.70 at 2.70 from the end opposite the ribbon cable and 2.75 from the long sides. Module frame: X from the
// end with the 2×4 holes (unused), Y from a long side, Z toward the panel.
ep_b = [72, 30];  ep_pcb_t = 1.6;              // PCB; measured thickness
ep_trous = [for (x = [2.8, 69.2], y = [2.8, 27.2]) [x, y]];   // M2 holes (view only: unused)
ep_verre_x = [6.45, 65.75];  ep_verre_t = 1.2; // panel on the PCB; panel + adhesive thickness
ep_aa = [9.15, 3.15, 48.55, 23.70];            // active area: X0, Y0, length, height
ep_conn = [19, 7, 25, 23, 4.5];                // 1.25 mm 8-pin connector on the back, plug included: X0, Y0, X1, Y1, height
// On the ribbon cable side, the PCB is notched from X 68.5 to 72 between Y ~7.5 and ~22.5: the cable wraps around the edge there.
// The cheek at that end only grips X 71 -> 72, so it passes empty in front of the notch.
ep_incl = 40;                                  // face sloped 40° from vertical: viewing at 50° elevation (validated)
nz_t = 2;                                      // thickness of the sloped face
nz_joue_t = 2.4;  nz_joue_p = 10;              // cheeks: thickness, depth behind the face
nz_xT = 95;                                    // top edge of the face (under the tray, which ends at X 100)
nz_s0 = 1.5;  nz_sB = 33;                      // along the slope from the edge: top edge of the PCB; bottom of the face
nz_jeu = 0.4;  nz_marge = 0.5;  nz_chanf = 1.4;  // PCB clearance to the cheeks; window margin and chamfer
nz_av = ep_verre_t + 0.3;                      // front of the PCB under the face: the panel stays 0.3 mm away, never bearing
nz_rail = 1.0;  nz_fente = 0.2;                // cheeks: grip on the PCB, slot clearance
nz_butee = 0.3;                                // clearance between the bottom edge of the PCB and the stop
nz_toit_jeu = 0.2;                             // clearance between the front edge of the lid and the face

// ---------- Hardware ----------
m5_clear = 5.5;  m5_head_d = 9.5;  m4_clear = 4.5;  m4_head_d = 8;  m4_cbore = 4.5;
// Four holes to screw down the base if needed (Ø4 wood screws or M4 countersunk), countersunk at 90°
// on the inner side. Symmetric about the center of the base (which is at Y = bc, not 0), away from the magnets,
// the NAU7802, the XIAO and its retainer, and the Qwiic cable path (Y 6 to 24 on the XIAO side).
socle_vis = [50, 35];  socle_vis_d = 4.5;  socle_vis_tete = 8.5;   // half spacing X, Y; hole; head Ø
m5_seat_engage = 10;  m5_len = 20;  m4_len = 20;    // M4x20 with the 8 mm spacer

$fn = 64;
eps = 0.01;

// ---------- Derived ----------
tray_x = jug_l + 2*jug_clear + 2*rim_w;   tray_y = jug_w + 2*jug_clear + 2*rim_w;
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
echo(str("USB : axe Z ", usb_z, " | prise en retrait de ", usb_retrait, " | paroi derrière le XIAO ", paroi_usb, " | circuit à ", usb_retrait + usb_over - paroi_usb, " mm de la paroi"));
groove_z = lid_zin - groove_dz;                            // lid groove, in the inner face of the walls
// Sloped face frame — u along the slope from the top edge, v = Y, w outward normal
ep_s = sin(ep_incl);  ep_c = cos(ep_incl);
nz_xB = nz_xT + nz_sB*ep_s;  nz_zB = lid_z1 - nz_sB*ep_c;  // bottom of the face = front end of the enclosure
ep_hdr = bc + ep_aa[0] + ep_aa[2]/2;                       // Y of the "2×4 holes" end: active area centered on the base
ep_w0 = -(nz_t + nz_av);                                   // w of the front of the PCB
nz_toit_x = nz_xT - nz_t/ep_c - nz_toit_jeu;               // front edge of the lid (under the top edge)
function ep_uv(p) = [nz_s0 + ep_b[1] - p[1], ep_hdr - p[0]];
echo(str("ECRAN : boîtier X ", -base_x/2, " -> ", nz_xB, " (", nz_xB + base_x/2, " mm, ", nz_xB - tray_x/2,
         " devant le plateau) | bas de face Z ", nz_zB, " | zone active dès X ",
         nz_xT + (nz_s0 + ep_b[1] - ep_aa[1] - ep_aa[3])*ep_s, " | couvercle jusqu'à X ", nz_toit_x));

// =====================================================================
module rrect(x, y, h, r) { linear_extrude(h) offset(r) square([x - 2*r, y - 2*r], center = true); }
// base outline offset by d (d < 0 inward), from X -85 to the bottom of the face, same rounded corners
module O2(d = 0) { translate([(nz_xB - base_x/2)/2, bc]) offset(r = d) offset(r = base_r)
    square([nz_xB + base_x/2 - 2*base_r, base_y_back + base_y_front - 2*base_r], center = true); }
module ring2(d_out, d_in, z0, z1) { translate([0, 0, z0]) linear_extrude(z1 - z0, convexity = 4) difference() { O2(d_out); O2(d_in); } }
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
// Slots described toward local +X, then turned toward their face; center -> face distance
function mag_rot(f) = f == "+x" ? 0 : f == "-x" ? 180 : f == "+y" ? 90 : -90;
function mag_out(p) = p[2] == "+x" ? base_x/2 - p[0] : p[2] == "-x" ? base_x/2 + p[0]
                    : p[2] == "+y" ? base_y_front - p[1] : p[1] + base_y_back;
module mag_at(p) translate([p[0], p[1], 0]) rotate([0, 0, mag_rot(p[2])]) children();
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
// NAU7802: RIBBED PINS —
// core Ø hole − 0.3, 3 ribs Ø 0.6 that bite pion_serrage into the hole (crushed when fitted), tip chamfered
// at 45° that sticks out pion_sail above the board to thread it on. They center and retain the board, without
// a hook. Too tight: pion_serrage 0.05; too loose: 0.12.
pion_serrage = 0.08;  pion_sail = 1.0;
module pcb_posts(holes, hole_d, post_d, pcb_t = 1.6, cotes = false) for (p = holes) translate([p[0], p[1], floor_t - eps]) {
    cylinder(d = post_d, h = standoff + eps);
    if (!cotes) cylinder(d = hole_d - 0.35, h = standoff + 1.2, $fn = 24);          // centering pin
    else {
        zt = standoff + pcb_t + pion_sail;
        cylinder(d = hole_d - 0.3, h = zt - 0.6, $fn = 32);
        translate([0, 0, zt - 0.6]) cylinder(d1 = hole_d - 0.3, d2 = hole_d - 1.5, h = 0.6, $fn = 32);
        for (a = [0, 120, 240]) rotate([0, 0, a]) translate([hole_d/2 + pion_serrage - 0.3, 0, standoff - eps]) {
            cylinder(d = 0.6, h = pcb_t + eps, $fn = 12);
            translate([0, 0, pcb_t]) cylinder(d1 = 0.6, d2 = 0.1, h = 0.6, $fn = 12);   // sloped lead-in
        }
    }
}

// XIAO: bed, two guides, hook on the antenna side; the USB-C plug goes through the wall
module xiao_mount() {
    // bed set back 2 mm from the long sides: room for the castellated pin solder joints
    // it starts at the inner face of the wall, 1.4 mm from the end of the PCB
    translate([-xiao_b[0]/2 + xiao_lit_x0, -xiao_b[1]/2 + 2, floor_t - eps]) cube([xiao_b[0] - 0.5 - xiao_lit_x0, xiao_b[1] - 4, xiao_bed - floor_t + eps]);
    // Rear stop and side guides joined into a single U around the antenna end.
    // Stop: against the PCB edge, 0.1 mm below its top (U.FL and antenna not touched).
    stop_x1 = xiao_b[0]/2 + xiao_stop_gap + xiao_stop_t;
    translate([xiao_b[0]/2 + xiao_stop_gap, -xiao_b[1]/2 - 1.65, floor_t - eps])
        cube([xiao_stop_t, xiao_b[1] + 3.3, xiao_bed + xiao_t - 0.1 - floor_t + eps]);
    // guides: past the last pin, outside the PCB, extended to the back of the stop
    for (sy = [-1, 1]) translate([8.8, sy > 0 ? xiao_b[1]/2 + 0.15 : -xiao_b[1]/2 - 1.65, floor_t - eps])
        cube([stop_x1 - 8.8, 1.5, xiao_bed + xiao_t - 0.1 - floor_t + eps]);   // same height as the stop
}
module usb_cut() {                                     // plug hole (recessed by usb_retrait) + pocket
    translate([-base_x/2 - 1, xiao_y - (usb_r[0] + usb_clear[0])/2, usb_z - (usb_r[1] + usb_clear[1])/2]) cube([wall_t + 2, usb_r[0] + usb_clear[0], usb_r[1] + usb_clear[1]]);
    // Pocket on the inner side: wall from wall_t to paroi_usb over the width
    // of the PCB + 0.5 on each side, from the top of the floor (1.4 mm below the PCB: underside solder joints) to 2.5 mm
    // above the plug. Nothing above the B and R buttons.
    translate([-base_x/2 + paroi_usb, xiao_y - xiao_b[1]/2 - 0.5, floor_t])
        cube([wall_t - paroi_usb + eps, xiao_b[1] + 1, usb_z + usb_r[1]/2 + 2.5 - floor_t]);
}

// XIAO RETAINER — pillars (base), notches (base), retainer (separate part). XIAO frame.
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
    // leg relief above the floor
    translate([vr_x - vr_w/2 - 0.3, vr_post_out - vr_tooth - 0.1, floor_t - eps])
        cube([vr_w + 0.6, 2*vr_tooth + vr_jeu + vr_leg_t + 0.5, vr_top + 1 - floor_t]);
}
// Retainer profile in the (Z, Y) plane — extruded along X for assembly, laid as is for printing.
module zy_rect(z0, z1, y0, y1) translate([z0, y0]) square([z1 - z0, y1 - y0]);
module verrou_profil() {
    zy_rect(vr_bar_z0, vr_top, -(vr_leg_in - vr_slot + eps), vr_leg_in - vr_slot + eps);      // bar
    zy_rect(vr_can + vr_pad_gap, vr_bar_z0 + eps, -vr_pad_y/2, vr_pad_y/2);                    // pad
    for (sy = [-1, 1]) mirror([0, sy > 0 ? 0 : 1]) {
        zy_rect(vr_top - vr_web_t, vr_top, vr_leg_in - vr_slot - eps, vr_leg_out);             // web
        zy_rect(vr_leg_z0, vr_top - vr_web_t + eps, vr_leg_in, vr_leg_out);                    // leg
        polygon([[vr_tooth_z, vr_leg_in + eps], [vr_tooth_z, vr_leg_in - vr_tooth],          // tooth: flat face on top
                 [vr_tooth_z - 0.4, vr_leg_in - vr_tooth], [vr_leg_z0, vr_leg_in + eps]]);   //        ramp underneath
    }
}
module verrou() translate([vr_x + vr_w/2, 0, 0]) rotate([0, -90, 0]) linear_extrude(vr_w) verrou_profil();

// Rail on one side of the cell only (cell_rail_side), along the full length of the fixed block.
// (X, Z) profile extruded along Y; lead-in chamfer at the top, on the cell side.
module cell_rails() for (s = [cell_rail_side]) mirror([s > 0 ? 0 : 1, 0, 0]) {
    x0 = cell_s/2 + cell_side_clear;  x1 = x0 + cell_rail_t;
    z0 = cell_z0 - eps;  z1 = cell_z0 + cell_rail_h;
    translate([0, -cell_l/2 - 2 + pad_len + 2, 0]) rotate([90, 0, 0]) linear_extrude(pad_len + 2)
        polygon([[x0, z0], [x1, z0], [x1, z1], [x0 + cell_rail_ch, z1], [x0, z1 - cell_rail_ch]]);
}

// ---------------------------------------------------------------------
// SLOPED FRONT: enclosure profile, face and window, module cheeks
// ---------------------------------------------------------------------
module nz_frame() multmatrix([[ep_s, 0, ep_c, nz_xT], [0, 1, 0, 0], [-ep_c, 0, ep_s, lid_z1], [0, 0, 0, 1]]) children();
module xz_extrude(y0, y1) translate([0, y1, 0]) rotate([90, 0, 0]) linear_extrude(y1 - y0) children();
// side profile of the enclosure: flat top at Z 31.7 up to the top edge, then the slope down to the bottom of the face
module corps_profil() polygon([[-base_x, -1], [nz_xB, -1], [nz_xB, nz_zB], [nz_xT, lid_z1], [-base_x, lid_z1]]);
module corps_coupe() xz_extrude(-2*base_y_back, 2*base_y_front) corps_profil();
// block in the module frame (X, Y, Z; Z toward the panel, 0 = front of the PCB), to call inside nz_frame()
module ep_box(xr, yr, zr) translate([nz_s0 + ep_b[1] - yr[1], ep_hdr - xr[1], ep_w0 + zr[0]])
    cube([yr[1] - yr[0], xr[1] - xr[0], zr[1] - zr[0]]);
// Cheeks: one at each end of the module, vertical plates attached to the face and the floor. Their slot,
// open at the top to engage the module and closed at the bottom by the stop, leaves 1 mm of cheek in front of and
// behind the PCB. [cheek Y0, Y1, slot Y0, Y1] — the slot grips the PCB by 1 mm.
module joues() {
    u_bas = nz_s0 + ep_b[1] + nz_butee;
    w_fente = ep_w0 - ep_pcb_t - nz_fente;
    for (j = [[ep_hdr - nz_rail, ep_hdr + nz_jeu + nz_joue_t, ep_hdr - nz_rail - 1, ep_hdr + nz_jeu],
              [ep_hdr - ep_b[0] - nz_jeu - nz_joue_t, ep_hdr - ep_b[0] + nz_rail, ep_hdr - ep_b[0] - nz_jeu, ep_hdr - ep_b[0] + nz_rail + 1]])
        difference() {
            translate([-20, j[0], -(nz_t + nz_joue_p)]) cube([nz_sB + 20, j[1] - j[0], nz_joue_p + 0.1]);
            translate([-21, j[2], w_fente]) cube([u_bas + 21, j[3] - j[2], ep_pcb_t + nz_fente]);
        }
}
// sloped face over the full width and cheeks, trimmed by the outline and the enclosure profile
module avant() intersection() {
    linear_extrude(lid_z1) O2(0);
    corps_coupe();
    nz_frame() {
        translate([-60, -2*base_y_back, -nz_t]) cube([120, 2*(base_y_back + base_y_front), nz_t + 1]);
        joues();
    }
}
// window: active area + margin, straight for 0.6 mm on the panel side then a 45° chamfer outward.
// At the top edge, this chamfer is almost vertical when printing: the window closes without a bridge.
module fenetre() nz_frame() {
    u0 = ep_uv([0, ep_aa[1] + ep_aa[3]])[0] - nz_marge;  u1 = ep_uv([0, ep_aa[1]])[0] + nz_marge;
    v0 = ep_uv([ep_aa[0] + ep_aa[2], 0])[1] - nz_marge;  v1 = ep_uv([ep_aa[0], 0])[1] + nz_marge;
    translate([u0, v0, -nz_t - 1]) cube([u1 - u0, v1 - v0, nz_t + 1 - nz_chanf + eps]);
    hull() {
        translate([u0, v0, -nz_chanf]) cube([u1 - u0, v1 - v0, eps]);
        translate([u0 - nz_chanf - 1, v0 - nz_chanf - 1, 1]) cube([u1 - u0 + 2*nz_chanf + 2, v1 - v0 + 2*nz_chanf + 2, eps]);
    }
}
module ep_module() nz_frame() {                        // WeAct module, shown in place
    color("#1b1b1b") difference() {
        ep_box([0, ep_b[0]], [0, ep_b[1]], [-ep_pcb_t, 0]);
        for (p = ep_trous) translate([ep_uv(p)[0], ep_uv(p)[1], ep_w0 - 2]) cylinder(d = 2.2, h = 4, $fn = 16);
        ep_box([68.5, ep_b[0] + 1], [7.5, 22.5], [-ep_pcb_t - 1, 1]);              // notch on the ribbon cable side
    }
    color("#bfbfb8") ep_box(ep_verre_x, [0.4, ep_b[1] - 0.4], [0, ep_verre_t]);
    color("#f4f4ee") ep_box([ep_aa[0], ep_aa[0] + ep_aa[2]], [ep_aa[1], ep_aa[1] + ep_aa[3]], [ep_verre_t - 0.05, ep_verre_t + 0.01]);
    color("#f2f2f2") ep_box([ep_conn[0], ep_conn[2]], [ep_conn[1], ep_conn[3]], [-ep_pcb_t - ep_conn[4], -ep_pcb_t]);
}
// Box bounded in X, to restrict a cut to the rear part (up to x1)
module jusqua_x(x1, z0 = -1, h = 80) translate([-base_x, -2*base_y_back, z0]) cube([base_x + x1, 2*(base_y_back + base_y_front), h]);

// ---------------------------------------------------------------------
// BASE — solid floor; walls up to the roof, sloped front, rebate and lid groove
// ---------------------------------------------------------------------
module socle() {
    difference() {
        union() {
            intersection() {                                                                  // floor and walls
                union() { linear_extrude(floor_t) O2(0); ring2(0, -wall_t, 0, lid_z1); }
                corps_coupe();
            }
            avant();                                                                          // face and cheeks
            translate([-boss_w/2, -cell_l/2 - 2, 0]) cube([boss_w, boss_len, boss_z1]);       // fixed block
            translate([-boss_w/2, -cell_l/2 - 2, 0]) cube([boss_w, pad_len + 2, cell_z0]);
            cell_rails();                                                                     // side rail
            translate([-rib_w/2, -cell_l/2 - 2 + boss_len - eps, 0])                         // rib under the cell
                cube([rib_w, base_y_front - wall_t - (-cell_l/2 - 2 + boss_len) + 2*eps, rib_z1]);
            if (aimants) for (p = mag_pos) mag_at(p) mag_pad(1, mag_out(p));
            if (nau)  translate([nau_c[0], nau_c[1], 0]) pcb_posts(nau_holes, nau_hole, 4.6, nau_t, cotes = true);   // ribbed
            if (mux)  translate([mux_c[0], mux_c[1], 0]) pcb_posts(mux_holes, mux_hole, 6.3);
            if (xiao) translate([xiao_c[0], xiao_c[1], 0]) xiao_mount();
        }
        if (xiao) translate([xiao_c[0], xiao_c[1], 0]) vr_cuts();                           // retainer pockets and notches
        fenetre();
        // Under the face, the front wall is only as thick as the face (2 mm, not 3.2): the bottom of the
        // panel passes 1 mm from its inner face. Straight part only, the rounded corners stay solid.
        // Behind the face only: without this limit, the cut went through it as a groove under the window.
        intersection() {
            translate([nz_xB - wall_t - 0.1, bc - (base_y_back + base_y_front)/2 + base_r, floor_t])
                cube([wall_t + 0.1 - nz_t, base_y_back + base_y_front - 2*base_r, lid_z1]);
            nz_frame() translate([-60, -2*base_y_back, -50]) cube([120, 2*(base_y_back + base_y_front), 50 - nz_t]);
        }
        // Rebate = the exact place of the lid roof; 1.6 mm of solid wall remains outside
        intersection() { jusqua_x(nz_toit_x + nz_toit_jeu, lid_zin); linear_extrude(lid_z1 + 1) O2(-(wall_t - reb_w)); }
        // V groove in the inner face of the walls, and lead-in chamfer at the edge of the rebate
        intersection() {
            jusqua_x(jupe_x1 + 2);
            union() {
                intersection() {
                    ring2(-wall_t + groove_d, -wall_t - 1, groove_z - 0.8, groove_z + 0.8);
                    union() { frustumO(-wall_t, groove_z - 0.8, -wall_t + groove_d, groove_z);
                              frustumO(-wall_t + groove_d, groove_z, -wall_t, groove_z + 0.8); }
                }
                intersection() {
                    ring2(-wall_t + 0.6, -wall_t - 1, lid_zin - 0.6, lid_zin + eps);
                    frustumO(-wall_t, lid_zin - 0.6, -wall_t + 0.6, lid_zin + eps);
                }
            }
        }
        if (aimants) for (p = mag_pos) mag_at(p) mag_slot(1, mag_out(p));
        for (sx = [-1, 1], sy = [-1, 1]) translate([sx*socle_vis[0], bc + sy*socle_vis[1], 0]) {   // base mounting holes
            translate([0, 0, -1]) cylinder(d = socle_vis_d, h = floor_t + 2);
            translate([0, 0, floor_t - (socle_vis_tete - socle_vis_d)/2]) cylinder(d1 = socle_vis_d, d2 = socle_vis_tete, h = (socle_vis_tete - socle_vis_d)/2 + eps);
        }
        for (y = fix_holes) {                                                                // M5 from below
            translate([0, y, -1]) cylinder(d = m5_clear, h = cell_z0 + 2);
            translate([0, y, -1]) cylinder(d = m5_head_d, h = m5_seat + 1);
        }
        translate([-rib_w/2 - 1, rib_notch_y - rib_notch[0]/2, floor_t - eps])               // cable passage
            cube([rib_w + 2, rib_notch[0], rib_notch[1] + eps]);
        if (nau)  translate([nau_c[0], nau_c[1], 0]) pcb_reliefs(nau_b, nau_hooks, hook_t);
        if (mux)  translate([mux_c[0], mux_c[1], 0]) pcb_reliefs(mux_b, mux_hooks, hook_t);
        if (xiao) usb_cut();                                       // no hook on the XIAO, so no relief
    }
    if (aimants) for (p = mag_pos) mag_at(p) clip_hook(1);
    if (nau)  translate([nau_c[0], nau_c[1], 0]) pcb_hooks(nau_b, nau_hooks, pcb_bot + nau_t, hook_t);
    if (mux)  translate([mux_c[0], mux_c[1], 0]) pcb_hooks(mux_b, mux_hooks, pcb_bot + mux_t, hook_t);
}

// ---------------------------------------------------------------------
// LID — recessed in the rebate, flush, clipped by an inner skirt
// ---------------------------------------------------------------------
module bead_mask() for (s = bead_segs) {
    if (s[0] == "-y") translate([s[1] - s[2]/2, -base_y_back - 1, 0]) cube([s[2], 8, 60]);
    if (s[0] == "+y") translate([s[1] - s[2]/2,  base_y_front - 7, 0]) cube([s[2], 8, 60]);
    if (s[0] == "-x") translate([-base_x/2 - 1, s[1] - s[2]/2, 0]) cube([8, s[2], 60]);
}
module capot() {
    d_j = -wall_t - lid_fit;                                           // outer face of the skirt
    difference() {
        union() {
            translate([0, 0, lid_zin]) linear_extrude(lid_roof) intersection() {      // roof, sitting in the rebate
                O2(-(wall_t - reb_w) - lid_fit);
                translate([-base_x, -2*base_y_back]) square([base_x + nz_toit_x, 2*(base_y_back + base_y_front)]);
            }
            intersection() { ring2(d_j, d_j - jupe_t, lid_zin - jupe_h, lid_zin + eps); jusqua_x(jupe_x1); }   // skirt
        }
        translate([0, (cale_y[0] + cale_y[1])/2, lid_zin - 1])                                // spacer passage
            rrect(14 + 2*cale_clear, cale_y[1] - cale_y[0] + 2*cale_clear, lid_roof + 2, 2);
    }
    intersection() {                                                   // beads, outward, in the groove
        ring2(d_j + lid_fit + bead_d, d_j - 0.3, groove_z - 0.6, groove_z + 0.6);
        union() { frustumO(d_j, groove_z - 0.6, d_j + lid_fit + bead_d, groove_z);
                  frustumO(d_j + lid_fit + bead_d, groove_z, d_j, groove_z + 0.6); }
        bead_mask();
    }
}

// ---------------------------------------------------------------------
// TRAY, SPACER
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
module jug() { color([1, 1, 1, 0.25]) translate([0, 0, plate_z1]) rrect(jug_l, jug_w, jug_h, jug_r); }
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
    color("#4f6d8a") cut(sec) lourd() socle();
    translate([-1.6*ex*ep_s, 0, 1.6*ex*ep_c]) ep_module();       // exploded along the slope, in the assembly direction
    if (aimants) for (p = mag_pos) mag_at(p) translate([2*ex, 0, 0]) magnet();
    if (nau)  translate([nau_c[0], nau_c[1], 0.6*ex])  nau_pcb();
    if (mux)  translate([mux_c[0], mux_c[1], 0.6*ex])  mux_pcb();
    if (xiao) translate([xiao_c[0], xiao_c[1], 0.6*ex]) xiao_pcb();
    if (xiao) color("#e0833a") cut(sec) translate([xiao_c[0], xiao_c[1], 1.2*ex]) verrou();
    color("#d8d8d8") cut(sec) translate([0, 0, cell_z0 + ex]) tal220();
    color("#c9a227", 0.55) cut(sec) translate([0, 0, 1.6*ex]) lourd() capot();
    color("#e0833a") cut(sec) translate([0, 0, cell_z1 + 2.2*ex]) cale();
    color("#9fb86a") cut(sec) translate([0, 0, plate_z0 + 3*ex]) plateau();
    for (y = fix_holes) cut(sec) translate([0, y, m5_seat - ex]) screw(5, m5_len, 8.5, 5, up = false);
    for (y = load_holes) cut(sec) translate([0, y, plate_z1 - m4_cbore + 4*ex]) screw(4, m4_len, 7, 4, up = true);
    if (show_jug && ex == 0) jug();
}

// ---------------------------------------------------------------------
// Each part in place in the source frame: 3D view (vue_*) and interference check (inter).
module piece(n) {
    if      (n == "socle")   socle();
    else if (n == "capot")   capot();
    else if (n == "plateau") { translate([0, 0, plate_z0]) plateau(); translate([0, 0, cell_z1]) cale(); }
    else if (n == "cellule") { translate([0, 0, cell_z0]) tal220();
                               for (y = fix_holes) translate([0, y, m5_seat]) screw(5, m5_len, 8.5, 5, up = false);
                               for (y = load_holes) translate([0, y, plate_z1 - m4_cbore]) screw(4, m4_len, 7, 4, up = true); }
    else if (n == "nau")     translate([nau_c[0], nau_c[1], 0]) nau_pcb();
    else if (n == "xiao")    translate([xiao_c[0], xiao_c[1], 0]) xiao_pcb();
    else if (n == "verrou")  translate([xiao_c[0], xiao_c[1], 0]) verrou();
    else if (n == "ecran")   ep_module();
    else if (n == "aimants") for (p = mag_pos) mag_at(p) magnet();
    else echo(str("PIECE INCONNUE ", n));
}
module flip(z) translate([0, 0, z]) mirror([0, 0, 1]) children();
if      (part == "assemblage") assemblage(show_jug = bidon);
else if (part == "eclate")     assemblage(ex = 25, show_jug = false);
else if (part == "coupe")      assemblage(show_jug = false, sec = true);
else if (part == "socle")      socle();
// FLIPPED (180° rotation about X), certainly not mirrored: the lid is not symmetric
// front/back, its mirror would put the spacer opening on the wrong side.
else if (part == "capot")      translate([0, 0, lid_z1]) rotate([180, 0, 0]) capot();   // roof on the build plate
else if (part == "plateau")    plateau();
else if (part == "cale")       cale();
else if (part == "test_aimant") test_aimant();
else if (part == "test_nau")   intersection() { socle(); translate([nau_c[0] - 16, nau_c[1] - 17, -1]) cube([32, 34, 30]); }
else if (part == "verrou")     linear_extrude(vr_w) verrou_profil();  // on its edge: profile flat, tooth drawn by the perimeters
else if (part == "test_xiao")  intersection() { socle(); translate([-base_x/2 - 1, xiao_y - 17, -1]) cube([30, 34, joint_z + 1]); }
else if (part == "inter")        intersection() { piece(inter[0]); piece(inter[1]); }
// 3D view: meshes in place, source frame; dimensions as "VUE key=value"
else if (part == "vue_socle")    piece("socle");
else if (part == "vue_capot")    piece("capot");
else if (part == "vue_plateau")  piece("plateau");
else if (part == "vue_cellule")  piece("cellule");
else if (part == "vue_nau")      piece("nau");
else if (part == "vue_xiao")     piece("xiao");
else if (part == "vue_verrou")   piece("verrou");
else if (part == "vue_ecran")    piece("ecran");
else if (part == "vue_aimants")  piece("aimants");
else if (part == "vue3d") {
    echo(str("VUE version=\"E1\""));
    echo(str("VUE boite=", [nz_xB + base_x/2, base_y_back + base_y_front, lid_z1]));
    echo(str("VUE origine=", [-base_x/2, bc]));                          // rear left corner of the enclosure, centered in Y
    echo(str("VUE plateau=", [tray_x, tray_y, plate_z0, plate_z0 - lid_z1]));
    echo(str("VUE face=", [ep_incl, nz_xB - tray_x/2, nz_zB, nz_xT]));
    echo(str("VUE ecran=", [ep_b[0], ep_b[1], ep_pcb_t, ep_aa[2], ep_aa[3]]));
    echo(str("VUE joues=", [nz_rail, nz_fente, ep_hdr - 0.5]));
    echo(str("VUE nau=", [len(nau_holes), nau_hole, pion_serrage, len(nau_hooks)]));
    echo(str("VUE couvercle=", [lid_roof, jupe_h, len(bead_segs), bead_d]));
    echo(str("VUE aimants=", len(mag_pos)));
    echo(str("VUE bidon=", [jug_l, jug_w, jug_h, plate_z1]));
}
// Display fit, before the whole base. Face, window, cheeks and stop, over the width of the cheeks
// plus 2 mm: without the sides of the enclosure or its rounded corners, which teach nothing about the fit.
else if (part == "test_ecran") intersection() {
    socle();
    y0 = ep_hdr - ep_b[0] - nz_jeu - nz_joue_t - 2;  y1 = ep_hdr + nz_jeu + nz_joue_t + 2;
    translate([79, y0, -1]) cube([nz_xB - 78, y1 - y0, lid_z1 + 2]); }
else if (part == "coupe_ecran") intersection() { assemblage(show_jug = false); translate([0, -300, -100]) cube([600, 300 + bc, 600]); }
else if (part == "test_cellule") intersection() { socle(); translate([-boss_w/2 - 1, -cell_l/2 - 3, -1]) cube([boss_w + 2, pad_len + 4, cell_z0 + cell_rail_h + 2]); }
