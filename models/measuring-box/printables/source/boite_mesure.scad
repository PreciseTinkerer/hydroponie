// =====================================================================
//  Measuring box — board D "sondes-atlas": i4 InterLink + EZO pH / EC / RTD + XIAO ESP32-C6
//  the author · 2026-10 · OpenSCAD 2021+
//
//  Parts (`part`): "assemblage" | "eclate" | "coupe" | "corps" | "lettres" | "couvercle" | "verrou" | "test_clips" | "test_clips_plats"
//                    "vue_corps" | "vue_i4" | "vue_couvercle" | "corps_place" | "lettres_place" | "couvercle_place" | "verrou_place" (checks)
//  Axes: X width (0 = outer face of the lid, +X toward the XIAO side wall),
//           Y depth (0 = front face, the SMA one; +Y toward the back, USB-C),
//           Z height (0 = underside, the magnet one).
//  The body prints with its +X side wall on the build plate, the lid with its outer face on the build plate.
// =====================================================================

part = "assemblage";
ref  = false;      // true: real boards in the views (ref/*.stl: i4, EZO, XIAO, taken from the manufacturers' STEP files, not supplied)

// ---------- Boards: i4 + EZO, measured on the STEP (original frame, mm) ----------
i4_x = [-35.10, 55.90];  i4_z = [-19.42, 33.58];      // PCB edges
i4_y_dos = -5.39;  pcb_t = 1.59;                      // face without components; thickness
i4_trous = [[-23.27, 29.58], [51.90, 29.58], [-23.27, -15.42], [51.90, -15.42]];  i4_trou_d = 3.0;
// Spacing 75.175 × 45.0 and Ø 3.0: confirmed by the Atlas STEP (i4.step, DipTrace, 02/10/2025), identical
// to the hundredth to the original model. The Atlas drawing (PDF) gives 73.4 × 45 and Ø 2.9: wrong.
sma_x = [-9.84, 7.94, 25.72, 43.50];                  // 17.78 pitch
sma_axe_y = -2.99;  sma_epaule_z = 33.50;             // barrel axis; shoulder of the square body (9.5 × 8)
sma_trou_d = 7.0;                                     // hole of the original box, 1/4"-36 barrel
sma_noms = ["EC", "pH", "Temp", "Libre"];            // slots 1 to 4 of the i4 (photo: EC, pH, RTD, empty), same order as sma_x
texte_t = 3.0;  texte_p = 1.0;  texte_police = "Liberation Sans:style=Bold";   // engraving above the SMAs
lettres_retrait = 0.4;                                // separate letters 0.4 below the face; they keep
                                                      // 0.6 thickness, more than one extrusion line (0.45): printable in a 2nd color
texte_dz = 7.5;                                       // center of the name above the barrel axis: 5/16" nut (Ø 9.2 across corners) + 1 mm
ezo_haut = 13.99;                                     // top of the EZOs above the component side
dessous_max = 1.61;                                   // SMA legs and pins under the PCB
// Right-angle I2C connectors (VCC GND SDA SCL), MISSING from both STEP files — only their pads are on the Atlas
// board (2.54 pitch, 3.83 and 3.99 mm from the edges). Overhangs: photo of 11/10 and Atlas drawing (103.4 overall).
// One at each short edge (original x), same position along the edge, component side.
//   x = -35.1: right-angle male pins, female Dupont toward the XIAO — at the BOTTOM of the tower
//   x = +55.9: right-angle female header, unused — at the TOP
i2c_z = [-10.92, -0.76];                              // extent of the housings along the edge (original z): pads of the Atlas STEP ± 1.27
i2c_haut = 2.54;                                      // height of the row above the component side
saillie_prise = 8;                                    // female header beyond the edge, measured on 11/10 (Atlas drawing: ~6.4)
saillie_dupont = 25;                                  // pins + Dupont housings + wire bend, measured on 11/10
// XIAO ESP32-C6 (measurements from the scale)
xiao_b = [21, 17.8];  xiao_t = 1.6;  xiao_can_h = 1.8;
usb_r = [8.94, 3.26];  usb_over = 1.3;  usb_clear = [0.5, 0.4];
usb_retrait = 0.5;                                    // plug face recessed from the rear face
xiao_stop_gap = 0.2;  xiao_stop_t = 2.5;

// ---------- Wall, clearances ----------
t_fl = 2;  t_av = 1.5;  t_ar = 2;  t_haut = 2;        // +X side wall, front, back, top
lid_t = 2;                                            // lid
jeu_bord = 1.75;                                      // rear PCB edge / wall: a hook or the lip fits there
jeu_haut = saillie_prise + 1.0;                       // top edge of the i4 / top — female I2C header
jeu_bas = saillie_dupont;                             // bottom edge of the i4 / underside — Dupont and wires toward the XIAO
jeu_sma = 0.3;                                        // SMA shoulder / inner front face
jeu_ezo = 1.0;                                        // top of the EZOs / lid
// i4 retention in the body: "pion" (ribbed pins) or "clip" (split pin, more fragile).
fix_i4 = "pion";
pion_type = "cotes";  pion_serrage = 0.08;            // "lisse" | "cotes" | "fendu"; interference per side in the hole
plot_h = fix_i4 == "pion" ? 2.5 : 6;                  // i4 standoffs: pin, above the legs under the board (1.61)
                                                      // + 0.9; flat clip, bottom of its groove (5.3) + 0.7
jeu_xiao_i4 = 1.0;                                    // rear edge of the i4 / XIAO stop
xiao_long = usb_retrait + usb_over + xiao_b[0] + xiao_stop_gap + xiao_stop_t;   // 25.5: from the rear face to the end of the stop
r_ext = 1;  r_int = 1;  chanf = 0.8;                  // profile fillets; chamfer of the X faces

