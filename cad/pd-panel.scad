// SPDX-License-Identifier: CERN-OHL-S-2.0
// PD panel: eight USB-C PD modules on edge, wired by hand (no PCB).
// Holder derived from ShrikeLab's HomeLab-PDU-V1, see pd-holder.scad.
include <rack-power-panel.scad>
role         = "pd";
jack_side    = "front";  // "rear" puts it in the rear wall at jack_x instead
jack_front_x = 70;       // clear of the rocker and the first Wago
led_x        = 90;
