// SPDX-License-Identifier: CERN-OHL-S-2.0
// On-edge holder for USB-C PD modules (PD65W / XPM52C boards, about 32 x 20 mm).
//
// Derived from "PCB_Tray" in ShrikeLab's HomeLab-PDU-V1, CERN-OHL-S v2:
//   https://github.com/Shrike-Lab/HomeLab-PDU-V1
// Taken from it: the 2.0 mm board slot, the 3.7 x 9.5 mm port window in a 2.5 mm
// wall, the rib depth and the 17 mm pitch.
// Changed 2026-12-26 by jerky676: rewritten in OpenSCAD, 8 modules instead of 5,
// no carrier PCB. Port windows open at the top. Added floor rails, front stops, screw-down M3 clamps and vents.
//
// Included by rack-power-panel.scad (role = "pd"). Coordinates are the tray's:
// x along the panel, y to the rear, z up. Parts face -x, USB-C faces the rear.

/* [PD module] MEASURE YOURS, then print pd-test.scad first */
pd_len    = 32;     // board length, USB-C edge to solder-pad edge (without the USB-C overhang)
pd_h      = 20;     // board width, which is its height when on edge
pd_slot   = 2.0;    // slot for the 1.6 mm board
pd_parts  = 10;     // tallest part above the board (preview and clearance)
pd_usb    = [3.7, 9.5]; // port window: thickness, width
pd_usb_dx = 1.45;   // port centre above the board's component face
pd_usb_dz = 0;      // port centre offset from the middle of the board

/* [PD layout] */
pd_pitch  = 17;
pd_gap    = 25;     // wider middle gap, room for the centre screw post
pd_x      = [for (i = [0 : 7]) 62 + pd_pitch * i + (i > 3 ? pd_gap - pd_pitch : 0)]; // component faces
pd_posts  = [47, 119.5, 200];   // top bar screw posts
pd_gs308_x = 36;                // GS308 lead notch
// three Wagos for +12 V, three for GND; the pockets share walls, with a gap for the centre post
pd_wago_pos = [for (i = [0 : 5]) [66.5 + 22.2 * i + (i > 2 ? 9.6 : 0), 21]];

/* [PD holder details] */
pd_lift   = 3;      // board's lower edge above the tray floor
pd_lip    = 1.0;    // grip on the component side (keep it off the parts)
pd_lip_b  = 3;      // grip on the bare back
pd_rib    = [1.4, 4.3]; // wall ribs: thickness, depth
pd_bar_w  = 6;      // top bar, front to back
pd_bar_t  = 4;      // top bar thickness above the boards
pd_post_d = 7;

/* [M3 clamps] (M3 x 8 into heat-set inserts, hole = standoff_hole) */
pd_wago_h     = 8.5;            // Wago height with the levers closed: MEASURE
pd_wago_posts = [50.6, 126.8, 203];
pd_fuse_h     = 9;              // main fuse holder height, lying flat: MEASURE
pd_fuse_posts = [fuse_pos[0] - 9.5, fuse_pos[0] + 9.5];
pd_cable_d    = 4.5;            // GS308 lead jacket: MEASURE
pd_cable_y    = 80;
pd_cable_posts = [pd_gs308_x - 6, pd_gs308_x + 6];
pd_cable_z    = wall_h - notch_depth + pd_cable_d - 0.8; // block top; the strap squeezes the cable by 0.8
pd_strap_t    = 4;

pd_z0 = floor_t + pd_lift;             // lower edge of the boards
pd_z1 = pd_z0 + pd_h;                  // upper edge
pd_y1 = tray_d - wall_t;               // rear wall, inner face
pd_y0 = pd_y1 - pd_len;                // solder-pad edge
pd_ym = pd_y1 - pd_len / 2;            // top bar centre
pd_zc = (pd_z0 + pd_z1) / 2;

// one cradle, added to the tray; x = component face
module pd_cradle(x) {
    // wall ribs: full height on the bare back; on the parts side, clear of the port
    translate([x + pd_slot, pd_y1 - pd_rib[1], 0]) cube([pd_rib[0], pd_rib[1] + 0.1, wall_h]);
    for (z = [[0, pd_z0 + 3], [pd_z1 - 3, wall_h]])
        translate([x - pd_rib[0], pd_y1 - pd_rib[1], z[0]]) cube([pd_rib[0], pd_rib[1] + 0.1, z[1] - z[0]]);
    // floor rail under the middle of the board (clear of the solder pads)
    difference() {
        translate([x - 1.6, pd_ym - 7, 0]) cube([pd_slot + 3.6, 14, pd_z0 + pd_lip_b]);
        translate([x, pd_ym - 8, pd_z0]) cube([pd_slot, 16, 10]);
        translate([x - 5, pd_ym - 8, pd_z0 + pd_lip]) cube([5.01, 16, 10]);
    }
    // front stop: touches only the middle of the edge, with a gusset toward the front
    translate([x + pd_slot / 2 - 3, pd_y0 - 0.3, 0]) rotate([90, 0, 90])
        linear_extrude(6) polygon([[0, 0], [0, pd_zc + 4], [-4, pd_zc + 4], [-12, floor_t], [-12, 0]]);
}

