// SPDX-License-Identifier: CERN-OHL-S-2.0
// PD panel with stand-in parts, for a visual fit check only (not for printing).
include <pd-panel.scad>
$fn = 24;
BLK = [0.15, 0.15, 0.15];
module wire(pts, c, d = 1.8) color(c) for (i = [0 : len(pts) - 2])
    hull() { translate(pts[i]) sphere(d = d); translate(pts[i + 1]) sphere(d = d); }

module pd_module(x) {
    color("seagreen") translate([x + 0.2, pd_y0, pd_z0]) cube([1.6, pd_len, pd_h]);
    color("silver") translate([x + 0.2 - 3.2, pd_y1 - 6.5, pd_zc - 4.5]) cube([3.2, 7.5, 9]);               // USB-C
    color("dimgray") translate([x - 4.8, pd_y1 - 19, pd_zc - 5]) cube([5, 10, 11]);                          // coil
    color("gainsboro") for (p = [[pd_y1 - 13, pd_z0 + 5], [pd_y0 + 7, pd_z1 - 5.5]])
        translate([x + 0.2, p[0], p[1]]) rotate([0, -90, 0]) cylinder(d = 6.3, h = 7.7);                    // capacitors
    color(BLK) translate([x - pd_usb_dx - 3.3, tray_d + 0.5, pd_zc - 6]) cube([6.6, 18, 12]);               // plug
    wire([[x - pd_usb_dx, tray_d + 18, pd_zc], [x - pd_usb_dx, tray_d + 32, pd_zc - 6]], BLK, 3.6);
}
wago_top = floor_t + 8.5;
module leads(i) {
    x = pd_x[i];
    // ports per rail: A = input, GS308, link, 2 modules; B = 2 links, 3 modules; C = link, LED, 3 modules
    n = i < 2 ? 0 : i < 5 ? 1 : 2;
    k = i < 2 ? i + 3 : i < 5 ? i : i - 3;
    p = pd_wago_pos[n];  g = pd_wago_pos[3 + n];
    wire([[x + 1, pd_y0 + 2, pd_z0 + 2], [x + 6, pd_y0 - 5, 8], [p[0] - 8 + 4 * k, 36, 7], [p[0] - 8 + 4 * k, 30, 7]], "red");
    // 2 A slow-blow axial fuse in heat-shrink, on the red lead near the Wago
    a = [p[0] - 8 + 4 * k, 36, 7];  d = [x + 6, pd_y0 - 5, 8] - a;  u = d / norm(d);
    wire([a + 1 * u, a + 13 * u], [1, 0.8, 0.1], 3.2);
    wire([[x + 1, pd_y0 + 2, pd_z1 - 2], [x + 6, pd_y0 - 7, 14], [g[0] - 8 + 4 * k, 38, 11], [g[0] - 8 + 4 * k, 30, 7]], BLK);
}

translate([tray_x0, -0.5, 0]) {
    for (i = [0 : 7]) { pd_module(pd_x[i]); leads(i); }
    color("orange") { pd_bar(pd_x, pd_posts); pd_wago_bar(); pd_fuse_strap(); pd_cable_strap(); }
    wire([[pd_gs308_x + 2, 60, 9], [pd_gs308_x, 74, 16], [pd_gs308_x, 84, 16], [pd_gs308_x, 105, 14]], BLK, 4.3);
    for (i = [0 : 5]) translate([pd_wago_pos[i][0] - 10.1, pd_wago_pos[i][1] - 9.4, floor_t]) {
        color([0.85, 0.85, 0.85]) cube([20.2, 18.8, 8.5]);
        color(i < 3 ? "red" : BLK) for (k = [0 : 4]) translate([0.9 + 4 * k, 2, 8.4]) cube([2.8, 11, 0.1]);
    }
    color(BLK) translate([fuse_pos[0] - 5, fuse_pos[1] - 12, floor_t]) cube([10, 24, 9]);
    color(BLK) translate([rocker_x - tray_x0 - rocker[0] / 2, -4.5, panel_h / 2 - rocker[1] / 2]) cube([rocker[0], 21, rocker[1]]);
    translate([jack_front_x - tray_x0, 0, panel_h / 2]) rotate([-90, 0, 0]) {
        color("silver") cylinder(d = 10, h = 12);
        color("silver") cylinder(d = 16, h = 2.5);
        color(BLK) translate([0, 0, -20]) cylinder(d = 10, h = 16);
    }
    color("lime") translate([led_x - tray_x0, -5, panel_h / 2]) rotate([-90, 0, 0]) cylinder(d = 5, h = 9);
}
