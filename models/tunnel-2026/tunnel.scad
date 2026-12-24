// =====================================================================
//  Tunnel — bucket growing tunnel of the hydroponic system
//  v1 (2026-11-15) — FAITHFUL copy of the author's original assembly (ref/Tunnel_v1.0.STEP, exported on 14/11/2026 at 22:36):
//    - 70 × 35 timber frame: 4 posts of 1685, top and bottom rails of 2000, 2 bottom cross members, ridge beam
//      at 2282, 4 rafters; 10 bucket shelves (5 per side, 400 pitch) edged with cleats
//    - Ø 2 netting at 50 pitch: 2 sides of 2000 × 1000 and a 2000 × 2000 roof bent into an R 600 half circle
//    - 2 Ø 50 × 2000 collector pipes laid on the shelves, drilled under each bucket, and HT-50 return to the 30 L tub
//      (sump), topped by a closed 10 L tub
//    - bucket lid in two identical halves that interlock, dripper ring, foam cup insert
//    Differences from the STEP: all 10 shelves equipped (bucket, lid, insert), the insert put back in the lid neck
//    - bucket: Bato 30 × 25 bucket, missing from the assembly, taken from its original part (ref/dutch_bucket.STEP, 15/11/2026)
//  the author · 2026-11 · OpenSCAD 2021+ (recommended render: development version, --backend=manifold)
//
//  Parts (`part`): "assemblage"
//                    "ossature" | "grillage" (assembly frame)
//                    "collecteur" | "couvercle" | "couvercle_b" | "goutteur" | "insert" | "seau" (each in its own
//                    frame, the STEP one: fidelity checks)
//                    "<part>_place" (assembly frame: 3D view, interference checks), "couvercle_b_place"
//                    (second half), "puisard_place" | "evacuation_place" (purchased parts), "fils" (list of the
//                    netting wires, for outils/fidelite_grillage.py), "vue3d" (dimensions), "inter" (intersection of parts
//                    pa and pb: outils/interferences.sh)
//  Assembly frame: the STEP one — X along the tunnel (+X: sump side), Y up (ground at y 0), Z
//  across. Origin on the ground, in the middle of the tunnel.
// =====================================================================

part = "assemblage";
ref  = true;       // purchased parts (Utz Rako tubs, HT-50 elbows and pipes) in the assembly: ref/*.3mf

$fa = 1;  $fs = 0.2;
fa_toit = 0.5;     // angular step of the bent wires (R 600: 0.006 chord)
e = 0.01;          // boolean overlap

// ---------- Frame (70 × 35 timber) ----------
l_tunnel = 2000;                 // X ±1000
b_l = 70;  b_e = 35;             // timber cross-section
z_ext = 597;                     // outer face of the posts (Z ±597); bottom rails laid outside, up to ±632
h_montant = 1685;                // posts from the ground to 1685, half-lap notched at the top for the top rail (Y 1615 to 1685)
y_lisse_basse = 155;             // bottom rails from Y 155 to 225: the shelves rest on them
z_traverse = 580;                // bottom cross members: Z ±580, on the ground, against the inner face of the posts
y_faitiere = 2212;               // ridge beam from Y 2212 to 2282, Z ±17.5
x_chevron = 600;                 // rafters: X ±(600 to 635), from the outer corner of the top rail (Z ∓597, Y 1685)
                                 // to the top of the ridge beam (Z ∓17.5, Y 2282), notched over the rail and under the ridge beam
// Shelves: 145 × 18 × 290 on the bottom rails (Y 225 to 243, Z ±(475 to 765)), edged with 2 cleats of 145 × 50 × 18
x_tablettes = [-800, -400, 0, 400, 800];
l_tab = 145;  e_tab = 18;  z_tab = [475, 765];  h_taquet = 50;

// ---------- Netting: Ø 2 wires at 50 pitch ----------
r_fil = 1;  pas = 50;
z_gril = 600;                    // axis of the vertical side wires and of the feet of the bent wires
dz_lon = 1.95;                   // longitudinal wires 1.95 inward (0.05 overlap with the others)
y_cote = 623;                    // sides: vertical wires from Y 623 to 1623, 21 longitudinal wires
y_toit = 1625;                   // roof: bent wires from Y 1625 (straight feet, then R 600 half circle)
r_toit = 600;
y_arc = y_toit + 1000 - r_toit * PI / 2;   // 1682.52: 1000 of wire from the foot to the top, i.e. 20 pitches

// ---------- Collector pipes (own frame: X axis, pipe center) ----------
r_coll = 25;  ep_coll = 1.5;  r_trou_coll = 10;
pl_collecteurs = [[50, 268, 502], [50, 268, -502]];   // laid on the shelves (Y 243), offset by 50 toward +X
x_trous_coll = [for (x = x_tablettes) x - 50];      // one Ø 20 hole on top, under each bucket