// port window, open at the top: the port overhangs the board, so the module has to drop in
module pd_window(x)
    translate([x - pd_usb_dx - pd_usb[0] / 2, pd_y1 - 1, pd_zc + pd_usb_dz - pd_usb[1] / 2])
        cube([pd_usb[0], wall_t + 2, wall_h]);

// warm air: a slot in the wall and one in the floor, behind each board
module pd_vents(x) {
    translate([x + 5, pd_y1 - 1, floor_t + 4]) cube([3, wall_t + 2, wall_h - floor_t - 8]);
    translate([x - 7, pd_ym - 11, -1]) cube([4, 22, floor_t + 2]);
}

module pd_post(x, y = pd_ym, top = pd_z1 - pd_lip) translate([x, y, 0]) cylinder(d = pd_post_d, h = top);
module pd_post_hole(x, y = pd_ym, top = pd_z1 - pd_lip) translate([x, y, top - 7]) cylinder(d = standoff_hole, h = 8);

// flat strap across screw posts, underside at z
module pd_strap(posts, y, z, w = 9) difference() {
    x0 = posts[0] - 4.5;
    translate([x0, y - w / 2, z]) cube([posts[len(posts) - 1] + 4.5 - x0, w, pd_strap_t]);
    for (x = posts) translate([x, y, z - 1]) {
        cylinder(d = 3.4, h = 20);
        translate([0, 0, 1 + pd_strap_t - 1.8]) cylinder(d = 6.2, h = 5);
    }
}
module pd_wago_bar()    pd_strap(pd_wago_posts, pd_wago_pos[0][1], floor_t + pd_wago_h);
module pd_fuse_strap()  pd_strap(pd_fuse_posts, fuse_pos[1], floor_t + pd_fuse_h);
module pd_cable_strap() pd_strap(pd_cable_posts, pd_cable_y, pd_cable_z);

// posts for the Wago bar and fuse strap, and the grooved block for the GS308 lead
module pd_clamp_posts() {
    for (x = pd_wago_posts) pd_post(x, pd_wago_pos[0][1], floor_t + pd_wago_h);
    for (x = pd_fuse_posts) pd_post(x, fuse_pos[1], floor_t + pd_fuse_h);
    translate([pd_gs308_x - 10, pd_cable_y - 4, 0]) cube([20, 8, pd_cable_z]);
}
module pd_clamp_cuts() {
    for (x = pd_wago_posts) pd_post_hole(x, pd_wago_pos[0][1], floor_t + pd_wago_h);
    for (x = pd_fuse_posts) pd_post_hole(x, fuse_pos[1], floor_t + pd_fuse_h);
    for (x = pd_cable_posts) pd_post_hole(x, pd_cable_y, pd_cable_z);
    translate([pd_gs308_x - pd_cable_d / 2, pd_cable_y - 5, wall_h - notch_depth]) cube([pd_cable_d, 10, 10]);
}

// top bar in its fitted position: M3 x 8 into heat-set inserts in the posts
module pd_bar(xs, posts) difference() {
    z = pd_z1 - pd_lip;
    x0 = posts[0] - 5;
    x1 = posts[len(posts) - 1] + 5;
    translate([x0, pd_ym - pd_bar_w / 2 - 1, z]) cube([x1 - x0, pd_bar_w + 2, pd_lip + pd_bar_t]);
    for (x = xs) translate([x, pd_ym - 10, z - 1]) cube([pd_slot, 20, 1 + pd_lip + 0.1]);
    for (x = posts) translate([x, pd_ym, z - 1]) {
        cylinder(d = 3.4, h = 20);
        translate([0, 0, 1 + pd_lip + pd_bar_t - 1.8]) cylinder(d = 6.2, h = 5);
    }
}

module pd_bar_print(xs, posts) translate([0, -pd_ym, pd_z1 + pd_bar_t]) rotate([180, 0, 0]) translate([0, -2 * pd_ym, 0]) pd_bar(xs, posts);

// flip a clamp whose top is at z = top, centred on y, onto the bed at y = 0
module pd_flip(y, top) translate([0, y, top]) rotate([180, 0, 0]) children();
module pd_clamps_print() {
    pd_bar_print(pd_x, pd_posts);
    translate([0, 14, 0]) pd_flip(pd_wago_pos[0][1], floor_t + pd_wago_h + pd_strap_t) pd_wago_bar();
    translate([50, 28, 0]) pd_flip(fuse_pos[1], floor_t + pd_fuse_h + pd_strap_t) pd_fuse_strap();
    translate([75, 28, 0]) pd_flip(pd_cable_y, pd_cable_z + pd_strap_t) pd_cable_strap();
}

// single-module test piece: same cradle, window, vents and posts on a small base
module pd_test() {
    x = 20; posts = [6, 32];
    difference() {
        union() {
            translate([0, pd_y0 - 14, 0]) cube([38, tray_d - pd_y0 + 14, floor_t]);
            translate([0, pd_y1, 0]) cube([38, wall_t, wall_h]);
            pd_cradle(x);
            for (p = posts) pd_post(p);
        }
        pd_window(x);
        pd_vents(x);
        for (p = posts) pd_post_hole(p);
    }
    translate([0, pd_y0 - 24, 0]) pd_bar_print([x], posts);
}