// ---------- Magnets and screws underneath ----------
mag = [19, 9, 4.6];  mag_jeu = [0.5, 0.5, 0.4];  mag_peau = 0.6;  mag_toit = 1.2;
t_bas = mag_peau + mag[2] + mag_jeu[2] + mag_toit;    // 6.8 mm
mag_bord = 1.2;                                       // 3 magnets: at both ends of the underside (1.2 mm from the faces) and in the middle
// Clip tab in front of each magnet, dimensions from the scale: flat face 0.25 mm from the end
// of the magnet, 0.3 flat, 1.5 ramp toward the entry, 0.7 high, 5 wide, on the bottom of the pocket.
clip_w = 5;  clip_h = 0.7;  clip_gap = 0.25;
vis_d = 4.5;  vis_tete = 8.5;  vis_entraxe = 22;      // like the scale base; in the middle, without access hole

// ---------- XIAO ESP32-C6 + retainer: values from the scale, XIAO frame ----------
// XIAO frame (the scale one): x along the length (USB toward -x), y across, z from the outer
// face of the side wall. The side wall (2 mm) + a 2 mm pad recreate the 4 mm floor of the base.
xiao_pad = 2;  floor_t = t_fl + xiao_pad;
xiao_bed = floor_t + 1.4;
// Wall without slot around the plug (paroi_usb): the end of the PCB (1.3 mm behind the plug face)
// stays 0.3 mm in front of it, inside the box, and the B and R buttons do not touch it. The plug alone holds
// the USB end, in its hole; it is recessed by usb_retrait from the rear face.
paroi_usb = 1.0 + usb_retrait;
xiao_lit_x0 = t_ar - usb_over + 0.3;                   // start of the bed, 1 mm from the end of the PCB
usb_z = xiao_bed + xiao_t + usb_r[1]/2;
vr_x = 2.5;  vr_w = 6;  vr_wire = 2.5;  vr_post_t = 2.5;  vr_leg_t = 1.6;  vr_jeu = 0.1;
// The bar passes 5.85 mm above the PCB: room for the wires soldered to the pins under it
// (D4, D5). The central pad presses on the shield. No slot between bar and legs (vr_slot = 0):
// the legs only flex below the bar, free length 11.65.
vr_slot = 0;  vr_web_t = 1.6;  vr_pad_h = 4.0;  vr_bar_t = 4;  vr_pad_y = 10;  vr_pad_gap = 0.05;
vr_tooth = 1.0;  vr_tooth_z = 3.0;  vr_pocket_z = 1.0;
vr_haut = xiao_bed + xiao_t + xiao_can_h + vr_pad_gap + vr_pad_h + vr_bar_t;   // top of the retainer from the outside of the side wall: 16.85
vr_poche = xiao_b[1]/2 + vr_wire + vr_post_t + vr_jeu + vr_leg_t + vr_tooth + 0.4;  // outer edge of the pockets: 17.0

// ---------- i4: from the original frame to the box frame — (x, y, z) -> (-y + dx, -z + dy, x + dz) ----------
// Components toward the lid: the EZOs at jeu_ezo from it. Male pin edge (x = -35.1) at the bottom.
pcb_comp = lid_t + jeu_ezo + ezo_haut;                // component side
pcb_dos = pcb_comp + pcb_t;                           // back of the PCB, side wall side
i4_dx = pcb_dos + i4_y_dos;
i4_dy = t_av + jeu_sma + sma_epaule_z;
i4_dz = t_bas + jeu_bas - i4_x[0];
function bx(y) = -y + i4_dx;                          // box X of an original y
function by(z) = -z + i4_dy;                          // box Y of an original z
function bz(x) = x + i4_dz;                           // box Z of an original x
sma_X = bx(sma_axe_y);                                // barrel axis along X

// ---------- Outer dimensions (derived) ----------
// Width: the i4 and its EZOs on the lid side, then its standoffs.
// Depth: the i4 from the front face, then the XIAO behind its rear edge.
W = pcb_dos + plot_h + t_fl;                          // 23.1
D = by(i4_z[0]) + jeu_xiao_i4 + xiao_long;            // 81.2
H = bz(i4_x[1]) + jeu_haut + t_haut;                  // 133.8
echo(str("BOITE : ", W, " x ", D, " x ", H, " mm (L x P x H)"));
coupe_y = D - usb_retrait - usb_over - xiao_b[0]/2 - vr_x;          // plane of the "coupe" view: vertical, on the axis of the XIAO retainer
mag_y = [for (s = [-1, 0, 1]) D/2 + s*(D/2 - mag_bord - (mag[1] + mag_jeu[1])/2)];   // centers; long side along X, entry on the lid side
// Magnet in the middle of its 0.25 clearance between clip tab and bottom, entry on the lid side; the magnet stops at the bottom
// of the pocket. Shifted toward the side wall if needed, so the clip tab (ramp + 0.3 flat) stays in the body,
// without exceeding 0.6 mm of wall on the side wall side.
mag_x1 = min(W - 0.6, max(W/2 + mag[0]/2 + clip_gap/2, lid_t + 1.8 + clip_gap + mag[0]));
vis_pos = [for (s = [-1, 1]) [(lid_t + W)/2, D/2 + s*vis_entraxe/2]];   // (X, Y): in the middle of the underside

// ---------- Lid clipping, tabs ----------
lip_t = 1.2;  lip_h = 4;  lip_fit = 0.15;  bead_d = 0.4;   // lid beads
                                                           // (0.45 groove: the top of the bead stays 0.05 from its bottom)
groove_x = lid_t + lip_h/2;
bead_segs = [["haut", 18, 38], ["haut", 48, 68], ["bas", 15.5, 26.5], ["bas", 34, 52], ["bas", 58, 72],
             ["arriere", 20, 38], ["arriere", 50, 74], ["arriere", 86, 110]];   // [wall, start, end], outside the hooks
lang_jeu = 0.15;                                       // tabs under the SMA barrels