// ---------- Bucket lid (own frame: Y up, top at y 16; half on the −Z side, joint at z = 0) ----------
// Two identical halves, the second turned 180° about Y. They interlock with a split bead (+X side) in a
// C-groove (−X side), both with axis (y 8, z ±2.3431): an R4 circle tangent to the two 45° lines starting from the
// joint edges (y 0 and y 16). 0.005 clearance everywhere (radii 3.995 / 4.005, parting plane at ±0.005).
cv_x = 96.75;  cv_z = 122;       // centers of the rounded corners (x ±96.75, z −122)
cv_r_bord = 28;  cv_r_jupe = 18.5;  ep_jupe = 2.5;
cv_y_bord = 10;  cv_y_plaque = 14;  cv_y_dessus = 16;  cv_ch = 2.5;   // rim from y 10 to 16, plate of 2, 2.5 × 45° chamfer
jeu = 0.005;
yc_j = 8;  zc_j = 8 - 4 * sqrt(2);   // axis of the bead and the groove
r_j = 4;  ep_j = 2;              // hollow bead R 2 to 3.995; groove R 4.005, wall of 2 (R 6)
x_jupe_in = cv_x + cv_r_jupe - ep_jupe;   // 112.75: inner face of the skirt on the ±X side
encoche = [55, 14];              // V notch of the bead and the groove (x ±41 to ±69, tip at y 14)
// Clips: 2 tabs under the −Z skirt (x ±70), 2 thick (z −140.5 to −138.5), down to y −10; 60° flanks, R5 fillets;
// teardrop catch outside: R1.5 ball at y −7, 20° tip at y −7 + 1.5 / sin 20°
clip_x = 70;  clip_h = 10;  clip_b = 5;  clip_r = 5;  clip_ep = 2;
ergot_r = 1.5;  ergot_y = -7;  ergot_a = 20;
// Cup hole: Ø 52 neck from y −4.5 to 14; Ø 48 bore, Ø 44 lower lip (45° chamfer up to Ø 48), Ø 47 upper lip
// from y 14 to 14.5, 45° flare up to Ø 50 on top
r_col = 26;  y_col = -4.5;
alesage = [[0, -6], [22, -6], [22, -3.5], [24, -1.5], [24, 13.5], [23.5, 14], [23.5, 14.5], [25, 16], [26, 17], [0, 17]];
pl_couvercle = [800, 463, 627];

// ---------- Dripper ring (own frame: Y up, ring around the Y axis, arms along Z) ----------
// Hollow ring R 51 to 59, from y −8 to 8: top flanks at 35° from vertical, flat crest of 1; inner channel 1.5
// from the walls. Open on the +X side between ±29.17° (rounded ends), fed by a barbed fitting on the −X side, 10 Ø 1.2 holes in
// the crest. Two framed arms (y −8 to 2) along Z, up to ±121.
gt_r = 55;  gt_l = 4;  gt_plat = 0.5;  gt_a = 35;  gt_ep = 1.5;  gt_bas = -8;  gt_haut = 8;
gt_bout_z = 26.8077;             // centers of the ring ends (x 48.0245, z ±26.8077)
gt_trous = [for (k = [0:9]) 45 + 30 * k];   // crest holes, from 45° to 315° (none in the opening)
r_trou_gt = 0.6;
gt_bras = [46.25, 115, 8];       // arms: x ±46.25, up to z ±115, R8 corners; R10 fillets against the ring
gt_fenetre = [43.75, 112.5, 6];  // window of each arm: x ±43.75, up to z ±112.5, R6 corners; R1 against the ring
gt_patte = [7.3802, 113.6198];   // bracket at the end of the arm (R, center in z), up to z ±121
gt_y_bras = 2;
// Barbed fitting (−X axis, y 0, z 0): R2.5 neck up to x −62, 2 barbs R3 → R2.5 (−62 to −68 and −69.5 to −75.5),
// Ø 3.4 bore; R2 fillet against the ring (rolling ball)
cannele = [[0, 58], [2.5, 58], [2.5, 62], [3, 62], [2.5, 68], [2.5, 69.5], [3, 69.5], [2.5, 75.5], [0, 75.5]];
r_passage = 1.7;  r_conge_gt = 2;  n_conge = 72;
pl_goutteur = [800, 460.5, 627];

