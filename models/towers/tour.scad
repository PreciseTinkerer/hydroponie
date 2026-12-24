// =====================================================================
//  Hydroponic tower — 8 stacked stages of 3 net pots, foot stage with filter, outlet base, dripper ring, on a batten
//  v2 (2026-11-16) — based on v1 (../tour-hydroponique/), a faithful copy of the author's original assembly
//  (Tower_v0.3.STEP). Removed: tub, base, pumps, valve, pump tube, top stage, central head; in the stages,
//  the central tube and its 6 ribs; the lid ears. Added: outlet base to a Ø 50 pipe, ring of
//  6 Gardena drippers under the lid, two brackets screwed onto a 45 × 70 batten.
//  Everything clips together by the bayonets of the stages; the tower turns freely in the rings of the two brackets (README.md).
//  the author · 2026-11 · OpenSCAD 2021+ (recommended render: development version, --backend=manifold)
//
//  Parts (`part`): "assemblage"
//                    one part in its own frame, the original part one: "stage" | "down" | "mesh" | "plug"
//                    v2: "embase" | "patte_bas" | "couronne" | "patte_haut" | "cover" (lid from v1)
//                    in the assembly frame (3D view): "stage_place" (the 8 stages), "<part>_place" for all the
//                    others; "latte_ref", "tube_ref", "goutteurs_ref" (references, not printed); "goutteur_ref" (one
//                    dripper and its micro-tube, on the axis of its clip: placed 6 times by the 3D view); "panier_ref" |
//                    "substrat_ref" (purchased, own frame); "vue3d" (dimensions and placements)
//                    flow (outils/flux.sh): "panier_pot", "substrat_pot" (the 3 of one stage, stage frame), "flux"
//  Assembly frame: the v1 STEP one — Y up, axis of the stage column at x = z = 0, batten on the
//  −Z side. Underside of the bottom stage at y = 282.9, of the outlet base at y = 199.2. Each part has its own frame (the original part one), the
//  placements (m_* matrices) are in the Assembly section, at the end of the source.
// =====================================================================

part = "assemblage";
ref  = true;       // purchased parts (net pots, substrates) in the assembly: ref/*.3mf

$fa = 1;  $fs = 0.2;
fn_conges = [72, 48];              // facets of the stage rolling fillets (radius > 5, ≤ 5): the 3D view makes them lighter
e = 0.01;          // boolean overlap

// ---------- Frame tools ----------
module rev_y() rotate([-90, 0, 0]) rotate_extrude() children();     // (r, y) profile revolved about Y
module ext_x(a, b) translate([a, 0, 0]) rotate([90, 0, 90]) linear_extrude(b - a) children();   // (y, z) profile along X
module ext_y(a, b) translate([0, b, 0]) rotate([90, 0, 0]) linear_extrude(b - a) children();    // (x, z) profile along Y
module ext_z(a, b) translate([0, 0, a]) linear_extrude(b - a) children();                      // (x, y) profile along Z
function arc(c, r, a0, a1) = let(n = max(1, ceil(abs(a1 - a0) / min($fa, 360 * $fs / (2 * PI * r)))))   // arc from a0 to a1, ends included
    [for (i = [0:n]) c + r * [cos(a0 + (a1 - a0) * i / n), sin(a0 + (a1 - a0) * i / n)]];
module coque(pts) hull() for (p = pts) translate(p) cube(0.001, center = true);   // convex hull of vertices
// Any part "at angle a" is drawn toward +x (radial), z lateral, then rotated.
module a_angle(a) rotate([0, -a, 0]) children();
// Rolling ball: slices [center, toward surface 1, toward surface 2] → hulls of edge triangles minus
// balls. h: margin beyond the two tangent planes, where the real surface moves away from them: empty side for a round,
// material side (less than the wall thickness) for a fillet
module boule_roulante(T, r, ferme, h = 0) {
    function tri(t) = let(s = t[1] + t[2]) [t[0] + r * s / (1 + t[1] * t[2]) + (0.1 + h) * s / norm(s), t[0] + (r + 0.01) * t[1],
                                            t[0] + (r + 0.01) * t[2], t[0] + (r + h) * t[1], t[0] + (r + h) * t[2]];
    n = len(T);  m = ferme ? n - 1 : n - 2;
    difference() {          // all balls at once: in a tight bend, a ball far down the list can
        union() for (i = [0:m]) coque(concat(tri(T[i]), tri(T[(i + 1) % n])));   // overflow under the neighboring slice
        union() for (i = [0:m]) hull() { translate(T[i][0]) sphere(r); translate(T[(i + 1) % n][0]) sphere(r); }
    }
}

// =====================================================================
//  Filter ("mesh"): Ø 125 × 20 foam disc, Ø 23 hole in the center, laid under the first stage
// =====================================================================
mesh_r = 62.5;  mesh_h = 20;  mesh_trou = 11.5;
module mesh() rev_y() translate([mesh_trou, -mesh_h / 2]) square([mesh_r - mesh_trou, mesh_h]);

// =====================================================================
//  Plug ("tower plug"): closes an unused net pot socket. Ø 56 / 59 cup, 65 × 65 head with flats
//  (Ø 69 cut at ±32.5), 4 bayonet lugs with one stop each.
//  Frame: underside of the head at y = 0, cup toward −Y (bottom at y −4.962), top at y 5.
// =====================================================================
plug_tete = [34.5, 32.5, 5, 0.3];                     // radius, half width across flats, height, top chamfer
plug_r = [28, 29.5];  plug_fond = -4.962;  plug_plafond = 3.5;
plug_tenon_r = 31.75;  plug_tenon_h = -3.462;  plug_tenon_y45 = -1.212;   // lug: top at −3.462 then 45° chamfer down to R 29.5
plug_flanc = [[26.167, 13.622], [29.101, 12.696]];    // flank of a lug (x, z), the lug on +x
plug_butee = [[28.581, -7.305], [30.01, -10.367]];    // stop face, on the −z side of the lug (full height up to y 0)
function prolonge(p, q, t) = p + t * (q - p);
module plug() difference() {
    union() {
        intersection() {
            rev_y() polygon([[0, 0], [plug_tete[0], 0], [plug_tete[0], plug_tete[2] - plug_tete[3]], [plug_tete[0] - plug_tete[3], plug_tete[2]], [0, plug_tete[2]]]);
            hull() {
                ext_y(0, plug_tete[2] - plug_tete[3]) square(2 * plug_tete[1], center = true);
                ext_y(0, plug_tete[2]) square(2 * (plug_tete[1] - plug_tete[3]), center = true);
            }
        }
        rev_y() translate([plug_r[0], plug_fond]) square([plug_r[1] - plug_r[0], -plug_fond + e]);
        for (k = [0:3]) rotate([0, 90 * k, 0]) intersection() {
            ext_y(plug_fond, 0) polygon([prolonge(plug_flanc[0], plug_flanc[1], -3), prolonge(plug_flanc[0], plug_flanc[1], 3),
                                        [prolonge(plug_flanc[0], plug_flanc[1], 3)[0], -prolonge(plug_flanc[0], plug_flanc[1], 3)[1]],
                                        [prolonge(plug_flanc[0], plug_flanc[1], -3)[0], -prolonge(plug_flanc[0], plug_flanc[1], -3)[1]]]);
            union() {
                rev_y() polygon([[plug_r[1] - 0.1, plug_fond], [plug_tenon_r, plug_fond], [plug_tenon_r, plug_tenon_h],
                                 [plug_r[1], plug_tenon_y45], [plug_r[1] - 0.1, plug_tenon_y45]]);
                intersection() {
                    rev_y() translate([plug_r[1] - 0.1, plug_fond]) square([plug_tenon_r - plug_r[1] + 0.1, -plug_fond + e]);
                    ext_y(plug_fond, e) polygon([prolonge(plug_butee[0], plug_butee[1], -2), prolonge(plug_butee[0], plug_butee[1], 3), [40, -40], [15, -40]]);
                }
            }
        }
    }
    rev_y() translate([0, plug_fond - 1]) square([plug_r[0], plug_plafond - plug_fond + 1]);
}