// ---------- i4 in the BODY: 4 standoffs under its back (ribbed pins, see fix_i4) ----------
// The standoffs start from the side wall and carry the back of the PCB at the 4 holes; the bottom rear one passes
// above the XIAO. The hooks start from the side wall, run along the PCB edge and catch on its component
// side. If the edge / wall clearance is narrow (< 3 mm, rear edge), a recess in the wall gives them
// room to bend out and the lid lip is interrupted in front of them.
plot_d = 5.5;  pion_d = i4_trou_d - 0.35;              // centering pin, 0.4 below the component side
// With the lid closed, 4 pressure pads come onto the component side around the holes (free zone:
// the screw heads of the original box were there). The board is held between them and the body standoffs.
plot_couv_jeu = 0.05;                                  // lid pad / component side (0 to clamp)
plots = [0, 1, 2, 3];
// fix_i4 = "clip" variant: CLIPS THROUGH THE HOLES. Each standoff is a tube;
// from its bore rises a pin split into two prongs, ending in a ramped head that goes through the
// Ø 3.0 hole and catches on the component side. The board is held between the rim of the tube and the head.
clip_pion_d = 2.8;  clip_fente = 0.9;  clip_ov = 0.30;     // pin, slot between prongs, head grip on the hole (per side)
clip_tete = 1.6;  clip_jeu = 0.1;                          // head length (0.4 straight + cone); head / component side clearance
clip_alesage = 3.5;  clip_prof = 3.5;                      // tube bore around the pin (Ø, depth): free length 4.4 mm
// test_clips test part: [grip, slot, bore depth, pin Ø, label].
clip_test = [[0.30, 0.9, 3.5, 2.8, "C"], [0.30, 1.0, 3, 2.8, "D"]];
// Test variant: SEPARATE CLIPS, PRINTED FLAT.
// Flat clip: (x, z) profile extruded over cp_t, printed lying down -> the prongs flex in the layer plane,
// along the lines. Dovetail foot slid sideways into a groove at the top of the standoff (groove bottom
// at the center), held by the board once in place. A broken clip is reprinted on its own.
// "Corner" head: the catches stick out past the edge of the hole at the clip faces (x = 1.27) by the
// grip; bent by the grip, they just fit, nothing is crushed. Slot = 2 × grip + 2 × margin: past
// the margin, the prongs touch (stop, even when pinched to remove).
cp_t = 1.6;                                            // clip thickness (print height)
cp_col = 2*sqrt(1.45^2 - (cp_t/2)^2);                  // 2.42: neck in the hole, corners in a 2.9 circle
cp_bord = sqrt((i4_trou_d/2)^2 - (cp_t/2)^2);          // 1.27: hole edge at the clip faces
cp_nez = 4;  cp_bout = 0.5;                            // nose above the shoulder (slope ~11°); width of the tips
cp_pied = 1.9;  cp_queue = 0.6;                        // half width of the foot; solid between the foot and the slot bottom
cp_jeu = 0.1;  cp_marge = 0.15;                        // foot and neck / groove clearance; slot margin beyond the grip
function cp_fente(p) = 2*p + 2*cp_marge;
// test_clips_plats test part: [grip, prong length under the catch, label]; notches at the bottom
// of the foot: 1 to 4 according to the order.
clip_plat_test = [[0.30, 5, "I"], [0.40, 5, "J"], [0.30, 4, "K"], [0.40, 4, "L"]];
crochets_bord = false;                                     // edge hooks, disabled
crochet_w = 3;  crochet_t = 1.2;  crochet_gap = 0.15;  crochet_ov = 0.55;  crochet_tete = 1.2;  crochet_creux = 0.6;
crochets = crochets_bord ? [["haut", 12], ["haut", 32.5], ["bas", 12], ["bas", 31], ["arriere", 80]] : [];
function bord_z(c) = c == "haut" ? bz(i4_x[1]) : bz(i4_x[0]);
function jeu_cote(c) = c == "haut" ? jeu_haut : c == "bas" ? jeu_bas : D - t_ar - by(i4_z[0]);
function crochet_serre(c) = jeu_cote(c) < 3;          // hook close to the wall: recess + lip cut

// ---------- XIAO placement ----------
// Plug at usb_retrait from the rear face; at the bottom, retainer pockets 0.5 mm above the underside wall.
// Behind the rear edge of the i4 (jeu_xiao_i4).
xiao_zc = t_bas + 0.5 + vr_poche;                      // 24.3
xiao_yc = D - usb_retrait - usb_over - xiao_b[0]/2;
x_mur = -(usb_retrait + usb_over + xiao_b[0]/2);                   // rear outer face, XIAO frame

$fn = 64;
eps = 0.01;

// =====================================================================
// Profile tools: 2D sketch in the (Y, Z) plane, extruded along X
module yz(x0, x1) multmatrix([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]]) linear_extrude(x1 - x0) children();
module ext2d(d = 0) offset(r = r_ext + d) offset(delta = -r_ext) square([D, H]);
cav = [D - t_av - t_ar, H - t_bas - t_haut];
module cav2d(d = 0) translate([t_av, t_bas]) offset(r = r_int + d) offset(delta = -r_int) square(cav);
module tranche(x, d) yz(x - eps/2, x + eps/2) cav2d(d);
module tranche_ext(x, d) yz(x - eps/2, x + eps/2) ext2d(d);
module xiao_frame() multmatrix([[0, 0, -1, W], [-1, 0, 0, xiao_yc], [0, 1, 0, xiao_zc], [0, 0, 0, 1]]) children();