// ---------- Foam cup insert (own frame: disc with Y axis) ----------
r_ins = 24;  h_ins = 19;  r_arr_ins = 0.5;
fente = 0.25;  l_fente = 10;     // 0.25 star slits: 4 diameters of 20, the Z one open up to the edge on the +Z side
// In the lid neck, resting by its rounded edge on the 45° chamfer of the lower lip (line r − y = 25.5, from Ø 44
// at y −3.5 to Ø 48 at y −1.5): center at y 7.707 of the lid. Sticks out 1.2 above the top, compressed by the Ø 47 upper lip.
// In the STEP: (−802 ; 476.2 ; 718.55), outside the lid.
pl_insert = [pl_couvercle[0], pl_couvercle[1] + (r_ins - r_arr_ins) - (alesage[3][0] - alesage[3][1])
             + h_ins / 2 - r_arr_ins + r_arr_ins * sqrt(2), pl_couvercle[2]];

// ---------- Bucket: Bato 30 × 25 bucket (ref/dutch_bucket.STEP; own frame: Y up, rim at y 0) ----------
// Truncated pyramid with 4° draft: 250 × 300 at the rim, 230 high, walls of 3 (perpendicular to the faces), corners
// R10 outside and R7 inside, with an inclined axis (parallel to the edge between the two faces). Bottom raised by 50 from z 100: the
// collector pipe passage, where the pipe fits exactly (contact on top and on the side).
sb_x = 125;  sb_z = 150;  sb_h = 230;  sb_ep = 3;  sb_r = 10;  sb_dep = 4;
sb_marche = [100, 50];           // raised bottom: from z 100 to the +Z edge, 50 high (outside)
pl_seau = [800, 473, 627];       // rim under the lid rim (y 463 + 10), bottom on the shelf (y 243), turned
                                 // 180° about Y: the raised bottom on the collector side (z 527, top at y 293)

// ---------- Stations: all 10 shelves equipped like the STEP bucket (x 800, z 627) ----------
// Bucket, lid and insert on each shelf; on the −Z side, the set turned 180° about its axis (raised bottom
// always on the collector side). The dripper ring stays at the STEP station only.
postes = [for (x = x_tablettes, s = [1, -1]) [x, s]];

// ---------- Purchased parts: STEP placements (3 × 4 matrices, own frame → assembly) ----------
pl_bac_30l = [[0, 0, -1, 780], [0, 1, 0, 162.5], [1, 0, 0, 0]];
pl_bac_10l = [[0, 0, -1, 780], [0, 1, 0, 375], [1, 0, 0, 0]];
pl_coudes = [
    [[0, 0, -1, 1056.705221846], [-0.998629535, 0.052335956, 0, 268], [0.052335956, 0.998629535, 0, 502]],
    [[0, 0.998629535, -0.052335956, 1106.074922596], [-0.998629535, 0.002739052, 0.052264232, 247.658215217],
     [0.052335956, 0.052264232, 0.997260948, 113.855624076]],
    [[0, 0, -1, 1056.705221846], [0.998629535, 0.052335956, 0, 268], [0.052335956, -0.998629535, 0, -502]],
    [[0, 0.998629535, -0.052335956, 1106.074922596], [0.998629535, 0.002739052, 0.052264232, 247.658215217],
     [0.052335956, -0.052264232, -0.997260948, -113.855624076]]];
pl_tubes_300 = [
    [[0.998628596, 0.001369525, -0.052335956, 1089.55218792], [0.001369525, 0.998632352, 0.052264232, 264.158306059],
     [0.052335956, -0.052264232, 0.997260948, 428.696112802]],
    [[-0.998628596, 0.001369525, -0.052335956, 1089.55218792], [-0.001369525, 0.998632352, 0.052264232, 264.158306059],
     [0.052335956, 0.052264232, -0.997260948, -428.696112802]]];
pl_tubes_150 = [
    [[0.103852182, 0.011871138, 0.994521895, 1034.490112778], [-0.16512534, 0.986257418, 0.005470597, 245.740435047],
     [-0.980789654, -0.1647889, 0.104385211, 77.262198527]],
    [[-0.103852182, 0.011871138, 0.994521895, 1034.490112778], [0.16512534, 0.986257418, 0.005470597, 245.740435047],
     [-0.980789654, 0.1647889, -0.104385211, -77.262198527]]];

// =====================================================================
module bois(x, y, z) translate([x[0], y[0], z[0]]) cube([x[1] - x[0], y[1] - y[0], z[1] - z[0]]);
module long_x(x0, x1) translate([x0, 0, 0]) rotate([90, 0, 90]) linear_extrude(x1 - x0) children();   // 2D (y, z) → along X
module axe_y() rotate([-90, 0, 0]) children();                // Z → Y (revolutions about Y, extrusions toward +Y)
module axe_x() rotate([0, 90, 0]) children();                 // Z → X
function arc(c, r, a0, a1) = let(n = max(1, ceil(abs(a1 - a0) / min($fa, $fs / r * 180 / PI))))
    [for (i = [0:n]) c + r * [cos(a0 + (a1 - a0) * i / n), sin(a0 + (a1 - a0) * i / n)]];