// =====================================================================
//  Bayonets of all the round parts
// =====================================================================
// Angles "a" measured as atan2(z, x) about Y.
module secteur_y(a0, a1) rotate([-90, 0, 0]) rotate([0, 0, -a1]) rotate_extrude(angle = a1 - a0) children();
// Female bayonet: 6 lugs every 60°, from r = ri to the ring rb, 45° conical underside (y = yc at rb),
// top at yh. Straight end at angle ar; ramped entry between "as" (start, on rb) and "ae" (end): the end
// profile is translated (not rotated) along a helix of radius rb that rises by "rampe".
// g = [ri, rb, yc, yh, ae, as, ar, rampe]
module ergot_f(g) {
    ri = g[0]; rb = g[1]; yc = g[2]; yh = g[3]; ae = g[4]; as = g[5]; ar = g[6]; rampe = g[7];
    k = yc + rb;                          // cone: y = k - r
    ps = [rb * cos(as), 0, rb * sin(as)];
    n = 12;
    function t_(i) = [rb * (cos(ae + (as - ae) * i / n) - cos(ae)), -rampe * i / n, rb * (sin(ae + (as - ae) * i / n) - sin(ae))];
    module tranche(i) translate(t_(i)) rotate([0, -ae, 0]) linear_extrude(0.001, center = true)
        polygon([[ri - 1, k + rampe - ri + 1], [rb + 0.5, k + rampe - rb - 0.5], [rb + 0.5, yh + 1 + rampe], [ri - 1, yh + 1 + rampe]]);
    intersection() {
        secteur_y(ae, ar) polygon([[ri, yc - 1], [rb + 0.5, yc - 1], [rb + 0.5, yh], [ri, yh]]);
        union() {
            for (i = [0:n - 1]) hull() { tranche(i); tranche(i + 1); }
            intersection() {
                rev_y() polygon([[ri, k - ri], [rb + 0.5, k - rb - 0.5], [rb + 0.5, yh], [ri, yh]]);
                translate(ps) rotate([0, -ae, 0]) translate([-200, -200, 0]) cube(400);
            }
        }
    }
}
module baionnette_f(g) for (k = [0:5]) rotate([0, -60 * k, 0]) ergot_f(g);
// Male bayonet: 6 lugs every 60° on a shank of radius rs, up to rl; 30° chamfer underneath, 45° conical top
// that matches the female lug, solid stop up to the shoulder ys between a[0] and a[1], straight end at a[2].
// g = [rs, rl, y0, y_chamfer, y_cone, ys, a0, a1, a2]; "bas": inner outline of the lug, from top to bottom
// (by default buried in the shank, otherwise overhanging lug)
// "bout": chamfer between the conical top and the straight end of the lug (0: sharp edge)
module baionnette_m(g, bas = [], bout = 0) {
    rs = g[0]; rl = g[1]; y0 = g[2]; yc = g[3]; yo = g[4]; ys = g[5];
    b = len(bas) ? bas : [[rs - 0.5, y0]];  ri = b[0][0];
    pied = [[rl - (yc - y0) * tan(30), y0], [rl, yc]];
    function cone(x, dy, z) = [x, yo + rl - x + dy, z];
    for (k = [0:5]) rotate([0, -60 * k, 0]) {
        difference() {
            secteur_y(g[7], g[8]) polygon(concat(pied, [[rl, yo], [rs, yo + rl - rs], [ri, yo + rl - rs]], b));
            if (bout > 0) a_angle(g[8]) coque([for (x = [rs, rl + 0.5]) each [cone(x, -bout * sqrt(2), 0.01), cone(x, 0, -bout),
                                                                              cone(x, 0.3, 0.01), cone(x, 0.3, -bout)]]);
        }
        secteur_y(g[6], g[7] + e) polygon(concat(pied, [[rl, ys + 0.5], [ri, ys + 0.5]], b));
    }
}

// Bottom stage ("tower down"): stage without net pots at the foot of the column (laid on the tub lid in v1), open
// bottom that carries the filter, male bayonet underneath, female on top.
// v2: without central tube (it let the pump tube through); the hub that centers the filter is solid, otherwise
// water falling in the center would go through its bore without passing through the filter.
// v2: outer collar, 45° conical underside (printable upright), seated in the ring of the bottom bracket: it
// carries the tower, which turns on this cone. The outlet base clips on underneath, in place of the tub lid.
down_prof = [[0, -34.7], [61.85, -34.7], [61.85, -30], [65, -30], [65, 33], [63.5, 33], [63.5, -9.7], [57.5, -9.7],
             [57.5, -11.2], [63.5, -16.235], [63.5, -25.35], [60.35, -28.5], [60.35, -33.2], [10.7, -33.2],
             [10.7, -16.235], [14.5, -11.2], [14.5, -9.7], [0, -9.7]];
down_fen = [18, 55, 3, 3];               // bottom windows: radii, solid half radius, fillet
down_ergots = [62, 63.5, 30, 33, -12.707, -10.202, 14.065, 0.999];
down_ergots_m = [61.85, 63.25, -34.7, -33.834, -33.162, -30, -14.065, -12.707, 14.065];
down_col = [65, 73, 5, 3];               // collar: wall radius, outer radius, y of the bottom of the cone, height of the straight edge
function dc_r(y) = y - down_col[2] + down_col[0];   // collar cone: radius at height y, and the inverse
function dc_y(r) = r - down_col[0] + down_col[2];
module down() {
    difference() {
        rev_y() polygon(down_prof);
        ext_y(-36, -33) offset(r = down_fen[3]) offset(delta = -down_fen[3]) difference() {
            difference() { circle(down_fen[1]); circle(down_fen[0]); }
            for (a = [30, 90, 150]) rotate(a) square([200, 2 * down_fen[2]], center = true);
        }
    }
    baionnette_f(down_ergots);
    baionnette_m(down_ergots_m);
    let(c = down_col, yb = dc_y(c[1])) rev_y() polygon([[c[0] - 1, c[2] - 1], [c[1], yb], [c[1], yb + c[3]], [c[0] - 1, yb + c[3]]]);
}

// =====================================================================
//  Stage ("tower stage" v2.4): stage with 3 pockets inclined at 45° (60°, 180°, 300°) that each carry a net pot,
//  male bayonet underneath, female on top. One pocket: 10° truncated-cone cup extended
//  upward by two tangent flat flanks, closed by a drilled plate (net pot seat, 4 lugs); above
//  the plate, the stage wall is cut away under a 15° conical roof (net pot passage).
//  v2: without central tube or its 6 ribs (3 low ones between the pockets, 3 high ones from the corner of each pocket to the tube): it
//  served the pump tube. The pockets are now held only by the wall (the author's choice, 16/11/2026).
// =====================================================================
stage_o = [[0, -74.021], [61.9, -74.021], [61.9, -72.5], [65, -72.5], [65, 75.5], [0, 75.5]];   // solid stage (envelope)
stage_v = [[0, -90], [59.9, -90], [59.9, -70.5], [63.5, -66.9], [63.5, 90], [0, 90]];          // inner void
stage_levre = [[59.9, -90], [59.9, -70.5], [80, -50.4], [80, -90]];   // under the 45° lip: never cut away by the pockets
stage_ergots_m = [61.9, 63.25, -77.05, -76.184, -75.371, -72.5, -14.065, -12.707, 14.065];
stage_ergots_bas = [[59.9, -74.849], [61.25, -76.199], [61.25, -77.05]];
stage_ergots_f = [62, 63.5, 72.5, 75.5, -12.707, -10.202, 14.065, 0.999];
stage_poches = [60, 180, 300];