// ---------------------------------------------------------------------
// XIAO — modules from the scale, except the pad and the channel of the lower leg
// ---------------------------------------------------------------------
module xiao_mount() {
    // bed set back 2 mm from the long sides: room for the castellated pin solder joints
    translate([-xiao_b[0]/2 + xiao_lit_x0, -xiao_b[1]/2 + 2, floor_t - eps]) cube([xiao_b[0] - 0.5 - xiao_lit_x0, xiao_b[1] - 4, xiao_bed - floor_t + eps]);
    // rear stop and side guides in a single U, 0.1 mm below the top of the PCB
    stop_x1 = xiao_b[0]/2 + xiao_stop_gap + xiao_stop_t;
    translate([xiao_b[0]/2 + xiao_stop_gap, -xiao_b[1]/2 - 1.65, floor_t - eps])
        cube([xiao_stop_t, xiao_b[1] + 3.3, xiao_bed + xiao_t - 0.1 - floor_t + eps]);
    for (sy = [-1, 1]) translate([8.8, sy > 0 ? xiao_b[1]/2 + 0.15 : -xiao_b[1]/2 - 1.65, floor_t - eps])
        cube([stop_x1 - 8.8, 1.5, xiao_bed + xiao_t - 0.1 - floor_t + eps]);
}
// 2 mm pad on the side wall (4 mm floor), narrow at the antenna end, which passes 1 mm from the end of the EZO-RTD.
module xiao_semelle() {
    x_in = x_mur + t_ar;
    translate([x_in - eps, -10.8, t_fl - eps]) cube([xiao_b[0]/2 + xiao_stop_gap + xiao_stop_t - x_in, 21.6, xiao_pad + eps]);   // ends with the stop
    translate([x_in - eps, -18.2, t_fl - eps]) cube([8.0 - x_in, 36.4, xiao_pad + eps]);
}
module usb_cut() {                                     // plug hole, flush
    translate([x_mur - 1, -(usb_r[0] + usb_clear[0])/2, usb_z - (usb_r[1] + usb_clear[1])/2]) cube([t_ar + 2, usb_r[0] + usb_clear[0], usb_r[1] + usb_clear[1]]);
    // pocket on the inner side, wall from t_ar to paroi_usb over the PCB width + 0.5 on each side,
    // from the top of the pad (1.4 mm below the PCB: underside solder joints) to 2.5 mm above the plug.
    translate([x_mur + paroi_usb, -xiao_b[1]/2 - 0.5, floor_t])
        cube([t_ar - paroi_usb + eps, xiao_b[1] + 1, usb_z + usb_r[1]/2 + 2.5 - floor_t]);
}
vr_can = xiao_bed + xiao_t + xiao_can_h;
vr_post_in = xiao_b[1]/2 + vr_wire;  vr_post_out = vr_post_in + vr_post_t;
vr_leg_in = vr_post_out + vr_jeu;    vr_leg_out = vr_leg_in + vr_leg_t;
vr_bar_z0 = vr_can + vr_pad_gap + vr_pad_h;  vr_top = vr_bar_z0 + vr_bar_t;
vr_leg_z0 = vr_tooth_z - 0.4 - 1.4;
module vr_cuts() for (sy = [-1, 1]) mirror([0, sy > 0 ? 0 : 1, 0]) {
    translate([vr_x - vr_w/2 - 0.3, vr_post_out, vr_pocket_z]) cube([vr_w + 0.6, vr_jeu + vr_leg_t + vr_tooth + 0.4, floor_t]);
    translate([vr_x - vr_w/2 - 0.3, vr_post_out - vr_tooth - 0.1, vr_pocket_z]) cube([vr_w + 0.6, vr_tooth + 0.2, vr_tooth_z - vr_pocket_z]);
    // leg channel above the floor.
    // It starts at floor_t: the ledge the tooth catches under (z 3 to 4) stays whole.
    translate([vr_x - vr_w/2 - 0.3, vr_post_out - vr_tooth - 0.1, floor_t - eps])
        cube([vr_w + 0.6, 2*vr_tooth + vr_jeu + vr_leg_t + 0.5, vr_top + 1 - floor_t]);
}
module zy_rect(z0, z1, y0, y1) translate([z0, y0]) square([z1 - z0, y1 - y0]);
module verrou_profil() {
    zy_rect(vr_bar_z0, vr_top, -(vr_leg_in - vr_slot + eps), vr_leg_in - vr_slot + eps);
    zy_rect(vr_can + vr_pad_gap, vr_bar_z0 + eps, -vr_pad_y/2, vr_pad_y/2);
    for (sy = [-1, 1]) mirror([0, sy > 0 ? 0 : 1]) {
        zy_rect(vr_top - vr_web_t, vr_top, vr_leg_in - vr_slot - eps, vr_leg_out);
        zy_rect(vr_leg_z0, vr_top - vr_web_t + eps, vr_leg_in, vr_leg_out);
        polygon([[vr_tooth_z, vr_leg_in + eps], [vr_tooth_z, vr_leg_in - vr_tooth],
                 [vr_tooth_z - 0.4, vr_leg_in - vr_tooth], [vr_leg_z0, vr_leg_in + eps]]);
    }
}
module verrou() translate([vr_x + vr_w/2, 0, 0]) rotate([0, -90, 0]) linear_extrude(vr_w) verrou_profil();

// ---------------------------------------------------------------------
// Clipping: V groove on the lid lip, beads on the inner face of the body
// ---------------------------------------------------------------------
module bead_mask() for (s = bead_segs) {
    if (s[0] == "haut")    translate([0, s[1], H - t_haut - 3]) cube([W, s[2] - s[1], 4]);
    if (s[0] == "bas")     translate([0, s[1], t_bas - 1]) cube([W, s[2] - s[1], 4]);
    if (s[0] == "arriere") translate([0, D - t_ar - 3, s[1]]) cube([W, 4, s[2] - s[1]]);
}
module bourrelets() intersection() {
    h = bead_d + lip_fit;
    difference() {
        yz(groove_x - 0.6, groove_x + 0.6) difference() { cav2d(eps); cav2d(-h - 0.2); }
        hull() { tranche(groove_x - 0.6, 0); tranche(groove_x, -h); }
        hull() { tranche(groove_x, -h); tranche(groove_x + 0.6, 0); }
    }
    bead_mask();
}
module gorge() difference() {
    yz(groove_x - 0.8, groove_x + 0.8) difference() { cav2d(1); cav2d(-lip_fit - 1); }
    hull() { tranche(groove_x - 0.8, -lip_fit); tranche(groove_x, -lip_fit - 0.45); }
    hull() { tranche(groove_x, -lip_fit - 0.45); tranche(groove_x + 0.8, -lip_fit); }
}