// ---------- Frame ----------
// profile of a rafter on the −Z side, in the (y, z) plane: top edge from (1685, −597) to (2282, −17.5), 70 wide
pente_ch = (y_faitiere + b_l - h_montant) / (z_ext - b_e / 2);
dy_ch = b_l * sqrt(1 + pente_ch * pente_ch);            // vertical offset of the bottom edge
function y_haut_ch(z) = h_montant + (z + z_ext) * pente_ch;
module chevron2d() polygon([[h_montant, -z_ext], [y_faitiere + b_l, -b_e / 2], [y_faitiere, -b_e / 2], [y_faitiere, 0],
    [y_haut_ch(0) - dy_ch, 0], [y_haut_ch(-z_ext + b_e) - dy_ch, -z_ext + b_e], [h_montant, -z_ext + b_e]]);

module ossature() {
    xe = l_tunnel / 2;
    for (sx = [-1, 1], sz = [-1, 1]) scale([sx, 1, sz]) {
        difference() {                                                       // post
            bois([xe - b_e, xe], [0, h_montant], [z_ext - b_l, z_ext]);
            bois([xe - b_e - e, xe + e], [h_montant - b_l, h_montant + e], [z_ext - b_e, z_ext + e]);
        }
        translate([x_chevron, 0, 0]) long_x(0, b_e) chevron2d();                      // rafter (X 600 to 635, −Z side)
    }
    for (sz = [-1, 1]) scale([1, 1, sz]) {
        bois([-xe, xe], [h_montant - b_l, h_montant], [z_ext - b_e, z_ext]);              // top rail
        bois([-xe, xe], [y_lisse_basse, y_lisse_basse + b_l], [z_ext, z_ext + b_e]);     // bottom rail
        for (x = x_tablettes) {
            yt = y_lisse_basse + b_l;
            bois([x - l_tab / 2, x + l_tab / 2], [yt, yt + e_tab], z_tab);              // shelf
            for (z = [z_tab[0] - e_tab, z_tab[1]])
                bois([x - l_tab / 2, x + l_tab / 2], [yt, yt + h_taquet], [z, z + e_tab]);   // cleats
        }
    }
    for (sx = [-1, 1]) scale([sx, 1, 1])
        bois([xe - 2 * b_e, xe - b_e], [0, b_l], [-z_traverse, z_traverse]);           // bottom cross member
    bois([-xe, xe], [y_faitiere, y_faitiere + b_l], [-b_e / 2, b_e / 2]);                // ridge beam
}

// ---------- Netting ----------
// Longitudinal roof wires: 41 positions at 50 pitch along the bent wire (straight feet of y_arc − y_toit, then arc)
l_pied = y_arc - y_toit;
function pos_toit(s) = let(r = z_gril - dz_lon)
    s <= l_pied ? [y_toit + s, -r] : s >= 2 * 1000 - l_pied ? [y_toit + 2000 - s, r] :
    let(a = (s - l_pied) / r_toit * 180 / PI) [y_arc + r * sin(a), -r * cos(a)];
fils_lon = concat([for (k = [0:40]) pos_toit(k * pas)],
                  [for (k = [0:20], sz = [-1, 1]) [y_cote + k * pas, sz * (z_gril - dz_lon)]]);   // [y, z]
x_fils = [for (k = [0:40]) -l_tunnel / 2 + k * pas];

module grillage() {
    for (p = fils_lon) translate([-l_tunnel / 2, p[0], p[1]]) axe_x() cylinder(r = r_fil, h = l_tunnel);
    for (x = x_fils) {
        for (sz = [-1, 1]) {
            translate([x, y_cote, sz * z_gril]) axe_y() cylinder(r = r_fil, h = 1000);    // sides
            translate([x, y_toit, sz * z_gril]) axe_y() cylinder(r = r_fil, h = l_pied);  // feet of the bent wires
        }
        translate([x, y_arc, 0]) rotate([0, -90, 0]) rotate_extrude(angle = 180, $fa = fa_toit) translate([r_toit, 0]) circle(r_fil);
    }
}
module fils() {                  // list of wires: type, ends or center, radius (outils/fidelite_grillage.py)
    for (p = fils_lon) echo(str("FIL lon ", [-l_tunnel / 2, p[0], p[1]], " ", [l_tunnel / 2, p[0], p[1]], " ", r_fil));
    for (x = x_fils) {
        for (sz = [-1, 1]) echo(str("FIL ver ", [x, y_cote, sz * z_gril], " ", [x, y_cote + 1000, sz * z_gril], " ", r_fil));
        echo(str("FIL arc ", [x, y_arc, 0], " ", [r_toit, y_toit], " ", r_fil));
    }
}