// Frame of a pocket (the one at 180°): w along its axis (outward and upward, at 45°), t perpendicular
// in the symmetry plane (upward and toward the stage axis), z. The stage axis is the line t = w + sp_c there.
sp_v0 = -0.005087;  sp_c = 47.5 - sp_v0;
sp_w = [51.618795, 50.118795, 48.118795];     // plate: front face, back face; underside of the seat
sp_dflanc = sin(10) * sp_w[0] + cos(10) * 36;  // flanks: n.p = sp_dflanc, n = (sin 10, cos 10 . ê(±105°))
function sp_Ro(w) = 36 + (sp_w[0] - w) * tan(10);           // outer cone (10°), R36 at the front face
function sp_Ri(w) = sp_Ro(w) - 1.5 / cos(10);              // inner cone, 1.5 wall
sp_tr = -248.2497;                                          // axis of the roofs (parallel to w), in t
function sp_Rto(w) = 287.249701 + (w - sp_w[0]) * tan(15);  // roof, underside (cut-away side)
function sp_Rti(w) = sp_Rto(w) + 1.5 / cos(15);             // roof, top (stage side)
module sp_rep0() translate((sp_v0 - 47.5) * sqrt(0.5) * [1, 1, 0]) rotate([0, 0, 135]) rotate([180, 0, 0]) children();
module sp_rep(A) a_angle(A - 180) sp_rep0() children();
sp_Mw = [[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]];         // (X, Y, Z) → (w = Z, t = X, z = Y)
module sp_ext_w(a, b) multmatrix(sp_Mw) translate([0, 0, a]) linear_extrude(b - a) children();   // (t, z) profile along w
module sp_rev_w() multmatrix(sp_Mw) rotate_extrude() children();                                  // (R, w) profile about the axis
module sp_tranche(w) multmatrix(sp_Mw) translate([0, 0, w]) linear_extrude(0.001, center = true) children();
module sp_demi(n, d) rotate([0, 0, atan2(n[1], n[0])]) translate([d / norm(n) - 500, -250, -250]) cube(500);  // n.(w, t) <= d
// pocket section (t, z) for a radius R: arc from 105° to 255° and tangent flanks up to t = T
function sp_sec(R, T = 95) = let(s = (T - R * cos(105)) / sin(105))
    concat([R * [cos(105), sin(105)] + s * [sin(105), -cos(105)]], arc([0, 0], R, 105, 255), [R * [cos(255), sin(255)] + s * [sin(105), cos(105)]]);
module sp_clip() intersection() { sp_demi([-1, 1], sp_c - 10 * sqrt(2)); children(); }   // x <= −10: stays in the stage

// ---- Fillet center curves (bisection) ----
function biss(f, a, b, k = 44) = let(m = (a + b) / 2) k == 0 ? m : sign(f(a)) == sign(f(m)) ? biss(f, m, b, k - 1) : biss(f, a, m, k - 1);
function sp_rad(P) = let(q = P - [0, sp_c, 0], u = [1, 1, 0] / sqrt(2)) q - (q * u) * u;   // from the stage axis
function sp_rpot(P) = norm(sp_rad(P));
// A: pocket / stage, centers on R75 — R10 fillet outside, R11.5 round inside (concentric)
function spA_cone(f) = let(k = 10 / cos(10), g = function(w) sp_rpot([w, (sp_Ro(w) + k) * cos(f), (sp_Ro(w) + k) * sin(f)]) - 75,
        w = biss(g, -30, 60), r = sp_Ro(w) + k, P = [w, r * cos(f), r * sin(f)])
    [P, -[sin(10), cos(10) * cos(f), cos(10) * sin(f)], -sp_rad(P) / sp_rpot(P)];
function spA_flanc(w, s) = let(n = [sin(10), cos(10) * cos(105), s * cos(10) * sin(105)], z = function(t) (sp_dflanc + 10 - n[0] * w - n[1] * t) / n[2],
        g = function(t) sp_rpot([w, t, z(t)]) - 75, t0 = (sp_Ro(w) + 10 / cos(10)) * cos(105), t = biss(g, t0, t0 + 80), P = [w, t, z(t)])
    [P, -n, -sp_rad(P) / sp_rpot(P)];
sp_wA0 = spA_cone(105)[0][0];
sp_WA = concat([for (w = [ceil(sp_wA0 + 0.5):1:44]) w], [for (w = [44.5:0.5:50]) w], [for (w = [50.25:0.25:64]) w]);
sp_TA = concat([for (i = [len(sp_WA) - 1:-1:0]) spA_flanc(sp_WA[i], -1)], [for (f = [255:-2.5:105]) spA_cone(f)], [for (w = sp_WA) spA_flanc(w, 1)]);
// B: roof / stage, centers on R55 — R10 round outside (cutaway), R8.5 fillet inside
function spB(p) = let(k = 10 / cos(15), g = function(w) let(r = sp_Rto(w) + k) sp_rpot([w, sp_tr + r * cos(p), r * sin(p)]) - 55,
        w = biss(g, 15, 130), r = sp_Rto(w) + k, P = [w, sp_tr + r * cos(p), r * sin(p)])
    [P, [sin(15), -cos(15) * cos(p), -cos(15) * sin(p)], sp_rad(P) / sp_rpot(P)];
function spB_w(w, s) = let(k = 10 / cos(15), r = sp_Rto(w) + k, g = function(p) sp_rpot([w, sp_tr + r * cos(p), r * sin(p)]) - 55,
        p = s * biss(g, 0, 15), P = [w, sp_tr + r * cos(p), r * sin(p)])      // the same, parameterized by w (ends: psi varies little)
    [P, [sin(15), -cos(15) * cos(p), -cos(15) * sin(p)], sp_rad(P) / sp_rpot(P)];
sp_WB = concat([for (w = [40:1:47]) w], [for (w = [47.5:0.05:51.5]) w], [for (w = [52:0.5:spB(6)[0][0] - 0.5]) w]);
sp_TB = concat([for (i = [len(sp_WB) - 1:-1:0]) spB_w(sp_WB[i], -1)], [for (p = [-6:0.25:6]) spB(p)], [for (w = sp_WB) spB_w(w, 1)]);
// centers of the plate rounds along the fillets: 12 from the fillet center, in the plane w = wp
function sp_K(T, wp) = [for (q = T) let(S = q[0], d1 = q[1], d2 = q[2], c = (wp - S[0]) / 12, th = acos(d1 * d2),
        e = (d2 - (d1 * d2) * d1) / norm(d2 - (d1 * d2) * d1), f = function(a) cos(a) * d1[0] + sin(a) * e[0] - c)
    if (sign(f(0)) != sign(f(th))) let(a = biss(f, 0, th), m = cos(a) * d1 + sin(a) * e) [S + 12 * m, -m]];
function sp_sous(T, i0, i1) = [for (i = [i0:i1]) T[i]];
sp_nA = len(sp_WA);
sp_KA = [sp_K(sp_sous(sp_TA, 0, sp_nA - 1), sp_w[0] - 2), sp_K(sp_sous(sp_TA, len(sp_TA) - sp_nA, len(sp_TA) - 1), sp_w[0] - 2)];
sp_nB = len(sp_WB);
sp_KB = [sp_K(sp_sous(sp_TB, 0, sp_nB - 1), sp_w[0] + 2), sp_K(sp_sous(sp_TB, len(sp_TB) - sp_nB, len(sp_TB) - 1), sp_w[0] + 2)];
function sp_Kt(K, dp) = [for (k = K) [k[0], dp, k[1]]];
function sp_inv(L) = [for (i = [len(L) - 1:-1:0]) L[i]];
// front face fillets (R2) and back face rounds (r3.5), concentric: centers in the plane w = wf + 2,
// along the R10 roof round (K_B), then the roof (R 285.715 circle about the roof axis), then the round
sp_Rk = sp_Rto(sp_w[0] + 2) - 2 / cos(15);
sp_pj = asin(sp_KB[1][len(sp_KB[1]) - 1][0][2] / sp_Rk);
// at the end, the R10 roof round stops (center Se): the ball turns about Se until it touches the R65 cylinder
function sp_tourB(k) = let(Se = k[0] + 12 * k[1], m0 = -k[1], d2 = sp_rad(Se) / sp_rpot(Se), rho = sqrt(1 - m0[0] * m0[0]),
        p0 = atan2(m0[2], m0[1]), p1 = atan2(d2[2], d2[1]), n = ceil(abs(p1 - p0)))
    [for (i = [1:n]) let(p = p0 + (p1 - p0) * i / n, m = [m0[0], rho * cos(p), rho * sin(p)]) [Se + 12 * m, [-1, 0, 0], -m]];