// ---------------------------------------------------------------------
// i4 HOOKS (body) — local frame (x, s, n): x along X, s along the PCB edge,
// n outward from that edge. Beam from the side wall to in front of the component side, ramped head.
// ---------------------------------------------------------------------
module cote_frame(cote, s) {
    if (cote == "haut")    multmatrix([[1, 0, 0, 0], [0, 1, 0, s], [0, 0, 1, bord_z(cote)], [0, 0, 0, 1]]) children();
    if (cote == "bas")     multmatrix([[1, 0, 0, 0], [0, 1, 0, s], [0, 0, -1, bord_z(cote)], [0, 0, 0, 1]]) children();
    if (cote == "arriere") multmatrix([[1, 0, 0, 0], [0, 0, 1, by(i4_z[0])], [0, 1, 0, s], [0, 0, 0, 1]]) children();
}
crochet_x0 = pcb_comp - 0.1 - crochet_tete;            // end of the ramp, lid side
module crochet(cote, s) cote_frame(cote, s) {
    translate([crochet_x0, -crochet_w/2, crochet_gap]) cube([W - t_fl - crochet_x0 + eps, crochet_w, crochet_t]);
    translate([0, crochet_w/2, 0]) rotate([90, 0, 0]) linear_extrude(crochet_w)          // head: flat face on the component side
        polygon([[pcb_comp - 0.1, crochet_gap + eps], [pcb_comp - 0.1, crochet_gap - crochet_ov], [crochet_x0, crochet_gap + eps]]);
}
module crochet_creux(cote, s) if (crochet_serre(cote)) cote_frame(cote, s)              // room to bend out
    translate([crochet_x0 - 0.7, -crochet_w/2 - 0.3, jeu_cote(cote) - eps]) cube([W - t_fl - crochet_x0 + 0.7, crochet_w + 0.6, crochet_creux + eps]);

// ---------------------------------------------------------------------
// LID — plate, clipped lip, tabs under the SMAs
// ---------------------------------------------------------------------
module levre2d() difference() {
    cav2d(-lip_fit);
    cav2d(-lip_fit - lip_t);
    translate([-1, -1]) square([t_av + lip_fit + lip_t + eps + 1, H + 2]);       // no lip against the front face
    for (c = crochets) if (crochet_serre(c[0])) {                                // nor in front of a tight hook
        if (c[0] == "haut")    translate([c[1] - crochet_w/2 - 1, H - t_haut - 4]) square([crochet_w + 2, 5]);
        if (c[0] == "bas")     translate([c[1] - crochet_w/2 - 1, t_bas - 1]) square([crochet_w + 2, 5]);
        if (c[0] == "arriere") translate([D - t_ar - 4, c[1] - crochet_w/2 - 1]) square([5, crochet_w + 2]);
    }
}
module couvercle() difference() {
    union() {
        hull() { tranche_ext(eps/2, -chanf); yz(chanf, lid_t) ext2d(); }                           // plate
        difference() { yz(lid_t - eps, lid_t + lip_h) levre2d(); gorge(); }                      // lip
        for (z = [for (x = sma_x) bz(x)]) translate([lid_t - eps, lang_jeu, z - sma_trou_d/2 + lang_jeu])
            cube([sma_X - sma_trou_d/2 - lang_jeu - lid_t + eps, t_av - lang_jeu, sma_trou_d - 2*lang_jeu]);   // tabs
        for (p = i4_trous) translate([lid_t - eps, by(p[1]), bz(p[0])]) rotate([0, 90, 0])      // pressure pads
            cylinder(d = plot_d, h = pcb_comp - plot_couv_jeu - lid_t + eps);
    }
    // recess at the end of the pressure pads: the clip head fits in it, the pad presses on the ring around the hole
    for (p = i4_trous) translate([pcb_comp - clip_jeu - clip_tete - 0.5, by(p[1]), bz(p[0])]) rotate([0, 90, 0])
        cylinder(d = i4_trou_d + 2*clip_ov + 0.6, h = clip_tete + 1, $fn = 32);
}
// Clip test part: a small piece of side wall and two standoffs at the spacing of the short side of the i4
// (45 mm), each with its variant (clip_test), label engraved next to it. A piece of the real board clips onto it.
module test_clips() {
    h = W - t_fl - pcb_dos;                                                            // same height as in the box
    difference() {
        translate([-6, -29, -t_fl]) cube([22, 58, t_fl]);
        for (k = [0, 1]) translate([5, (k - 0.5)*45, -0.6]) linear_extrude(1)
            text(clip_test[k][4], size = 5, font = texte_police, halign = "left", valign = "center");
    }
    for (k = [0, 1]) let (c = clip_test[k]) translate([0, (k - 0.5)*45, 0]) clip_plot(h, c[0], c[1], c[2], c[3]);
}
// Flat clip test part: plate with the 4 i4 holes (75.175 × 45), one grooved standoff per variant
// (clip_plat_test), groove open outward, label engraved toward the center. The 4 clips are
// lying on the build plate, each next to its standoff, outside the plate. Slide each clip into its standoff,
// lay the real board and clip one corner at a time.
module test_clips_plats() {
    h = W - t_fl - pcb_dos;
    ex = i4_trous[1][0] - i4_trous[0][0];  ey = i4_trous[0][1] - i4_trous[2][1];
    pos = [[-ex/2, ey/2], [ex/2, ey/2], [-ex/2, -ey/2], [ex/2, -ey/2]];
    difference() {
        translate([-ex/2 - 6, -ey/2 - 6, -t_fl]) cube([ex + 12, ey + 12, t_fl]);
        for (k = [0 : 3]) translate([pos[k][0] - sign(pos[k][0])*9, pos[k][1], -0.6]) linear_extrude(1)
            text(clip_plat_test[k][2], size = 5, font = texte_police, halign = "center", valign = "center");
    }
    for (k = [0 : 3]) let (c = clip_plat_test[k], s = sign(pos[k][0])) {
        translate([pos[k][0], pos[k][1], 0]) rotate([0, 0, -90*s]) plot_rainure(h, c[1]);
        translate([s*(ex/2 + 10), pos[k][1], -t_fl]) clip_plat_couche(c[0], c[1], k + 1);
    }
}