// ---------- Collector pipe ----------
module collecteur() difference() {
    axe_x() translate([0, 0, -l_tunnel / 2]) difference() {
        cylinder(r = r_coll, h = l_tunnel);
        translate([0, 0, -e]) cylinder(r = r_coll - ep_coll, h = l_tunnel + 2 * e);
    }
    for (x = x_trous_coll) translate([x, 0, 0]) axe_y() cylinder(r = r_trou_coll, h = r_coll + 1);
}

// ---------- Lid ----------
// (x, z) slab with R corners, extended past the joint up to z +10; from y0 to y1
module cv_plan(R) hull() {
    for (s = [-1, 1]) translate([s * cv_x, cv_z]) circle(R);
    translate([-cv_x - R, -10]) square([2 * (cv_x + R), 1]);
}
module cv_dalle(R, y0, y1) translate([0, y0, 0]) axe_y() linear_extrude(y1 - y0) cv_plan(R);   // 2D (x, −z)
module cv_patte2d() polygon(concat(
    [[-clip_b - 10, 0], [-clip_b - 10, 1], [clip_b + 10, 1], [clip_b + 10, 0]],
    arc(cv_patte_c(1), clip_r, 90, 150), arc(cv_patte_c(0), clip_r, -30, -90),
    arc([-cv_patte_c(0)[0], -clip_r], clip_r, -90, -150), arc([-cv_patte_c(1)[0], -clip_r], clip_r, 30, 90)));
// fillet centers: convex (0) at the bottom, concave (1) against the skirt; 60° flank through (±clip_b, −clip_h)
function cv_patte_c(i) = let(xf = clip_b + (clip_h - clip_r) * tan(30), d = clip_r / cos(30))
    [i == 0 ? xf - d : xf + d, -clip_r];
module cv_clips() for (s = [-1, 1]) {
    zf = -(cv_z + cv_r_jupe);                                               // outer face of the −Z skirt: −140.5
    translate([0, 0, zf]) linear_extrude(clip_ep) translate([s * clip_x, 0]) cv_patte2d();
    intersection() {                                                        // catch, half outside the face
        hull() {
            translate([s * clip_x, ergot_y, zf]) sphere(ergot_r);
            translate([s * clip_x, ergot_y + ergot_r / sin(ergot_a), zf]) sphere(0.001);
        }
        translate([s * clip_x - 5, -20, zf - 5]) cube([10, 20, 5]);
    }
}
module cv_base() {
    difference() {                                                          // rim and plate, 2.5 × 45° chamfer
        hull() { cv_dalle(cv_r_bord, cv_y_bord, cv_y_dessus - cv_ch); cv_dalle(cv_r_bord - cv_ch, cv_y_dessus - e, cv_y_dessus); }
        cv_dalle(cv_r_jupe - ep_jupe, cv_y_bord - 1, cv_y_plaque);
    }
    difference() { cv_dalle(cv_r_jupe, 0, cv_y_bord + e); cv_dalle(cv_r_jupe - ep_jupe, -1, cv_y_bord + 1); }   // skirt
    cv_clips();
    translate([0, y_col, 0]) axe_y() cylinder(r = r_col, h = cv_y_plaque - y_col + e);                     // cup neck
}
// Joint profiles in the (y, z) plane. 45° tangents: y + z = 8 ∓ zc − R√2 (bottom), y − z = 8 ± zc + R√2 (top)
module cv_gorge_ext() {          // groove wall (R 6), −X side; stopped at the parting plane
    R = r_j + ep_j;  kb = yc_j - zc_j - R * sqrt(2);  kh = yc_j + zc_j + R * sqrt(2);
    intersection() {
        hull() { translate([yc_j, -zc_j]) circle(R); polygon([[kb - 1, 1], [kh + 1, 1], [yc_j, 5]]); }
        translate([0, -20]) square([cv_y_plaque + e, 20 - jeu]);
    }
}
module cv_gorge() {              // groove (R 4.005) open toward +Z between its two tangents
    R = r_j + jeu;  kb = yc_j - zc_j - R * sqrt(2);  kh = yc_j + zc_j + R * sqrt(2);
    hull() { translate([yc_j, -zc_j]) circle(R); polygon([[kb - 1, 1], [kh + 1, 1], [yc_j, 5]]); }
}
module cv_jonc(fendu = true) difference() {   // bead (R 3.995), +X side; R 2 slit open toward −Z
    R = r_j - jeu;  kb = yc_j - zc_j - R * sqrt(2);  kh = yc_j + zc_j + R * sqrt(2);
    intersection() {
        hull() { translate([yc_j, zc_j]) circle(R); polygon([[kb - 3, -3], [kh + 3, -3], [yc_j, -4]]); }
        translate([0, -ep_j]) square([cv_y_dessus, 12]);
    }
    if (fendu) {
        Rf = ep_j;  fb = yc_j - zc_j - Rf * sqrt(2);  fh = yc_j + zc_j + Rf * sqrt(2);
        hull() { translate([yc_j, zc_j]) circle(Rf); polygon([[fb - 3, -3], [fh + 3, -3], [yc_j, -12]]); }
    }
}
module cv_encoches() for (s = [-1, 1]) translate([0, 0, -12]) linear_extrude(20)
    polygon([[s * (encoche[0] - encoche[1] - 1), -1], [s * (encoche[0] + encoche[1] + 1), -1], [s * encoche[0], encoche[1]]]);