sp_chB = concat(sp_inv(sp_tourB(sp_KB[0][len(sp_KB[0]) - 1])), sp_Kt(sp_inv(sp_KB[0]), [-1, 0, 0]),
                [for (i = [1:ceil(sp_pj / 0.125) * 2 - 1]) let(p = -sp_pj + i * sp_pj / ceil(sp_pj / 0.125))
                    [[sp_w[0] + 2, sp_tr + sp_Rk * cos(p), sp_Rk * sin(p)], [-1, 0, 0], [-sin(15), cos(15) * cos(p), cos(15) * sin(p)]]],
                sp_Kt(sp_inv(sp_KB[1]), [-1, 0, 0]), sp_tourB(sp_KB[1][0]));
function sp_dseg(P, A, B) = let(u = B - A, k = max(0, min(1, (P - A) * u / (u * u)))) norm(P - A - k * u);
function sp_dpl(P, L) = min([for (i = [0:len(L) - 2]) sp_dseg(P, L[i], L[i + 1])]);
sp_epB = [for (q = sp_chB) q[0]];                                         // spine of the front / roof fillet
function sp_proche(c, T) = let(D = [for (i = [0:len(T) - 2]) sp_dseg(c, T[i][0], T[i + 1][0])], i = search(min(D), D)[0],
        A = T[i][0], u = T[i + 1][0] - A, k = max(0, min(1, (c - A) * u / (u * u))), d1 = T[i][1] + k * (T[i + 1][1] - T[i][1]),
        d2 = T[i][2] + k * (T[i + 1][2] - T[i][2]))
    [A + k * u, d1 / norm(d1), d2 / norm(d2)];                                    // closest point on a fillet spine
function sp_cote(P, L) = let(D = [for (i = [0:len(L) - 2]) sp_dseg(P, L[i], L[i + 1])], i = search(min(D), D)[0],
        d = L[i + 1] - L[i], v = P - L[i]) d[1] * v[2] - d[2] * v[1];               // > 0: low-t side of the spine (increasing z)
// rounds of the front face of the plate (R2) and fillets of the back face (R0.5), concentric: centers in the plane
// w = wf − 2, along the flank (line parallel to the flank), then the R10 fillet (K_A) as long as the front face exists (short
// of the spine of the front / roof fillet); then the ball rolls on that fillet (centers 4 from its spine), against the R10 fillet
// then the R65 cylinder (centers 12 from the spine of the R10 fillet, then r 63), until fillet and cylinder meet
function sp_chA(s) = let(wp = sp_w[0] - 2, n = [sin(10), cos(10) * cos(105), s * cos(10) * sin(105)],
        K0 = s > 0 ? sp_KA[1] : sp_inv(sp_KA[0]), K = [for (k = K0) if (sp_cote(k[0], sp_epB) > 0) k], tj = K[0][0][1],
        zf = function(t) (sp_dflanc - 2 - n[0] * wp - n[1] * t) / n[2],
        TA = s > 0 ? sp_sous(sp_TA, len(sp_TA) - sp_nA, len(sp_TA) - 1) : sp_sous(sp_TA, 0, sp_nA - 1),
        h = function(c) let(q = sp_proche(c, TA), d1 = q[1], d2 = q[2], u = c - q[0], e = (d2 - (d1 * d2) * d1) / norm(d2 - (d1 * d2) * d1))
            atan2(u * e, u * d1) <= acos(d1 * d2) ? norm(u) - 12 : 63 - sp_rpot(c),
        J = [for (j = s > 0 ? [floor(len(sp_epB) / 2):len(sp_epB) - 2] : [ceil(len(sp_epB) / 2) - 1:-1:1])
                if (abs(sp_epB[j][2]) > 43 && abs(sp_epB[j][2]) < 53) j],
        R = [for (j = J) let(C = sp_epB[j], T = sp_epB[j + 1] - sp_epB[j - 1], e2a = cross(T, [1, 0, 0]),
                e2 = e2a / norm(e2a) * sign(e2a * sp_rad(C - [4, 0, 0])), nn = function(f) cos(f) * [1, 0, 0] + sin(f) * e2,
                g = function(f) h(C - 4 * nn(f)), F = [for (f = [0:2.5:80]) if (sign(g(f)) != sign(g(0))) f])
            // first root; the second one, which joins it where the fillet meets the cylinder, is not the right one
            if (len(F) > 0) let(f = biss(g, F[0] - 2.5, F[0]), c = C - 4 * nn(f), q = sp_proche(c, TA),
                d2 = abs(norm(c - q[0]) - 12) < 1e-6 ? (q[0] - c) / 12 : sp_rad(c) / sp_rpot(c))
                [c, nn(f), d2, cross(nn(f), d2) * T]])
    concat([for (t = [tj - 4:0.5:tj - 0.25]) [[wp, t, zf(t)], [1, 0, 0], n]], sp_Kt(K, [1, 0, 0]),
           [for (r = R) if (sign(r[3]) == sign(R[0][3])) [r[0], r[1], r[2]]]);

// ---- Volumes of a pocket (in its frame) ----
// outer envelope of the pocket, front face rounded R2 (convex hull of slices)
module sp_So() let(wf = sp_w[0], Rc = sp_Ro(wf - 2) - 2 / cos(10))
    intersection() {
        hull() {
            for (w = [-15, wf - 2 + 2 * sin(10)]) sp_tranche(w) polygon(sp_sec(sp_Ro(w)));
            for (b = [10:5:90]) sp_tranche(wf - 2 + 2 * sin(b)) polygon(sp_sec(Rc + 2 * cos(b)));
        }
        sp_demi([-1, 1], sp_c - 10 * sqrt(2));          // x <= −10
        sp_demi([-1, -1], 70 * sqrt(2) - sp_c);         // y >= −70
    }
// pocket void, back face (plate side) blended by an R0.5 fillet
module sp_Si() let(wb = sp_w[1], Rc = sp_Ri(wb - 0.5) - 0.5 / cos(10))
    intersection() {
        hull() {
            for (w = [-15, wb - 0.5 + 0.5 * sin(10)]) sp_tranche(w) polygon(sp_sec(sp_Ri(w)));
            for (b = [10:10:90]) sp_tranche(wb - 0.5 + 0.5 * sin(b)) polygon(sp_sec(Rc + 0.5 * cos(b)));
        }
        sp_demi([-1, 1], sp_c - 10 * sqrt(2));
    }
// under a roof (15° cone with axis parallel to w), beyond the plane w0, rounded corner of radius r centered at (Rc, w0 + r)
module sp_toit(w0, R) translate([0, sp_tr, 0]) multmatrix(sp_Mw) rotate([0, 0, -16]) rotate_extrude(angle = 32, $fa = 0.25)
    polygon([[150, w0], [R(w0), w0], [R(130), 130], [150, 130]]);