// ---------------------------------------------------------------------
// BODY — +X side wall, surround, XIAO + retainer, i4 (standoffs + hooks), magnets, screws
// ---------------------------------------------------------------------
module corps() union() { difference() {
    union() {
        difference() {
            hull() { yz(lid_t, W - chanf) ext2d(); tranche_ext(W - eps/2, -chanf); }
            yz(lid_t - 1, W - t_fl) cav2d();
        }
        bourrelets();
        xiao_frame() { xiao_semelle(); xiao_mount(); }
    }
    for (c = crochets) crochet_creux(c[0], c[1]);
    // lead-in chamfer of the lip
    hull() { tranche(lid_t - eps, 0.5); tranche(lid_t + 0.5, 0); }
    // SMA notches, open on the lid side (1.5 mm wall: 6 mm of thread outside, no counterbore)
    for (x = sma_x) translate([0, -1, bz(x)]) {
        translate([lid_t - 1, 0, -sma_trou_d/2]) cube([sma_X - lid_t + 1, t_av + 2, sma_trou_d]);
        translate([sma_X, 0, 0]) rotate([-90, 0, 0]) cylinder(d = sma_trou_d, h = t_av + 2);
    }
    // name of each connector, engraved above the barrel, centered on its axis
    noms(texte_p + 1);
    xiao_frame() { usb_cut(); vr_cuts(); }
    // magnets: pockets open on the lid side, magnet held by a clip tab (added below), like the scale
    for (y = mag_y) {
        translate([lid_t - 1, y - (mag[1] + mag_jeu[1])/2, mag_peau]) cube([mag_x1 - lid_t + 1, mag[1] + mag_jeu[1], mag[2] + mag_jeu[2]]);
        hull() {                                                                         // chamfered entry
            translate([lid_t - eps, y - (mag[1] + mag_jeu[1])/2 - 0.5, mag_peau - 0.5]) cube([eps, mag[1] + mag_jeu[1] + 1, mag[2] + mag_jeu[2] + 1]);
            translate([lid_t + 0.5, y - (mag[1] + mag_jeu[1])/2, mag_peau]) cube([eps, mag[1] + mag_jeu[1], mag[2] + mag_jeu[2]]);
        }
    }
    // screws: countersunk at 90° on the inner side (flush head), in the middle of the underside
    for (p = vis_pos) translate([p[0], p[1], 0]) {
        translate([0, 0, -1]) cylinder(d = vis_d, h = t_bas + 2);
        translate([0, 0, t_bas - (vis_tete - vis_d)/2]) cylinder(d1 = vis_d, d2 = vis_tete, h = (vis_tete - vis_d)/2 + eps);
    }
    // opening notch at the back, on the joint (screwdriver tip)
    translate([lid_t - eps, D - 1.5, H/2 - 5]) cube([1, 2, 10]);
  }
  for (c = crochets) crochet(c[0], c[1]);                // added after the recesses that clear them
  for (i = plots) let (p = i4_trous[i]) translate([W - t_fl, by(p[1]), bz(p[0])]) rotate([0, -90, 0])
      if (fix_i4 == "pion") pion_plot(plot_h, pion_type, pion_serrage);   // pin standoffs, from the side wall to the back of the i4
      else clip_plot(plot_h, clip_ov);                                     // clip standoffs
  for (y = mag_y) mag_ergot(y);
}
// Connector names, from the front face (y = 0) inward over ep, from y = texte_p (bottom of the engraving).
// ep = texte_p + 1: body engraving, through; ep = texte_p - lettres_retrait: LETTERS, separate body that
// fills the bottom of the engraving and stops 0.1 below the face ("lettres" part, another color in the same
// object with MMU or INDX; otherwise printed with the body in one go, the names read by the recess).
module noms(ep) for (i = [0 : len(sma_x) - 1]) translate([sma_X, texte_p, bz(sma_x[i]) + texte_dz]) rotate([90, 0, 0])
    linear_extrude(ep) text(sma_noms[i], size = texte_t, font = texte_police, halign = "center", valign = "center");