module couvercle() {
    xb = cv_x + cv_r_bord;  xj = cv_x + cv_r_jupe;     // 124.75 and 115.25
    difference() {
        union() {
            intersection() { cv_base(); translate([-200, -20, -200]) cube([400, 50, 200 - jeu]); }
            long_x(-xj, 0) cv_gorge_ext();
            difference() {                                                  // bead: split inside the skirt, solid beyond
                union() {
                    long_x(0, x_jupe_in) cv_jonc(true);
                    intersection() {                                        // no slit in the neck (R 26)
                        long_x(0, x_jupe_in) cv_jonc(false);
                        translate([0, y_col - 1, 0]) axe_y() cylinder(r = r_col, h = 30);
                    }
                    long_x(x_jupe_in - e, xj) cv_jonc(false);
                    long_x(xj - e, xb) intersection() { cv_jonc(false); translate([cv_y_bord, -20]) square([20, 40]); }
                }
                translate([0, 0, -5]) linear_extrude(15) polygon([[xb - cv_ch - 1, cv_y_dessus + 1], [xb + 5, cv_y_dessus + 1],
                    [xb + 5, cv_y_dessus - cv_ch - 5]]);                       // rim chamfer (x + y = 138.25)
            }
        }
        long_x(-xb - 1, 0) cv_gorge();
        cv_encoches();
        axe_y() rotate_extrude() polygon(alesage);
    }
}

// ---------- Dripper ring ----------
gt_dy = (gt_l - gt_plat) / tan(gt_a);                 // height of the flanks: 4.9985
gt_profil = [[gt_r - gt_l, gt_bas], [gt_r + gt_l, gt_bas], [gt_r + gt_l, gt_haut - gt_dy], [gt_r + gt_plat, gt_haut],
             [gt_r - gt_plat, gt_haut], [gt_r - gt_l, gt_haut - gt_dy]];
gt_bout = [sqrt(gt_r * gt_r - gt_bout_z * gt_bout_z), gt_bout_z];   // (x, z) of the center of the ends
a_bout = atan2(gt_bout_z, gt_bout[0]);
module gt_anneau(d = 0, ouvert = true) {   // solid ring (d = 0) or channel (d = −1.5); open on the +X side, rounded ends
    module rev(a = 360) axe_y() rotate([0, 0, ouvert ? a_bout : 0]) rotate_extrude(angle = a) offset(delta = d) polygon(gt_profil);
    if (ouvert) {
        rev(360 - 2 * a_bout);
        for (s = [-1, 1]) intersection() {
            axe_y() rotate_extrude() offset(delta = d) polygon(gt_profil);
            translate([gt_bout[0], gt_bas - 1, s * gt_bout[1]]) axe_y() cylinder(r = gt_l + d, h = gt_haut - gt_bas + 2);
        }
    } else rev();
}
module gt_bras2d() intersection() {   // limited to x ±50: otherwise the subtracted R 59 circle leaves a sliver in the opening
  square([100, 2 * gt_bras[1] + 20], center = true);
  difference() {
    union() {
        offset(r = -10) offset(delta = 10) union() {
            offset(r = gt_bras[2]) square([2 * (gt_bras[0] - gt_bras[2]), 2 * (gt_bras[1] - gt_bras[2])], center = true);
            circle(gt_r + gt_l);
        }
        for (s = [-1, 1]) translate([0, s * gt_patte[1]]) circle(gt_patte[0]);
    }
    circle(gt_r + gt_l - 0.05);   // 0.05 into the ring wall: offset facets, otherwise a 0.002 crack between the two
    offset(r = 1) offset(delta = -1) difference() {
        offset(r = gt_fenetre[2]) square([2 * (gt_fenetre[0] - gt_fenetre[2]), 2 * (gt_fenetre[1] - gt_fenetre[2])], center = true);
        circle(gt_r + gt_l);
    }
  }
}
// R2 fillet of the fitting against the ring, as a rolling ball: center at 2.5 + 2 from the fitting axis and 2 from the R 59 wall;
// above the wall (y > gt_haut − gt_dy), 2 from its edge, like the original drawing (the ball cuts into the flank by 0.05).
// One angular step of 360 / n_conge
function gt_rho_conge(y) = let(ye = gt_haut - gt_dy, R = r_conge_gt)
    y <= ye ? gt_r + gt_l + R : gt_r + gt_l + sqrt(R * R - (y - ye) * (y - ye));
