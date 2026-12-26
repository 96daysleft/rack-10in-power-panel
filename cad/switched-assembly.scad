// Switched board (pcb/switched) in its tray, with stand-ins for the tall parts,
// the main rocker and its leads, and the brick plug in the front jack, for a fit check only (not for printing).
// Board positions are KiCad coordinates from pcb/switched/generate.py, converted
// to tray coordinates with sw_t() (rack-power-panel.scad).
include <switched-panel.scad>
use <six-assembly.scad>   // wire()

$fn = 16;
RED = "red"; BLK = [0.15, 0.15, 0.15]; CAB = [0.25, 0.25, 0.28]; YEL = "gold";

board_z = floor_t + standoff_h;   // underside of the board
top     = board_top;
NCH     = 8;
function x0(k) = 125 + 21 * k;    // channel k's left edge (KiCad), CH_X0 + CH_P * k

module at(p, z = top) { q = sw_t(p); translate([q[0], q[1], z]) children(); }

// Keystone 3568 holder with a mini blade fuse; xl/yt = courtyard's left/front corner
module fuse(xl, yt) at([xl, yt]) {
    color([0.1, 0.1, 0.1]) cube([16.6, 7.4, 7.6]);
    color("tan") translate([2.8, 1.8, 7.6]) cube([10.9, 3.8, 9]);
}
// R-78B plugged into a 3-pin SIP socket (the default). reg_socket_h is how far the socket
// lifts the module: about 3-4 mm for a turned-pin SIP socket, 8.5 mm for a plain female
// header. 8.5 is the worst case.
reg_socket_h = 8.5;
module regulator(pin1) {
    at([pin1 - 1.27, REG_Y - 1.25]) color([0.05, 0.05, 0.05]) cube([7.62, 2.5, reg_socket_h]);           // socket
    at([pin1 - 3.21, REG_Y - 2], top + reg_socket_h) color([0.12, 0.12, 0.12]) cube([11.5, 8.5, 17.5]); // module
}
REG_Y = 145;
// MSTBA header + MSTB plug pushed in from the rear; pin1 = KiCad x of pin 1
module plug(pin1) {
    at([pin1 - 4.07, 170.6]) color("limegreen") cube([13.2, 13.9, 8.5]);              // header
    at([pin1 - 2.55, 184.5], top + 0.6) color("green") cube([10.2, 15, 11.5]);       // plug
    for (dx = [0, 5.08])                                                             // pigtail out the back
        wire([[sw_t([pin1 + dx, 0])[0], sw_t([0, 199])[1], top + 6],
              [sw_t([pin1 + dx, 0])[0], sw_t([0, 199])[1] + 12, top + 3]], dx == 0 ? RED : BLK, 1.8);
}
// GCT USB4125 receptacle at the rear edge + a USB-C to micro-USB cable plugged in
module usbc(cx) {
    at([cx - 4.47, 177.2]) color("silver") cube([8.94, 7.3, 3.2]);
    at([cx - 6, 184.6], top + 1.6 - 3.25) color([0.1, 0.1, 0.1]) cube([12, 22, 6.5]);   // overmould
    wire([[sw_t([cx, 0])[0], sw_t([0, 206])[1], top + 1.6], [sw_t([cx, 0])[0], sw_t([0, 222])[1], top - 1]], [0.15, 0.15, 0.15], 3.5);
}
module led(cx) at([cx, 100.6], top + sw_led_h) rotate([-90, 0, 0]) {
    color("lime") cylinder(d = 3, h = 5.3);
    color("silver") for (dx = [-1.27, 1.27]) translate([dx, 0, 5.3]) cylinder(d = 0.5, h = 6.4);
}
// J20: Phoenix MSTBVA vertical header + MSTB plug from above; pin1 = KiCad x of pin 1
J20 = [129, 107.5];
module rocker_header() {
    at([J20[0] - 3.65, J20[1] - 4.91]) color("limegreen") cube([12.4, 8.8, 8]);           // header
    at([J20[0] - 2.55, J20[1] - 4.5], top + 8) color("green") cube([10.2, 8, 12]);       // plug
}
// KCD1 / T85 style 2-pin mini rocker, mounted vertically; x = centre (tray).
// Bezel and paddle in front of the panel, body behind it (from the 2 mm recess),
// two 4.8 mm spade terminals stacked on the centreline at the back.
module rocker(x) {
    rz = sw_rocker_z;
    color([0.12, 0.12, 0.12]) translate([x - 7.5, -panel_t - 2.5, rz - 10.5]) cube([15, 2.5, 21]);        // bezel
    color("red") translate([x - 5.5, -panel_t - 5, rz - 8.5]) rotate([-12, 0, 0]) cube([11, 3, 17]);   // paddle
    color([0.15, 0.15, 0.15]) translate([x - 6.5, -(panel_t - sw_rocker_t), rz - 9.5]) cube([13, 16, 19]); // body
    color("silver") for (dz = [-4.5, 4.5]) translate([x - 2.4, 14, rz + dz - 0.4]) cube([4.8, 7, 0.8]);    // spades
}
module main_switch() {
    x = sw_t([sw_rocker_x, 0])[0];
    rocker(x);
    // spades -> flag receptacles -> leads over to the J20 plug's top
    j = sw_t(J20);
    for (i = [0, 1]) {
        sz = sw_rocker_z + (i ? 4.5 : -4.5);
        color("royalblue") translate([x - 3, 20.5, sz - 3]) cube([6, 4, 6]);
        wire([[x - 1 + 2 * i, 22.5, sz - 3], [x - 8, 22, top + 24],
              [j[0] + 5.08 * i, j[1], top + 24], [j[0] + 5.08 * i, j[1], top + 20]],
             i ? YEL : RED, 1.2);
    }
}

module board() {
    o = sw_t([100, 100]);
    color("darkgreen") translate([o[0], o[1], board_z]) cube([sw_size[0], sw_size[1], 1.6]);
    // input section
    fuse(107.67, 148.03);                                       // F1 main fuse
    at([106.5, 126]) color([0.1, 0.2, 0.6]) cylinder(d = 10, h = 16);   // C17 470 uF
    at([109.5, 137.5]) color([0.2, 0.2, 0.2]) cube([10, 5, 2.5]);       // D10 TVS
    plug(117);                                                          // J19, 12 V AUX out (GS308)
    fuse(107.74, 155.63);                                               // F10 AUX fuse
    // J18 barrel jack (CUI PJ-063AH), opening at the front edge, with the brick's plug
    // coming in through the front panel
    at([sw_jack_x - 4.5, 100]) color([0.15, 0.15, 0.15]) cube([9, 14.1, 11]);
    at([sw_jack_x, 100], top + sw_jack_h) rotate([90, 0, 0]) {
        color([0.1, 0.1, 0.1]) cylinder(d = 9.5, h = 18);                // plug overmould
        color([0.1, 0.1, 0.1]) translate([0, 0, 18]) cylinder(d = 4, h = 14); // brick cable
    }
    led(sw_led_x[0]);
    rocker_header();
    for (k = [0 : NCH - 1]) {
        fuse(x0(k) + 1.74, 122.63);
        regulator(x0(k) + 7.58);
        usbc(x0(k) + 8.5);
    }
}

translate([tray_x0, -0.5, 0]) { board(); main_switch(); }
translate([tray_x0, -0.5, 0]) color([0.95, 0.55, 0.1]) usb_clamp();   // printed USB clamp bar (orange)