module lettres() noms(texte_p - lettres_retrait);
// Clip standoff, local frame: z = 0 on the bearing face (side wall), back of the board at z = h.
module clip_plot(h, ov, fente = clip_fente, prof = clip_prof, pion = clip_pion_d) {
    difference() {
        cylinder(d = plot_d, h = h);                                                   // tube
        translate([0, 0, h - prof]) cylinder(d = clip_alesage, h = prof + 1, $fn = 32);
    }
    zr = h + pcb_t + clip_jeu;                                                         // catch face of the head
    difference() {
        union() {
            translate([0, 0, h - prof - eps]) cylinder(d = pion, h = zr - (h - prof) + eps, $fn = 32);
            translate([0, 0, zr]) cylinder(d = i4_trou_d + 2*ov, h = 0.4, $fn = 32);
            translate([0, 0, zr + 0.4]) cylinder(d1 = i4_trou_d + 2*ov, d2 = pion - 0.6, h = clip_tete - 0.4, $fn = 32);
        }
        translate([-fente/2, -5, h - prof + 0.8]) cube([fente, 10, prof + pcb_t + clip_tete + 1]);   // slot
    }
}
// ---------- Pin standoff, same frame as clip_plot ----------
// The pin goes through the hole and sticks out pion_sail above the board, tip chamfered at 45° to thread it on.
// It does not bend (shear only): nothing to break. The board is clamped by the 4 lid pads;
// with the lid open, it holds by the pin interference:
//   lisse: Ø 2.8, 0.1 clearance per side — holds nothing, centers only;
//   cotes: core Ø 2.7 + 3 vertical ribs Ø 0.6 that bite pion_serrage into the hole (crushed when fitted);
//   fendu: Ø 3.0 + 2 × interference, split inside a bore of the standoff: the two halves clamp like a spring.
pion_sail = 1.5;
module pion_bout(d, z0, zt) {                                                          // shank + 45° chamfer
    translate([0, 0, z0 - eps]) cylinder(d = d, h = zt - z0 - 0.6 + eps, $fn = 32);
    translate([0, 0, zt - 0.6]) cylinder(d1 = d, d2 = d - 1.2, h = 0.6, $fn = 32);
}
module pion_plot(h, type, serrage) {
    zt = h + pcb_t + pion_sail;
    difference() {
        cylinder(d = plot_d, h = h);
        if (type == "fendu") translate([0, 0, h - 2]) cylinder(d = i4_trou_d + 0.5, h = 3, $fn = 32);   // bore: longer prongs
    }
    if (type == "lisse") pion_bout(i4_trou_d - 0.2, h, zt);
    if (type == "cotes") {
        pion_bout(i4_trou_d - 0.3, h, zt);
        for (a = [0, 120, 240]) rotate([0, 0, a]) translate([i4_trou_d/2 + serrage - 0.3, 0, 0]) {
            translate([0, 0, h - eps]) cylinder(d = 0.6, h = pcb_t + eps, $fn = 12);
            translate([0, 0, h + pcb_t]) cylinder(d1 = 0.6, d2 = 0.1, h = 0.6, $fn = 12);   // sloped lead-in
        }
    }
    if (type == "fendu") difference() {
        pion_bout(i4_trou_d + 2*serrage, h - 2, zt);
        translate([-0.4, -5, h - 1.2]) cube([0.8, 10, pcb_t + pion_sail + 2]);
    }
}

// ---------- Flat clip (test): profile in the (x, z) plane of the standoff, z = 0 on the bearing (back of the board) ----------
function cp_zs(L) = pcb_t + clip_jeu + 0.2 - L;                                       // slot bottom
function cp_zf1(L) = cp_zs(L) - cp_queue;                                              // top of the foot
function cp_zf0(L) = cp_zf1(L) - (cp_pied - cp_col/2) - 0.8;                           // bottom of the foot
// Foot + neck only (also used to cut the groove, with d = cp_jeu and the neck extended above the bearing)
module cp_pied2d(L, d = 0, haut = 0) offset(delta = d) polygon([
    [-cp_pied, cp_zf0(L)], [cp_pied, cp_zf0(L)], [cp_pied, cp_zf1(L) - (cp_pied - cp_col/2)], [cp_col/2, cp_zf1(L)],
    [cp_col/2, haut], [-cp_col/2, haut], [-cp_col/2, cp_zf1(L)], [-cp_pied, cp_zf1(L) - (cp_pied - cp_col/2)]]);
module clip_plat_profil(prise, L, encoches = 0) {
    zr = pcb_t + clip_jeu;  xb = cp_bord + prise;  f = cp_fente(prise);  zs = cp_zs(L);
    difference() {
        union() {
            cp_pied2d(L, 0, zr + eps);
            polygon([[-xb, zr], [xb, zr], [xb, zr + 0.4], [f/2 + cp_bout, zr + cp_nez],
                     [-(f/2 + cp_bout), zr + cp_nez], [-xb, zr + 0.4]]);                // catches + nose
        }
        translate([-f/2, zs + f/2]) square([f, zr + cp_nez - zs]);                     // slot
        translate([0, zs + f/2]) circle(d = f, $fn = 24);                              // rounded bottom
        for (i = [0 : encoches - 1]) translate([-1.2 + 0.8*i - 0.25, cp_zf0(L) - eps]) square([0.5, 0.4]);
    }
}
module clip_plat(prise, L, encoches = 0)                                               // upright, in place in the standoff
    rotate([90, 0, 0]) linear_extrude(cp_t, center = true) clip_plat_profil(prise, L, encoches);
module clip_plat_couche(prise, L, encoches = 0)                                        // lying on the build plate (z = 0)
    linear_extrude(cp_t) clip_plat_profil(prise, L, encoches);
// Grooved standoff, same frame as clip_plot. The groove (profile of the foot and neck + cp_jeu) goes through the head
// of the standoff along +y, from a bottom placed so that the clip, pushed fully in, is centered.
module plot_rainure(h, L) difference() {
    cylinder(d = plot_d, h = h);
    translate([0, plot_d, h]) rotate([90, 0, 0]) linear_extrude(plot_d + cp_t/2 + 0.05)
        cp_pied2d(L, cp_jeu, 1);
}
// Magnet clip tab (scale), on the bottom of the pocket, in front of the magnet
// The ramp starts at the earliest on the opening face (1.23 mm available: 0.93 ramp, ~37°).
module mag_ergot(y) {
    xf = mag_x1 - mag[0] - clip_gap;
    x0 = max(xf - 0.3 - 1.5, lid_t);
    translate([0, y + clip_w/2, 0]) rotate([90, 0, 0]) linear_extrude(clip_w)
        polygon([[xf, mag_peau - eps], [xf, mag_peau + clip_h], [xf - 0.3, mag_peau + clip_h], [x0, mag_peau - eps]]);
}