function gt_c_conge(a) = let(rc = 2.5 + r_conge_gt, y = rc * cos(a), z = rc * sin(a), rho = gt_rho_conge(y))
    [-sqrt(rho * rho - z * z), y, z];
module gt_conge() {
    // contact points, sunk 0.05 into the material (otherwise the facets of the fitting and the ring leave them exposed)
    function coin(a) = let(y = 2.45 * cos(a), z = 2.45 * sin(a)) [-sqrt(pow(gt_r + gt_l - 0.05, 2) - z * z), y, z];
    function cote(a) = let(c = gt_c_conge(a)) [c[0], 2.45 * cos(a), 2.45 * sin(a)];
    // contact on the ring, in the meridian of the center: wall or edge
    function paroi(a) = let(c = gt_c_conge(a), rho = norm([c[0], c[2]]), ye = gt_haut - gt_dy, re = gt_r + gt_l - 0.05)
        [c[0] * re / rho, min(c[1], ye - 0.05), c[2] * re / rho];
    difference() {
        for (i = [0:n_conge - 1]) hull() for (a = [i, i + 1] * 360 / n_conge)
            for (p = [gt_c_conge(a), cote(a), coin(a), paroi(a)]) translate(p) cube(0.001, center = true);
        for (i = [0:n_conge - 1]) hull() for (a = [i, i + 1] * 360 / n_conge) translate(gt_c_conge(a)) sphere(r_conge_gt);
    }
}
module goutteur() difference() {
    union() {
        gt_anneau(0);
        translate([0, gt_bas, 0]) axe_y() linear_extrude(gt_y_bras - gt_bas) gt_bras2d();
        axe_x() rotate([0, 180, 0]) rotate_extrude() polygon(cannele);
        gt_conge();
    }
    gt_anneau(-gt_ep);
    for (a = gt_trous) translate([gt_r * cos(a), gt_haut - 3, gt_r * sin(a)]) axe_y() cylinder(r = r_trou_gt, h = 4);
    axe_x() translate([0, 0, -cannele[7][1] - 1]) cylinder(r = r_passage, h = cannele[7][1] - 55 + 1);
}

// ---------- Insert ----------
module insert() difference() {
    axe_y() rotate_extrude() hull() {
        translate([0, -h_ins / 2]) square([r_ins - r_arr_ins, h_ins]);
        for (s = [-1, 1]) translate([r_ins - r_arr_ins, s * (h_ins / 2 - r_arr_ins)]) circle(r_arr_ins);
    }
    for (a = [0, 45, -45]) rotate([0, a, 0]) translate([-l_fente, -h_ins, -fente / 2]) cube([2 * l_fente, 2 * h_ins, fente]);
    translate([-fente / 2, -h_ins, -l_fente]) cube([fente, 2 * h_ins, r_ins + l_fente + 1]);
}

// ---------- Bucket ----------
function sb_axe(sx, sz, d, y) = let(t = tan(sb_dep), k = d / cos(sb_dep))   // corner axis, d = thickness + radius (10 outside as inside)
    [sx * (sb_x - k + y * t), y, sz * (sb_z - k + y * t)];
module tige(p0, p1, r) let(v = p1 - p0) translate(p0) rotate([0, acos(v[2] / norm(v)), atan2(v[1], v[0])]) cylinder(r = r, h = norm(v));
module sb_volume(R, y0, y1) intersection() {      // volume under the 4 faces offset by sb_r − R inward, from y0 to y1
    translate([-sb_x - 1, y0, -sb_z - 1]) cube([2 * sb_x + 2, y1 - y0, 2 * sb_z + 2]);
    hull() for (sx = [-1, 1], sz = [-1, 1]) tige(sb_axe(sx, sz, sb_r, y0 - 10), sb_axe(sx, sz, sb_r, y1 + 10), R);
}
module seau() difference() {
    sb_volume(sb_r, -sb_h, 0);
    translate([-sb_x - 1, -sb_h - 1, sb_marche[0]]) cube([2 * sb_x + 2, sb_marche[1] + 1, sb_z]);
    difference() {
        sb_volume(sb_r - sb_ep, -sb_h + sb_ep, 1);
        translate([-sb_x - 1, -sb_h, sb_marche[0] - sb_ep]) cube([2 * sb_x + 2, sb_marche[1] + sb_ep, sb_z]);
    }
}

