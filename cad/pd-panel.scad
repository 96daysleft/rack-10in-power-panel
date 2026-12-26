// SPDX-License-Identifier: CERN-OHL-S-2.0
// 10-inch rack, 1U power panel: eight USB-C PD modules on edge, wired by hand.
//
//   12 V brick -> front DC jack -> 5 A fuse -> front rocker -> 3x Wago 221-415 per rail
//     -> GS308 lead (12 V)
//     -> 8x PD module -> USB-C to micro-USB cable -> Pi
//
// This file is the panel and tray. pd-holder.scad has the module cradles and the
// M3 clamps (derived from ShrikeLab's HomeLab-PDU-V1, see its header).
//
// Print with the tray floor on the bed (front panel stands up), PETG preferred.
// All dimensions in mm. Measure your actual parts and adjust the parameters.

$fn = 48;

/* [Rack] */
panel_w   = 254;    // 10" front panel width
panel_h   = 44.0;   // 1U is 44.45; leave a little clearance
panel_t   = 4;
ear_pitch = 236.5;  // rack hole centre-to-centre (check your rack)
hole_z    = [6.1, 37.9];
slot_w    = 6.5;    // fits M6 / M5 rack screws
slot_l    = 10;

/* [Tray] */
tray_w  = 210;      // must fit between the rack rails (~222 mm on most 10" racks)
tray_d  = 90;
floor_t = 2.5;
wall_t  = 2.5;
wall_h  = 26;

/* [Front panel cutouts] (x from the panel's left edge) */
rocker     = [19.4, 13.1]; // KCD1-style snap-in rocker
rocker_x   = 45;
led_d      = 5.2;          // 5 mm LED (needs ~1k resistor at 12 V); 0 = omit
led_x      = 90;
vent_x0    = 110;
vent_x1    = 225;
vent_w     = 3;
vent_pitch = 7;
vent_h     = 26;

/* [DC input jack] */
jack_side    = "front"; // [front, rear]
jack_d       = 12.2;    // panel-mount 5.5x2.1 jack, M12 body (8.2 for M8 type)
jack_front_x = 70;      // front: x from the panel's left edge, clear of the rocker and first Wago
jack_x       = 20;      // rear: x from the tray's left edge
jack_z       = 13;      // rear: centre height; leaves room for the nut above the floor

/* [Tray parts] (centres, tray coordinates) */
notch_w       = 7;            // GS308 lead notch, open at the top
notch_depth   = 12;
wago_in       = [20.6, 19];   // Wago 221-415 footprint
pocket_h      = 5;
pocket_wall   = 1.6;
fuse_pos      = [20, 62];     // main inline fuse holder
standoff_hole = 4.0;          // M3 heat-set insert (use 2.5 to self-tap an M3 screw)

part    = "all";              // [all, pd_clamps, pd_test] all = panel + tray
tray_x0 = (panel_w - tray_w) / 2;

include <pd-holder.scad>

// ---------- front panel ----------
module panel_2d() difference() {
    square([panel_w, panel_h]);
    // rack ear slots
    for (x = [(panel_w - ear_pitch) / 2, (panel_w + ear_pitch) / 2], z = hole_z)
        translate([x, z])
            hull() for (dx = [-(slot_l - slot_w) / 2, (slot_l - slot_w) / 2])
                translate([dx, 0]) circle(d = slot_w);
    translate([rocker_x - rocker[0] / 2, panel_h / 2 - rocker[1] / 2]) square(rocker);
    if (led_d > 0) translate([led_x, panel_h / 2]) circle(d = led_d);
    if (jack_side == "front") translate([jack_front_x, panel_h / 2]) circle(d = jack_d);
    for (x = [vent_x0 : vent_pitch : vent_x1 - vent_w])
        translate([x, (panel_h - vent_h) / 2]) square([vent_w, vent_h]);
}

module front_panel() rotate([90, 0, 0]) linear_extrude(panel_t) panel_2d();

// ---------- tray ----------
module pocket(inner) {
    o = inner + [2, 2] * pocket_wall;
    difference() {
        translate([-o[0] / 2, -o[1] / 2, 0]) cube([o[0], o[1], floor_t + pocket_h]);
        translate([-inner[0] / 2, -inner[1] / 2, floor_t]) cube([inner[0], inner[1], pocket_h + 1]);
        // wire openings on all four sides (leaves corner posts)
        translate([-(inner[0] - 6) / 2, -o[1] / 2 - 1, floor_t]) cube([inner[0] - 6, o[1] + 2, pocket_h + 1]);
        translate([-o[0] / 2 - 1, -(inner[1] - 6) / 2, floor_t]) cube([o[0] + 2, inner[1] - 6, pocket_h + 1]);
    }
}

module tray() translate([tray_x0, -0.5, 0]) difference() {
    union() {
        cube([tray_w, tray_d, floor_t]);
        cube([wall_t, tray_d, wall_h]);                                     // left wall
        translate([tray_w - wall_t, 0, 0]) cube([wall_t, tray_d, wall_h]);  // right wall
        translate([0, tray_d - wall_t, 0]) cube([tray_w, wall_t, wall_h]);  // rear wall
        for (w = pd_wago_pos) translate([w[0], w[1], 0]) pocket(wago_in);
        for (x = pd_x) pd_cradle(x);
        for (x = pd_posts) pd_post(x);
        pd_clamp_posts();
    }
    for (x = pd_x) { pd_window(x); pd_vents(x); }
    for (x = pd_posts) pd_post_hole(x);
    pd_clamp_cuts();
    // GS308 lead notch (open from the top)
    translate([pd_gs308_x - notch_w / 2, tray_d - wall_t - 1, wall_h - notch_depth])
        cube([notch_w, wall_t + 2, notch_depth + 1]);
    if (jack_side == "rear")
        translate([jack_x, tray_d + 1, jack_z]) rotate([90, 0, 0]) cylinder(d = jack_d, h = wall_t + 2);
}

if (part == "pd_clamps") pd_clamps_print();
else if (part == "pd_test") pd_test();
else { front_panel(); tray(); }