// ---------------------------------------------------------------------
// Real boards (STL taken from the original STEP) and magnets, for the views
// ---------------------------------------------------------------------
module i4_pose() multmatrix([[0, -1, 0, i4_dx], [0, 0, -1, i4_dy], [1, 0, 0, i4_dz], [0, 0, 0, 1]]) children();
// STEP XIAO: back of the PCB (y -5.86) on the bed, USB end (z 33.5) at usb_retrait + usb_over from the rear face, center x -49.5
module xiao_pose() multmatrix([[0, -1, 0, W - xiao_bed - 5.86], [0, 0, 1, D - usb_retrait - usb_over - 33.5], [-1, 0, 0, xiao_zc - 49.5], [0, 0, 0, 1]]) children();
module cartes() if (ref) {
    i4_pose() {
        color("#1f5f2f") import("ref/i4.stl");
        color("#d9a520") import("ref/ezo_ec.stl");
        color("#e07b20") import("ref/ezo_ph.stl");
        color("#c8442c") import("ref/ezo_rtd.stl");
    }
    color("#222222") i2c_conn();
}
// I2C connectors, reserved volumes (missing from the STEP), component side: insulating body on the board
// (2.5 mm from the edge), header or Dupont housings beyond the edge; at the bottom, the wire bend
// passes under the edge of the board toward the XIAO.
module i2c_conn() {
    y0 = by(i2c_z[1]);  y1 = by(i2c_z[0]);
    zh = bz(i4_x[1]);  zb = bz(i4_x[0]);
    translate([pcb_comp - 3, y0, zh - 2.5]) cube([3, y1 - y0, 2.5 + saillie_prise]);                     // top: female header
    translate([pcb_comp - i2c_haut, y0, zb - 15]) cube([i2c_haut, y1 - y0, 15 + 2.5]);                // bottom: Dupont
    translate([pcb_comp - 3, y0, zb - saillie_dupont]) cube([pcb_dos + 1.5 - (pcb_comp - 3), y1 - y0, saillie_dupont - 15 + eps]);   // bottom: bend
}
module xiao_carte() if (ref) color("#2f55c8") xiao_pose() import("ref/xiao.stl");
module aimants() color("#b8bcc4") for (y = mag_y) translate([mag_x1 - mag[0], y - mag[1]/2, mag_peau + mag_jeu[2]/2]) cube(mag);

module assemblage(ex = 0) {
    color("#4f6d8a", ex > 0 ? 0.55 : 1) corps();
    color("#f2f0e6") translate([0, -ex, 0]) lettres();
    xiao_carte();
    color("#e0833a") translate([-0.6*ex, 0, 0]) xiao_frame() verrou();
    translate([-1.2*ex, 0, 0]) cartes();
    translate([-1.8*ex, 0, 0]) aimants();
    translate([-2.6*ex, 0, 0]) color("#c9a227") couvercle();
}
module coupe() intersection() { assemblage(); translate([-1, coupe_y, -1]) cube([W + 2, D, H + 2]); }

// ---------------------------------------------------------------------
if      (part == "assemblage") assemblage();
else if (part == "eclate")     assemblage(ex = 25);
else if (part == "coupe")      coupe();
else if (part == "corps_place")     corps();                  // parts in place, for the checks
else if (part == "couvercle_place") couvercle();
else if (part == "verrou_place")    xiao_frame() verrou();
else if (part == "lettres_place")   lettres();
else if (part == "i4_place")       i4_pose() import("ref/i4.stl");          // 3D view (outils/vue3d.sh)
else if (part == "ezo_ec_place")    i4_pose() import("ref/ezo_ec.stl");
else if (part == "ezo_ph_place")    i4_pose() import("ref/ezo_ph.stl");
else if (part == "ezo_rtd_place")   i4_pose() import("ref/ezo_rtd.stl");
else if (part == "i2c_place")       i2c_conn();
else if (part == "xiao_place")      xiao_pose() import("ref/xiao.stl");
else if (part == "vue3d") {                                                  // dimensions read by vue3d.html (vue.json)
    echo(str("VUE boite=", [W, D, H]));
    echo(str("VUE i4=", [pcb_comp, pcb_dos]));
    echo(str("VUE pions=[\"", pion_type, "\", ", pion_serrage, ", ", plot_h, ", ", i4_trou_d, "]"));
    echo(str("VUE sma=", [len(sma_x), sma_x[1] - sma_x[0]]));
    echo(str("VUE sma_noms=", sma_noms));
    echo(str("VUE couvercle=", [lid_t, lip_h, bead_d]));
    echo(str("VUE verrou=", [xiao_can_h + vr_pad_gap + vr_pad_h, usb_retrait]));
    echo(str("VUE aimants=", [for (y = mag_y) [mag_x1 - mag[0]/2, y, mag_peau + mag_jeu[2]/2 + mag[2]/2]]));
    echo(str("VUE aimant_t=", mag));
    echo(str("VUE aimant_peau=", mag_peau));
    echo(str("VUE vis=", [len(vis_pos), vis_d, vis_entraxe]));
    echo(str("VUE coupes=", [xiao_zc, coupe_y, pcb_comp + pcb_t/2]));   // height (XIAO), depth (retainer), width (i4 PCB)
}
else if (part == "vue_corps")  { color("#4f6d8a") corps(); xiao_carte(); color("#e0833a") xiao_frame() verrou(); aimants(); }
else if (part == "vue_couvercle") color("#c9a227") couvercle();
else if (part == "vue_i4")     { color("#4f6d8a") corps(); xiao_carte(); color("#e0833a") xiao_frame() verrou(); cartes(); }
else if (part == "corps")      translate([0, 0, W]) rotate([0, 90, 0]) corps();        // +X side wall on the build plate
else if (part == "lettres")    translate([0, 0, W]) rotate([0, 90, 0]) lettres();      // same pose as the body: 2nd part of the same object
else if (part == "couvercle")  rotate([0, -90, 0]) couvercle();                         // outer face on the build plate
else if (part == "verrou")     linear_extrude(vr_w) verrou_profil();                    // on its edge, like the scale
else if (part == "test_clips") test_clips();                                            // plate down
else if (part == "test_clips_plats") test_clips_plats();                               // plate and clips flat