module sp_web(T, r, h) boule_roulante(T, r, false, h, $fn = r > 5 ? fn_conges[0] : fn_conges[1]);
// added material (stage, pocket, R10 fillet), minus the R2 round of the front face of the plate
module sp_Or_plus() { sp_So(); intersection() { sp_web(sp_TA, 10, 1); sp_demi([1, 0], sp_w[0]); } }
module sp_Or_moins() for (s = [-1, 1]) sp_web(sp_chA(s), 2, 0.3);
// cutaway under the roof, R10 round against the stage, minus the R2 fillet against the plate
module sp_Cr() difference() {
    union() { sp_toit(sp_w[0], function(w) sp_Rto(w)); intersection() { sp_web(sp_TB, 10, 1); sp_demi([-1, 0], -sp_w[0]); } }
    sp_web(sp_chB, 2, 0.3);
}
// pocket void (R11.5 round against the stage), minus the R0.5 fillet of the back face of the plate
module sp_Vr_plus() { sp_Si(); intersection() { sp_web(sp_TA, 11.5, 1); sp_demi([1, 0], sp_w[1]); } }
module sp_Vr_moins() for (s = [-1, 1]) sp_web(sp_chA(s), 0.5, 0.3);
// protected from the void: plate and roof (R8.5 fillet against the stage, minus the r3.5 round at the back), net pot seat
module sp_Pr(A) {
    difference() {
        union() { sp_toit(sp_w[1], function(w) sp_Rti(w)); intersection() { sp_web(sp_TB, 8.5, 1); sp_demi([-1, 0], -sp_w[1]); } }
        sp_web(sp_chB, 3.5, 0.5);
    }
    sp_rev_w() polygon(A == 180 ? [[29, sp_w[2]], [34.5, sp_w[2]], [36.5, sp_w[1]], [36.5, sp_w[1] + 0.3], [29, sp_w[1] + 0.3]]
                                : [[29, sp_w[2]], [35, sp_w[2]], [35, sp_w[1] + 0.3], [29, sp_w[1] + 0.3]]);
}
// net pot hole (R32.5) and its 4 lugs (R30 ends then 45° cone up to R32 at the back of the seat), R2 fillets
module sp_ergots2d() offset(r = -2) offset(delta = 2) union() {
    offset(r = 2) offset(delta = -2) for (k = [0:3]) let(a = 45 + 90 * k) intersection() {
        difference() { circle(40); circle(30); }
        rotate(a + 25) translate([32.5 * cos(45), -50]) square(100);     // beyond the two chords (no for:
        rotate(a - 25) translate([32.5 * cos(45), -50]) square(100);     // it would join the two half planes)
    }
    difference() { circle(45); circle(32.5); }
}
module sp_trou() difference() {
    sp_ext_w(sp_w[2] - 1, sp_w[0] + 1) circle(32.5);
    intersection() {
        sp_ext_w(sp_w[2] - 1, sp_w[0] + 1) sp_ergots2d();
        sp_rev_w() polygon([[30, sp_w[0] + 2], [30, sp_w[1]], [32, sp_w[2]], [32, sp_w[2] - 2], [40, sp_w[2] - 2], [40, sp_w[0] + 2]]);
    }
}

module stage() {
    difference() {
        union() {
            difference() {
                difference() {
                    union() { rev_y() polygon(stage_o); for (A = stage_poches) sp_rep(A) sp_Or_plus(); }
                    for (A = stage_poches) sp_rep(A) sp_Or_moins();
                }
                for (A = stage_poches) sp_rep(A) sp_Cr();
                difference() {
                    difference() {
                        union() { rev_y() polygon(stage_v); for (A = stage_poches) sp_rep(A) sp_Vr_plus(); }
                        for (A = stage_poches) sp_rep(A) sp_Vr_moins();
                    }
                    rev_y() polygon(stage_levre);
                    for (A = stage_poches) sp_rep(A) sp_Pr(A);
                }
            }
            baionnette_f(stage_ergots_f);
            baionnette_m(stage_ergots_m, stage_ergots_bas);
        }
        for (A = stage_poches) sp_rep(A) sp_trou();
    }
}

// =====================================================================
//  Wood mounts (v2): vertical 45 × 70 Douglas fir batten behind the tower, 70 face toward it, at bois_d from the axis,
//  −Z side. Two brackets stay screwed to it, each a closed ring around the tower: at the bottom, the collar of the bottom
//  stage sits in it (it carries the tower); at the top, the dripper ring slides in it. Between the two, the tower turns freely, to
//  bring the pockets on the batten side to the front. Ø 5 countersunk wood screws, heads on the tower side. No part of the brackets within reach of the
//  turning pockets: mounting plates and gussets under the rings, at least 150 from the axis (net pots: r 97.8).
// =====================================================================
bois_d = 200;  bois = [70, 45];          // tower axis → batten face; batten: width (face toward the tower), thickness
pat_platine = [60, 8];                   // mounting plate: width (x), thickness (z)
pat_vis = [5, 10];                       // screws: Ø, Ø of the 90° countersunk head
pat_jeu = 0.3;
module platine(y0, y1, vis) difference() {
    translate([-pat_platine[0] / 2, y0, -bois_d]) cube([pat_platine[0], y1 - y0, pat_platine[1]]);
    for (v = vis) translate([v[0], v[1], -bois_d]) {
        translate([0, 0, -1]) cylinder(d = pat_vis[0] + 0.4, h = pat_platine[1] + 2);
        translate([0, 0, pat_platine[1] - (pat_vis[1] - pat_vis[0]) / 2]) cylinder(d1 = pat_vis[0] + 0.4, d2 = pat_vis[1] + 0.4 + 2 * e, h = (pat_vis[1] - pat_vis[0]) / 2 + e);
    }
}
// triangular gusset against the mounting plate: x0..x1, plate at y = yp, side c, downward (s = −1) or upward (s = 1)
module raidisseur(x0, x1, yp, c, s) ext_x(x0, x1) polygon([[yp, -bois_d + pat_platine[1] - e], [yp + s * c, -bois_d + pat_platine[1] - e], [yp, -bois_d + pat_platine[1] + c]]);
// plate of a bracket, from y0 to y1: ring of radius re and arm up to the mounting plate, in one piece (hull: the arm
// flares out to the tangents of the ring, no narrowing at their junction), minus the bore (child: (r, y) profile)
module pat_plateau(y0, y1, re) difference() {
    ext_y(y0, y1) hull() {
        circle(re);
        translate([-pat_platine[0] / 2, -bois_d + pat_platine[1] - e]) square([pat_platine[0], bois_d - pat_platine[1]]);
    }
    rev_y() children();
}

// =====================================================================
//  Outlet base (v2): clipped under the bottom stage (its female bayonet is the one on top of the stages), it collects the water
//  of the column in a 45° funnel and returns it through a Ø 50 male spigot, like a pipe end: the
//  drain pipe (PVC / PP HT DN50) is pushed onto it by its socket, which carries the seal. It hangs under the bottom stage, without
//  support, goes through the ring of the bottom bracket and turns with the tower in the pipe seal.
//  Printed upright, male spigot on the build plate. Frame: Y axis, top at y = 0.
// =====================================================================
emb_ergots_f = [62, 63.5, -3, 0, -12.707, -10.202, 14.065, 0.999];   // = stage_ergots_f, 75.5 lower
emb_haut = -8;                           // bottom of the head cylinder, 3.4 below the bottom of the bottom stage (y −4.6)
emb_ep = 3;                              // funnel wall
emb_male = [50, 3, 50, 15, 1.5];         // male spigot: outer Ø, wall, length below the cone, lead-in chamfer: angle, inset
function emb_cone(r, ext = false) = r - (63.5 - emb_haut) - (ext ? emb_ep * sqrt(2) : 0);   // y of the inner / outer cones
emb_r = emb_male[0] / 2;  emb_ri = emb_r - emb_male[1];
emb_bas = emb_cone(emb_r, true) - emb_male[2];
// wall section: inside going down (funnel, bore of the male spigot), outside going back up (chamfer)
emb_section = [[63.5, 0], [63.5, emb_haut], [emb_ri, emb_cone(emb_ri)], [emb_ri, emb_bas], [emb_r - emb_male[4], emb_bas],
               [emb_r, emb_bas + emb_male[4] / tan(emb_male[3])], [emb_r, emb_cone(emb_r, true)], [65, emb_cone(65, true)], [65, 0]];
module embase() {
    rev_y() polygon(emb_section);
    baionnette_f(emb_ergots_f);
}