// ---------- Placements ----------
module ref3mf(nom) import(str("ref/", nom, ".3mf"));
module mat(m) multmatrix(concat(m, [[0, 0, 0, 1]])) children();
module collecteurs_place() for (p = pl_collecteurs) translate(p) collecteur();
module aux_postes() for (p = postes)   // from the STEP station (x 800, z 627) to each of the 10
    translate([p[0], 0, p[1] * pl_couvercle[2]]) rotate([0, p[1] > 0 ? 0 : 180, 0])
        translate([-pl_couvercle[0], 0, -pl_couvercle[2]]) children();
module couvercle_place() aux_postes() translate(pl_couvercle) couvercle();
module couvercle_b_place() aux_postes() translate(pl_couvercle) rotate([0, 180, 0]) couvercle();
module goutteur_place() translate(pl_goutteur) rotate([0, -90, 0]) goutteur();
module insert_place() aux_postes() translate(pl_insert) insert();
module seau_place() aux_postes() translate(pl_seau) rotate([0, 180, 0]) seau();
module puisard_place() { mat(pl_bac_30l) ref3mf("bac_30l"); mat(pl_bac_10l) { ref3mf("bac_10l"); ref3mf("couvercle_bac_10l"); } }
module evacuation_place() {
    for (m = pl_coudes) mat(m) ref3mf("coude_ht50");
    for (m = pl_tubes_300) mat(m) ref3mf("tube_ht50_300");
    for (m = pl_tubes_150) mat(m) ref3mf("tube_ht50_150");
}
module assemblage() {
    color("burlywood") ossature();
    color("silver") grillage();
    color("lightgray") collecteurs_place();
    color("dimgray") { couvercle_place(); couvercle_b_place(); }
    color("steelblue") goutteur_place();
    color("khaki") insert_place();
    color("darkseagreen") seau_place();
    if (ref) { color("gainsboro") puisard_place(); color("darkorange") evacuation_place(); }
}
module vue3d() {
    echo(str("VUE version=\"v1\""));
    echo(str("VUE emprise=", [l_tunnel, y_faitiere + b_l, 2 * (z_ext + b_e)]));
    echo(str("VUE tablettes=", len(x_tablettes) * 2));
    echo(str("VUE pas_tablettes=", x_tablettes[1] - x_tablettes[0]));
    echo(str("VUE grillage=", [2 * r_fil, pas, r_toit]));
    echo(str("VUE collecteur=", [2 * r_coll, l_tunnel]));
    echo(str("VUE couvercle=", [2 * (cv_x + cv_r_bord), 2 * (cv_z + cv_r_bord)]));
    echo(str("VUE goutteur=", [2 * (gt_r + gt_l), 2 * (gt_patte[1] + gt_patte[0])]));
    echo(str("VUE seau=", [2 * sb_x, 2 * sb_z, sb_h]));
    echo(str("VUE postes=", len(postes)));
    echo(str("VUE pos_couvercle=", pl_couvercle));
    echo(str("VUE pos_seau=", pl_seau - [0, sb_h / 2, 0]));
    echo(str("VUE pos_puisard=", [for (l = pl_bac_30l) l[3]]));
}

pa = "";  pb = "";   // part="inter": intersection of parts pa and pb in the assembly (outils/interferences.sh)
module piece(n) {
    if (n == "ossature") ossature();
    else if (n == "grillage") grillage();
    else if (n == "collecteurs") collecteurs_place();
    else if (n == "couvercle") couvercle_place();
    else if (n == "couvercle_b") couvercle_b_place();
    else if (n == "goutteur") goutteur_place();
    else if (n == "insert") insert_place();
    else if (n == "seau") seau_place();
    else if (n == "puisard") puisard_place();
    else if (n == "evacuation") evacuation_place();
}

if (part == "ossature") ossature();
else if (part == "grillage") grillage();
else if (part == "fils") fils();
else if (part == "collecteur") collecteur();
else if (part == "couvercle") couvercle();
else if (part == "couvercle_b") rotate([0, 180, 0]) couvercle();   // second half, in the STEP frame
else if (part == "goutteur") goutteur();
else if (part == "insert") insert();
else if (part == "seau") seau();
else if (part == "collecteur_place") collecteurs_place();
else if (part == "couvercle_place") couvercle_place();
else if (part == "couvercle_b_place") couvercle_b_place();
else if (part == "goutteur_place") goutteur_place();
else if (part == "insert_place") insert_place();
else if (part == "seau_place") seau_place();
else if (part == "puisard_place") puisard_place();
else if (part == "evacuation_place") evacuation_place();
else if (part == "vue3d") vue3d();
else if (part == "inter") intersection() { piece(pa); piece(pb); }
else assemblage();