// =====================================================================
//  Bottom bracket (v2): carries the tower by the collar of the bottom stage. Ring-shaped plate with 45° conical seat (the one
//  of the collar, clearance pat_jeu), bore through which the outlet base passes; skirt under the edge of the ring, which makes it an angle;
//  mounting plate under the plate, 3 screws (under the skirt, for the screwdriver), 2 downward gussets, from the mounting plate (its full
//  height) to the skirt, 40 high at their end, 15 below the skirt. Bending on mesh sections, batten at 200, for
//  a 27.5 kg tower (11 stages): 2.5 MPa max (arm), 2.4 in the skirt, 1.8 on the sides of the ring (20 kg, 8 stages:
//  1.8 max). Reinforced on 19/11/2026 for 11-stage towers: gussets of 70 and 25 before, 3.2 MPa at 20 kg,
//  4.4 at 27.5 (arm, just past the skirt); without flare or skirt, 12.5 at the junction and 6.8 on the sides
//  (16/11/2026). Screwed on before setting the tower.
//  Printed with the top of the plate on the build plate (mounting plate, skirt and gussets upward).
//  Frame: that of the bottom stage.
// =====================================================================
pb_plateau = [-1, 11, 82, 65.6];         // plate: bottom y, top y, outer radius, bore radius
pb_bas = -79;                            // bottom of the mounting plate
pb_vis = [[-15, -38], [15, -38], [0, -70]];   // (x, y) of the screws: the two top ones pull, the bottom of the mounting plate bears
pb_raid = [24, 30, 78, 40];              // gussets: from x = ±24 to ±30, height against the mounting plate, height at the end (skirt)
pb_jupe = [6, 25];                       // skirt: thickness (at the edge of the ring), height below the plate
module patte_bas() {
    j = pat_jeu * sqrt(2);  y0 = pb_plateau[0];  y1 = pb_plateau[1];  ra = pb_plateau[3];
    pat_plateau(y0, y1, pb_plateau[2]) polygon([[0, y0 - 1], [ra, y0 - 1], [ra, dc_y(ra - j)], [dc_r(y1 + 1) + j, y1 + 1], [0, y1 + 1]]);
    rev_y() translate([pb_plateau[2] - pb_jupe[0], y0 - pb_jupe[1]]) square([pb_jupe[0], pb_jupe[1] + e]);
    platine(pb_bas, y1, pb_vis);
    // gussets: from the mounting plate (height pb_raid[2]) to the middle of the skirt (skirt height)
    let(zb = -bois_d + pat_platine[1] - e, zf = -sqrt(pow(pb_plateau[2] - pb_jupe[0] / 2, 2) - pow(pb_raid[1], 2)), yp = y0 + e)
        for (s = [-1, 1]) ext_x(s > 0 ? pb_raid[0] : -pb_raid[1], s > 0 ? pb_raid[1] : -pb_raid[0])
            polygon([[yp, zb], [yp - pb_raid[2], zb], [yp - pb_raid[3], zf], [yp, zf]]);
}

// =====================================================================
//  Dripper ring (v2): on the last stage (male bayonet underneath, the one under the stages). 6 clips for
//  the Gardena "4.6 mm" micro-tube (its inside; outside ~6.3), at r 39, every 60°, plumb with the pockets; the
//  end-of-line dripper hangs 14 mm below its clip, disc under the clip support, tip of the bevel
//  outward: the drop leaves at r 41.5, at the edge of the zone where it falls straight on the cube (r 23.5 to 42 on the axis of
//  the pocket; beyond that it only gets there by sliding, always onto the right cube). All 6 are used: the pockets alternating from one stage to
//  the next, water from a stage only goes down to stage n − 2 (8, 6, 4, 2 on one side, 7, 5, 3, 1 on the other). 3 drops
//  fall on the cubes of the last stage, the other 3 pass between its pockets down to the cubes of the stage below
//  (outils/flux.sh, README). Clip support as a 45° cantilever down to the shoulder, under the lid lugs.
//  Female bayonet on top (lid), 2 micro-tube passages. Outside, a smooth Ø 130 cylinder over 45 mm: the
//  top bracket surrounds it.
//  Printed upright. Frame: Y axis, shoulder of the male bayonet at y = 0 (0.1 above the last stage).
// =====================================================================
cr_h = 45;                               // top of the wall and of the female bayonet
cr_ergots_m = [61.9, 63.25, -4.55, -3.684, -2.871, 0, -14.065, -12.707, 14.065];   // = stage_ergots_m, 72.5 higher
cr_ergots_bas = [[59.9, -2.349], [61.25, -3.699], [61.25, -4.55]];
cr_ergots_f = [62, 63.5, cr_h - 3, cr_h, -12.707, -10.202, 14.065, 0.999];
cr_prof = [[59.9, -1.521], [61.9, -1.521], [61.9, 0], [65, 0], [65, cr_h], [63.5, cr_h], [63.5, 5.6], [59.9, 2]];
cr_clip = [39, 6.1, 10, 5, 30, 7, 0];       // radius, inner Ø (6.3 micro-tube pinched), outer Ø, opening toward the axis, y of the
                                         // middle (foot of the support 0.5 on the shoulder), height, angular offset (0: plumb with the pockets)
cr_pied = 60;                            // foot of the support: radius of its inner face (sitting on the shoulder, y > 0)
cr_trous = [7, 37, [263, 277]];          // micro-tube passages: Ø, y, angles (between two clips)
// at angle 0; underside at 45° or more down to the foot, hole and opening extended underneath. Flat face on the axis side, where
// the slit opens: 1 mm of material on each side of the opening (the cylinder alone ended there in a sharp 60° edge)
module cr_clip() {
    r = cr_clip[0]; d = cr_clip[2]; y0 = cr_clip[4] - cr_clip[5] / 2; y1 = y0 + cr_clip[5]; yb = y0 - (cr_pied - r + d / 2);
    y2 = min(y1, cr_h + 0.1 - cover_ergots_m[5] + cover_ergots_m[2] - 1);   // foot under the lid lugs, 1 clearance
    xp = sqrt(pow(d / 2, 2) - pow(cr_clip[3] / 2 + 1, 2));                 // flat face at xp from the clip axis
    assert(yb >= 0, "pied du clip sous l'épaulement de la couronne");
    difference() {
        hull() {
            intersection() {
                translate([r, y0, 0]) rotate([-90, 0, 0]) cylinder(d = d, h = y1 - y0);
                translate([r - xp, y0 - 1, -d]) cube([2 * d, y1 - y0 + 2, 2 * d]);
            }
            translate([cr_pied, yb, -d / 2]) cube([64 - cr_pied, y2 - yb, d]);
        }
        translate([r, y0 - 40, 0]) rotate([-90, 0, 0]) cylinder(d = cr_clip[1], h = y1 - y0 + 41);
        translate([r - d, y0 - 40, -cr_clip[3] / 2]) cube([d, y1 - y0 + 41, cr_clip[3]]);
    }
}
// Gardena end-of-line 2 L/h pressure-compensating dripper (ref. 13302, self-cleaning), purchased: reference, not
// printed. Taken from the side view of the Gardena datasheet, dimensioned 29 × 21 × 19: TO BE MEASURED on receipt. From the top (inlet)
// down: barbed spigot pushed into the micro-tube, 4 star ribs, Ø 14.4 membrane cover, Ø 19 disc
// with two tabs (20 overall), Ø 6.35 collar, thread, Ø 5 nozzle cut on a 50° bevel from the axis. The drop
// detaches at the tip of the bevel, 2.5 from the axis (toward +z here). Frame: Y axis, tip at y = 0.
gt_long = 29;
gt_prof = [[1.3, 29], [2.36, 26.74], [1.99, 26.5], [1.99, 21.8], [7.2, 21.8], [7.2, 20.7], [9, 20.7], [9.5, 20.2],
           [9.5, 14.9], [6.75, 14.6], [2.8, 13.25], [2.8, 12], [3.17, 11.9], [3.17, 9.7], [2.3, 9.6], [2.3, 6.5],
           [2.49, 6.5], [2.49, 0]];      // (r, y) of the outline; ribs, tabs and thread separate (hidden core)
gt_nerv = [4, 1, [[1.9, 23.36], [4.75, 21.8], [1.9, 21.8]]];   // star ribs: count, thickness, (r, y) profile
gt_pattes = [10, 6];                     // disc tabs, on either side (along z): overall half width, width
gt_filet = [6.5, 3.1, 1, 2.45, 2.75];    // thread: bottom y, length, pitch, root radius, crest radius; simplified
                                         // into rings at the thread pitch (revolution, no helix: much lighter mesh)
gt_bec = [2.49, 4.2];                    // nozzle: radius, bevel height (from the tip to the bottom of the opposite side)
gt_entree = [0.75, 6];                   // inlet hole: radius, depth
gt_pointe = 90;                          // rotation of the dripper about its axis (see goutteur_tube)
gt_emb = 5.64;                           // spigot pushed into the micro-tube, up to the ribs
gt_tube = [6.3, 4.6, 14, 5];             // micro-tube: outer Ø (estimated: 3/16" inside, TO BE MEASURED), inner Ø, length
                                         // below the clip, above the clip
module goutteur() {
    difference() {
        union() {
            rev_y() polygon(concat([[0, gt_long]], gt_prof, [[0, 0]]));
            for (k = [0:gt_nerv[0] - 1]) rotate([0, 360 / gt_nerv[0] * k, 0])
                translate([0, 0, -gt_nerv[1] / 2]) linear_extrude(gt_nerv[1]) polygon(gt_nerv[2]);
            let(d = gt_prof[8], h = gt_prof[7][1] - d[1]) for (s = [-1, 1])
                translate([-gt_pattes[1] / 2, d[1], s > 0 ? 0 : -gt_pattes[0]]) cube([gt_pattes[1], h, gt_pattes[0]]);
            rev_y() polygon(gt_anneaux());
        }
        // nozzle bevel: plane through the tip (z = +r, y = 0) and through (z = −r, y = gt_bec[1])
        translate([0, 0, gt_bec[0]]) rotate([atan2(gt_bec[1], 2 * gt_bec[0]), 0, 0]) translate([-10, -20, -20]) cube([20, 20, 40]);
        translate([0, gt_long - gt_entree[1], 0]) rotate([-90, 0, 0]) cylinder(r = gt_entree[0], h = gt_entree[1] + 1, $fn = 12);
        translate([0, -1, 0]) rotate([-90, 0, 0]) cylinder(d = 0.8, h = 4, $fn = 12);   // outlet, in the bevel
    }
}
// (r, y) profile of the thread rings: triangular teeth, crest at half pitch, laid on the core (r 2.3) from r 2
function gt_anneaux() = let(f = gt_filet, n = floor(f[1] / f[2]))
    concat([[2, f[0]], [f[3], f[0]]], [for (i = [0:n - 1]) each [[f[4], f[0] + (i + 0.5) * f[2]], [f[3], f[0] + (i + 1) * f[2]]]],
           [[f[3], f[0] + f[1]], [2, f[0] + f[1]]]);
function gt_pointe_xz() = [cr_clip[0] + gt_bec[0] * sin(gt_pointe), gt_bec[0] * cos(gt_pointe)];   // tip, clip frame
function gt_tube_bas() = cr_clip[4] - cr_clip[5] / 2 - gt_tube[2];          // end of the micro-tube, dripper ring frame
function gt_sortie() = gt_tube_bas() + gt_emb - gt_long;                    // y of the dripper tips, same
// one dripper and its piece of micro-tube, on the clip axis (dripper ring y); dripper turned by gt_pointe about
// its axis (0: bevel tip toward +z, 90: toward +x, outward)
module goutteur_tube() {
    translate([0, gt_sortie(), 0]) rotate([0, gt_pointe, 0]) goutteur();
    rev_y() translate([gt_tube[1] / 2, gt_tube_bas()]) square([(gt_tube[0] - gt_tube[1]) / 2, gt_tube[2] + cr_clip[5] + gt_tube[3]]);
}
function m_goutteur(k) = m_ry(-60 * k - cr_clip[6]) * m_t([cr_clip[0], 0, 0]);   // = a_angle, dripper ring frame
// the 6, dripper ring frame: plumb with the pockets, bevel tips outward
module goutteurs() for (k = [0:5]) multmatrix(m_goutteur(k)) goutteur_tube();
module couronne() {
    difference() {
        union() {
            rev_y() polygon(cr_prof);
            for (k = [0:5]) a_angle(60 * k + cr_clip[6]) cr_clip();
        }
        for (a = cr_trous[2]) a_angle(a) translate([60, cr_trous[1], 0]) rotate([0, 90, 0]) cylinder(d = cr_trous[0], h = 10);
    }
    baionnette_m(cr_ergots_m, cr_ergots_bas);
    baionnette_f(cr_ergots_f);
}

// =====================================================================
//  Top bracket (v2): holds the top of the tower against the batten, without carrying it. Closed ring around the dripper ring
//  (0.5 radial clearance, lead-in chamfer): the dripper ring slides and turns in it. Fitted last, from above,
//  around the locked dripper ring, then screwed: its height sets itself, the ring can be anywhere
//  over the 45 mm of the dripper ring (16 mm of play downward, 17 upward). To take the stages out: lid and
//  dripper ring removed from the top, then bracket unscrewed. Mounting plate under the ring, 2 downward gussets, like the
//  bottom bracket (the author's request, 16/11/2026): its 2 screws are behind stage 8, out of reach of a straight screwdriver
//  once the tower is in place; they are tightened from the side, with a screwdriver or a right-angle bit, tower turned
//  to clear the back (135 mm between the stage and the batten, 102 in front of a net pot). Printed with the top of the ring on the
//  build plate (mounting plate and gussets upward). Frame: that of the dripper ring.
// =====================================================================
ph_anneau = [16, 28, 73, 65.5];          // ring: bottom y, top y, outer radius, inner radius
ph_bas = -86;                            // bottom of the mounting plate
ph_vis = [[0, -44], [0, -72]];
ph_raid = [24, 30, 42];
module patte_haut() {
    y0 = ph_anneau[0];  y1 = ph_anneau[1];  ri = ph_anneau[3];
    pat_plateau(y0, y1, ph_anneau[2]) polygon([[0, y0 - 1], [ri, y0 - 1], [ri, y1 - 1], [ri + 2, y1 + 1], [0, y1 + 1]]);
    platine(ph_bas, y1, ph_vis);
    for (s = [-1, 1]) raidisseur(s > 0 ? ph_raid[0] : -ph_raid[1], s > 0 ? ph_raid[1] : -ph_raid[0], y0 + e, ph_raid[2], -1);
}

// =====================================================================
//  Lid (v1 without its ears): clips onto the dripper ring as onto the original top stage.
// =====================================================================
// Lid ("tower cover"): closes the top of the tower on the last stage. Male bayonet with overhanging lugs
// underneath. v2: the 3 drilled ears of v1 are removed (the top bracket holds the tower), and the wall is
// raised by cover_rh: 51 mm overall above the dripper ring instead of 17 (× 3), room to connect the
// 6 dripper micro-tubes together (tees, the author's request, 16/11/2026).
cover_rh = 34;
cover_prof = [[60.4, -9.021], [61.9, -9.021], [61.9, -7.5], [65, -7.5], [65, 8.121 + cover_rh], [63.621, 9.5 + cover_rh],
              [0, 9.5 + cover_rh], [0, 8 + cover_rh], [63, 8 + cover_rh], [63.5, 7.5 + cover_rh], [63.5, -2.9], [60.4, -6]];
cover_ergots_m = [61.9, 63.25, -12.05, -11.184, -10.371, -7.5, -14.065, -12.707, 14.065];
cover_ergots_bas = [[60.4, -9.642], [61.75, -10.992], [61.75, -12.05]];
module cover() {
    rev_y() polygon(cover_prof);
    baionnette_m(cover_ergots_m, cover_ergots_bas);
}

// =====================================================================
//  Assembly: STEP placements (v1: checked against its matrices, deviation ≤ 1e-6 mm). Frame: the STEP one, Y
//  up, stage column at x = z = 0. Every placement is an m_* matrix (multmatrix), the same for the assembly and
//  for the 3D view, which receives those of the repeated parts (stages, net pots, substrates).
// =====================================================================
function m_t(v) = [[1, 0, 0, v[0]], [0, 1, 0, v[1]], [0, 0, 1, v[2]], [0, 0, 0, 1]];
function m_rx(a) = [[1, 0, 0, 0], [0, cos(a), -sin(a), 0], [0, sin(a), cos(a), 0], [0, 0, 0, 1]];
function m_ry(a) = [[cos(a), 0, sin(a), 0], [0, 1, 0, 0], [-sin(a), 0, cos(a), 0], [0, 0, 0, 1]];
function m_rz(a) = [[cos(a), -sin(a), 0, 0], [sin(a), cos(a), 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]];

n_etages = 8;  pl_etage0 = 423.1;  pl_pas = 148.1;     // stages: middle of the first one, column pitch (every other one turned 180°)
function m_etage(k) = m_t([0, pl_etage0 + k * pl_pas, 0]) * m_ry(k % 2 ? 180 : 0);
m_rep0 = m_t((sp_v0 - 47.5) * sqrt(0.5) * [1, 1, 0]) * m_rz(135) * m_rx(180);     // = sp_rep0: frame of the pocket at 180°
function m_poche(k, A) = m_etage(k) * m_ry(180 - A) * m_rep0;
// in the frame of a pocket (x = w, the net pot axis): net pot sitting on the front face of the plate, substrate 18.2 lower,
// plug (on stage 2, pocket at 180°, where the STEP also has a net pot) turned for its bayonet
m_panier = m_t([sp_w[0], 0, 0]) * m_rx(135) * m_rz(-90);
m_substrat = m_t([sp_w[0] - 18.2, 0, 0]) * m_rx(45) * m_rz(-90);
m_plug = m_poche(1, 180) * m_t([sp_w[0], 0, 0]) * m_rx(-124.6748) * m_rz(-90);
m_down = m_t([0, 317.6, 0]);  m_mesh = m_t([0, 294.4, 0]);   // foot of the column, filter
sol = m_down[1][3] + down_ergots_m[2];                // underside of the bottom stage, bottom of the tower
// v2: outlet base under the bottom stage, dripper ring on the last stage (stud on the wood side, without the half turn of the odd stages),
// lid on the dripper ring; each 0.1 below the shoulder of the part that clips onto it, like the stages between them
m_emb = m_down * m_t([0, down_ergots_m[5] - 0.1, 0]);
m_couronne = m_t([0, pl_etage0 + (n_etages - 1) * pl_pas + stage_ergots_f[3] + 0.1, 0]);
m_cover = m_couronne * m_t([0, cr_h + 0.1 - cover_ergots_m[5], 0]);
// references, not printed: batten (from 150 below the bottom bracket to 100 above the top one); Ø 50 × 1.8 pipe with
// socket (inner Ø 50.6, wall 2.2, depth 55), pushed onto the outlet base up to 5 mm from its cone, 300 of pipe
latte_y = [m_down[1][3] + pb_bas - 150, m_couronne[1][3] + ph_anneau[1] + 100];
tuyau = [50, 1.8, 50.6, 2.2, 55, 5, 300];
module latte() translate([-bois[0] / 2, latte_y[0], -bois_d - bois[1]]) cube([bois[0], latte_y[1] - latte_y[0], bois[1]]);
module tube50() multmatrix(m_emb) let(r = tuyau[0] / 2, ri = r - tuyau[1], rm = tuyau[2] / 2, re = rm + tuyau[3],
                                      y0 = emb_cone(re, true) - tuyau[5], ym = y0 - tuyau[4], yb = ym - tuyau[6])
    rev_y() polygon([[rm, y0], [re, y0], [re, ym], [r, ym - (re - r)], [r, yb], [ri, yb], [ri, ym], [rm, ym]]);

M_etages = [for (k = [0:n_etages - 1]) m_etage(k)];
M_paniers = [for (k = [0:n_etages - 1], A = stage_poches) m_poche(k, A) * m_panier];
M_goutteurs = [for (k = [0:5]) m_couronne * m_goutteur(k)];
M_substrats = [for (k = [0:n_etages - 1], A = stage_poches) m_poche(k, A) * m_substrat];

module ref3mf(nom) import(str("ref/", nom, ".3mf"));
module achats() {
    color("#303030") for (M = M_paniers) multmatrix(M) ref3mf("panier");
    color("sienna") for (M = M_substrats) multmatrix(M) ref3mf("substrat");
}
module assemblage() {
    color("teal") for (M = M_etages) multmatrix(M) stage();
    color("orange") multmatrix(m_plug) plug();
    color("lightgray") multmatrix(m_down) down();
    color("khaki") multmatrix(m_mesh) mesh();
    color("slategray") multmatrix(m_emb) embase();
    color("sienna") multmatrix(m_down) patte_bas();
    color("cadetblue") multmatrix(m_couronne) couronne();
    color("sienna") multmatrix(m_couronne) patte_haut();
    color("lightgray") multmatrix(m_cover) cover();
    if (ref) { achats(); color("burlywood") latte(); color("white") tube50(); color("#303030") multmatrix(m_couronne) goutteurs(); }
}

// Stages and drippers read by the flow simulation (outils/flux.sh)
module flux() {
    echo(str("FLUX pots=", [pl_etage0, pl_pas, n_etages, stage_ergots_f[3]]));
    echo(str("FLUX goutteurs=", [for (k = [0:5]) let(p = gt_pointe_xz()) [norm(p), 60 * k + cr_clip[6] + atan2(p[1], p[0]),
                                                  m_couronne[1][3] + gt_sortie()]]));   // bevel tips
}

// Dimensions and placements read by the 3D view (outils/vue3d.sh)
module vue3d() {
    echo(str("VUE version=\"v2\""));
    echo(str("VUE sol=", sol));
    echo(str("VUE bas=", min(latte_y[0], m_emb[1][3] + emb_cone(tuyau[2] / 2 + tuyau[3], true) - tuyau[5] - tuyau[4] - tuyau[6])));   // batten or pipe
    echo(str("VUE haut=", latte_y[1]));
    echo(str("VUE tour=", [m_emb[1][3] + emb_bas, m_cover[1][3] + cover_prof[5][1]]));   // bottom of the outlet base, top of the lid
    echo(str("VUE pot=", [2 * stage_o[3][0], pl_pas, n_etages, len(stage_poches)]));
    echo(str("VUE etage=", M_etages));
    echo(str("VUE panier=", M_paniers));
    echo(str("VUE substrat=", M_substrats));
    echo(str("VUE goutteur=", M_goutteurs));
}


if (part == "mesh") mesh();
else if (part == "plug") plug();
else if (part == "down") down();
else if (part == "stage") stage();
else if (part == "embase") embase();
else if (part == "patte_bas") patte_bas();
else if (part == "couronne") couronne();
else if (part == "patte_haut") patte_haut();
else if (part == "cover") cover();
else if (part == "stage_place") for (M = M_etages) multmatrix(M) stage();
else if (part == "plug_place") multmatrix(m_plug) plug();
else if (part == "down_place") multmatrix(m_down) down();
else if (part == "mesh_place") multmatrix(m_mesh) mesh();
else if (part == "embase_place") multmatrix(m_emb) embase();
else if (part == "patte_bas_place") multmatrix(m_down) patte_bas();
else if (part == "couronne_place") multmatrix(m_couronne) couronne();
else if (part == "patte_haut_place") multmatrix(m_couronne) patte_haut();
else if (part == "cover_place") multmatrix(m_cover) cover();
else if (part == "latte_ref") latte();
else if (part == "panier_pot") for (A = stage_poches) multmatrix(m_ry(180 - A) * m_rep0 * m_panier) ref3mf("panier");
else if (part == "substrat_pot") for (A = stage_poches) multmatrix(m_ry(180 - A) * m_rep0 * m_substrat) ref3mf("substrat");
else if (part == "flux") flux();
else if (part == "tube_ref") tube50();
else if (part == "goutteurs_ref") multmatrix(m_couronne) goutteurs();
else if (part == "goutteur_ref") goutteur_tube();
else if (part == "panier_ref") ref3mf("panier");
else if (part == "substrat_ref") ref3mf("substrat");
else if (part == "vue3d") vue3d();
else if (part == "assemblage") assemblage();
