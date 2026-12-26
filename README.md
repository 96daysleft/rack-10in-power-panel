# rack-10in-power-panel

A 3D-printable 1U power panel for a 10" rack. It powers **3× Raspberry Pi 3B+** and a **Netgear GS308** switch from a single 12 V brick. The only mains wiring is the brick's own cord, outside the rack.

![Panel layout](docs/layout.svg)

## How it works

```
Brick 12V ──► rear DC jack ──► 5A fuse ──► front rocker ──► Wago (+12V / GND)
                                                             ├──► GS308 barrel pigtail (12 V)
                                                             ├──► Buck #1 ──► micro-USB ──► Pi 1
                                                             ├──► Buck #2 ──► micro-USB ──► Pi 2
                                                             └──► Buck #3 ──► micro-USB ──► Pi 3
```

There is one buck converter per Pi, so a fault on one Pi doesn't take down the others.

### Expansion module (Pi 4–6)

A second 1U panel can run off the same brick. Panel 1 taps 12 V after its fuse and rocker and sends it out through an **XT30** pigtail to the expansion panel:

```
Panel 1 Wago ──► 221-413 ──► XT30 link out ──► 18 AWG jumper (<30 cm) ──► XT30 in
                                                                          │
Panel 2: (optional rocker) ──► Wago 221-415 ──► Buck 4–6 ──► Pi 4–6 ◄─────┘
```

- **One 60 W brick handles 6 Pi 3B+ total.** A third panel needs its own brick, or upgrade to a 12 V 7.5 A brick with a 7.5 A fuse.
- The link uses XT30, **not** a 5.5×2.1 barrel. If the brick got plugged into a barrel output by mistake, power would feed in behind the fuse and switch.
- The expansion panel has no fuse of its own: panel 1's 5 A fuse protects the whole chain.
- The GS308 has 7 usable ports, so going past 7 Pis also means adding a second switch.

| Device | Input | Typical draw | Worst case |
|---|---|---|---|
| Pi 3B+ ×3 | 5.1 V micro-USB | ~2–3 W each | ~5–6 W each |
| GS308 | 12 V barrel | ~2–3 W | ~4 W |

### Six-buck panel (Pi 1–6 in one 1U)

All six Pis and the GS308 can also run from **one** panel instead of main + expansion. It has the main module's input (DC jack, 5 A fuse, rocker), no link-out, and the bucks in two rows of three. The DC jack is on the **front panel**, between the LED and the vents, so the brick plugs in from the front:

```
Brick 12V ──► front DC jack ──► 5A fuse ──► rocker ──► Wago 221-415 ══ jumper ══ Wago 221-415   (+12V; GND the same)
                                                        ├──► GS308         ├──► Buck 3–6 ──► Pi 3–6
                                                        └──► Buck 1–2 ──► Pi 1–2
```

- **Wagos:** each rail needs 8 connections (input, GS308, 6 bucks), and a 221-415 has only 5 ports. Use two 221-415s per rail joined by a short jumper, which leaves exactly 8 usable ports. The front pair of pockets is for +12 V, the rear pair for GND.
- **Load:** about 44 W worst case on the 60 W brick (about 3.7 A through the 5 A fuse). That's the same load as main + expansion.
- **Heat:** six bucks lose about 4–5 W in a closed 1U tray. Print in PETG rather than PLA.
- **Trade-off:** it's one print and no XT30 link, but there's no room to grow past 6 Pis without a second brick.

![Six-buck panel](docs/six-panel-preview.png)

Wired up, with stand-in parts (`cad/six-assembly.scad`, a preview only, not for printing). Red is +12 V, black is GND, grey cables are the micro-USB and GS308 pigtails:

![Six-buck panel, wired, from the rear](docs/six-assembly.png)

![Six-buck panel, wired, top view (front panel at the bottom)](docs/six-assembly-top.png)

![Six-buck panel, wired, front: rocker, LED, DC jack](docs/six-assembly-front.png)

- **Panel LED:** both 221-415 pairs are full, so the LED's + wire piggybacks on the rocker's output tab (1 kΩ resistor in the lead), and its − wire shares GND Wago A's jumper port in a twin ferrule. An illuminated 3-pin rocker avoids the extra wires entirely.

### Six-output carrier PCB (fully assembled)

A 160 × 84 mm, 2-layer board that replaces the bucks, the Wagos and all the internal wiring of the six-buck panel. Every part is a catalogue part, so the fab (e.g. PCBWay) can assemble the whole board, and every off-board wire lands in a screw terminal. There's nothing to solder.

![Six-output carrier PCB](docs/six-carrier-3d.png)

- **Per Pi:** a RECOM **R-78B5.0-2.0** drop-in switching regulator (5 V, 2 A), 10 µF in / 22 µF out ceramic capacitors, a green status LED, and a screw terminal on the rear edge lined up with that Pi's tray notch.
- **Front edge:** each terminal sits behind its panel part, so every lead is short. On the left, `PANEL LED` (2.2 kΩ on board, so use a plain 5 mm LED; **+** is the anode) and `ROCKER` (bridge it if you have no rocker). On the right, `12V IN` (from a pre-wired 5.5×2.1 panel jack) and the 5 A mini blade fuse. The front terminals' wire entries face into the board, so the leads loop over and drop in from behind.
- **Rear edge:** `GS308` (switched 12 V) and `PI1`–`PI6` (5 V). Each terminal is marked **+** and **−**.
- **What you wire:** the panel jack lead, the rocker, the panel LED, the GS308 lead and six micro-USB pigtails, all into screw terminals.
- **Load:** each regulator delivers up to 2 A (a Pi 3B+ needs about 1.3 A worst case without USB drives). The output is a fixed 5.0 V, so keep the pigtails short and 20–22 AWG.
- **Tray:** [`cad/six-pcb-panel.scad`](cad/six-pcb-panel.scad) (`role = "six-pcb"`). Four standoffs with M3 heat-set inserts hold the board, and there are no pockets or zip-tie slots. The front-panel jack sits at x = 150, over the board's empty front-right corner, so it clears the fuse and terminals; the vents skip around it.

![Six-output carrier panel](docs/six-pcb-panel-preview.png)

Fit check with stand-ins for the tall parts (regulators, terminals, fuse) and the leads ([`cad/six-pcb-assembly.scad`](cad/six-pcb-assembly.scad), a preview only):

![Carrier board in the tray, from the rear](docs/six-pcb-assembly.png)

![Carrier board in the tray, top view (front panel at the bottom)](docs/six-pcb-assembly-top.png)

![Carrier panel, front: rocker, LED, DC jack](docs/six-pcb-assembly-front.png)

- **Heights:** the board sits on 6 mm standoffs; the regulators top out about 27.6 mm above the tray floor, under 1U.

Schematic: [`docs/six-carrier-schematic.pdf`](docs/six-carrier-schematic.pdf). Everything is generated by [`pcb/generate.py`](pcb/generate.py). Edit the script, not the `.kicad_*` files, then run:

```bash
pcb/build.sh
```

It runs ERC and DRC with schematic parity (the build fails on any error and lists every warning), then writes to `pcb/out/`:

| File | For |
|---|---|
| `six-carrier-gerbers.zip` | PCB fabrication (Gerbers + drill) |
| `six-carrier-bom.csv` | Assembly BOM: designators, value, footprint, part number |
| `six-carrier-pos.csv` | Assembly placement, origin at the board's bottom-left corner |
| `six-carrier-schematic.pdf`, `-3d.png`, `-top.svg` | Review |

**Current status (v1.0):** ERC 0 violations; DRC 0 errors, 0 unconnected, 0 parity issues. One cosmetic silkscreen warning (D4's reference touches its own outline). Not yet fabricated or printed. Before ordering, check the R-78B and terminal stock and part numbers in PCBWay's quote. Also check which way the terminals' wire entry faces: the front three are meant to face into the board, the rear seven toward the rear edge.

### Switched board (8 USB-C channels, draft v0.3)

An 8-channel board where every channel has its own **fuse → 5 V regulator → USB-C source controller → USB-C output**, so the ports are safe for any USB-C device. One main rocker on the front panel switches all 8, and a PWR LED shows it is on. A short USB-C to micro-USB cable runs from each port to a Pi. A separate fused **12 V AUX** plug feeds the GS308. The 12 V brick plugs into a barrel jack at the board's front-left corner, through the front panel.

![Switched board](docs/switched-annotated.png)

![Switched board, from the front edge](docs/switched-front-iso.png)

Design notes, power budget and fit questions are in [`docs/switched-board.md`](docs/switched-board.md). Build with `pcb/switched/build.sh`. Tray and panel: [`cad/switched-panel.scad`](cad/switched-panel.scad) (the main rocker, PWR LED, a vent band and the DC jack on the front, rear windows for the USB-C ports and the AUX plug), plus a printed USB clamp bar, [`cad/switched-usb-clamp.scad`](cad/switched-usb-clamp.scad), that screws down over the USB-C row for strain relief.

![Switched board in its tray](docs/switched-assembly.png)

**Status:** ERC/DRC clean, and the tray renders cleanly. Not fabricated or printed.

### PD panel (8 USB-C PD modules, no PCB, draft)

Eight off-the-shelf PD65W USB-C modules stand on edge along the rear wall, wired by hand from the same jack, 5 A fuse, rocker and Wagos as the six-buck panel. No custom PCB.

![PD panel](docs/pd-assembly.png)

```
Brick 12V ─► front DC jack ─► 5A fuse ─► rocker ─► 3× Wago 221-415 per rail ─┬─► GS308 (12 V direct)
                                                                            └─► PD modules 1–8 ─► USB-C to micro-USB ─► Pis
```

![PD panel, top view (front panel at the bottom)](docs/pd-assembly-top.png)

- **Holder:** each board drops into a slot at the rear wall and a rail on the floor. A front stop takes the push when you plug a cable in, the rear wall takes the pull, and a screw-down top bar stops the boards tipping.
- **M3 clamps instead of zip ties:** four printed clamps ([`cad/pd-clamps.scad`](cad/pd-clamps.scad)) hold the modules, the Wagos, the main fuse holder and the GS308 lead. They take 10 × M3 × 8 screws into heat-set inserts. The Wago bar covers the levers, so wire and test first, then fit it. Tighten it gently.
- **Print [`cad/pd-test.scad`](cad/pd-test.scad) first.** The defaults assume a 32 × 20 mm board. Measure yours and set `pd_len`, `pd_h`, `pd_usb_dx` and `pd_usb_dz`, plus `pd_wago_h`, `pd_fuse_h` and `pd_cable_d` for the clamps, in [`cad/pd-holder.scad`](cad/pd-holder.scad). Check that the rail and bar don't touch any parts near the board's edges.
- **Buy** modules with an 8–30 V input and bare solder pads. From 12 V, expect 5 and 9 V, and about 12 V at best. There is no 20 V, so no 65 W laptop charging.
- **Wago ports, per rail:** A = input, GS308, link to B, 2 modules. B = link to A, link to C, 3 modules. C = link to B, panel LED, 3 modules.
- **Fusing:** there's no room for eight inline blade holders. Put a 2 A axial pigtail fuse, in heat-shrink, in each module's + lead, so one shorted module doesn't blow the 5 A main fuse.
- **Cables:** USB-C to micro-USB with the 5.1 kΩ CC resistor. Without it the port stays off.
- **Shared power:** all eight ports share the 60 W brick. Fast-charging a phone or laptop can pull it down and reset the Pis.

**Status:** renders cleanly, and stand-in parts clear the tray and clamps. Not printed, and not checked against a real module.

## Repo layout

| Path | What |
|---|---|
| [`cad/rack-power-panel.scad`](cad/rack-power-panel.scad) | Parametric OpenSCAD model (panel + tray). Main module by default. |
| [`cad/expansion-panel.scad`](cad/expansion-panel.scad) | Expansion module: includes the main model with `role = "expansion"` |
| [`cad/six-panel.scad`](cad/six-panel.scad) | Six-buck panel: all six Pis in one 1U (`role = "six"`) |
| [`cad/six-assembly.scad`](cad/six-assembly.scad) | Six-buck panel with stand-in parts and wiring (preview only) |
| [`cad/six-pcb-panel.scad`](cad/six-pcb-panel.scad) | Panel and tray for the six-output carrier PCB (`role = "six-pcb"`) |
| [`cad/six-pcb-assembly.scad`](cad/six-pcb-assembly.scad) | Carrier board in its tray with stand-in parts and leads (fit check only) |
| [`cad/switched-panel.scad`](cad/switched-panel.scad) | Panel and tray for the switched board (`role = "switched"`) |
| [`cad/switched-usb-clamp.scad`](cad/switched-usb-clamp.scad) | USB clamp bar for the switched board (`part = "usb_clamp"`) |
| [`cad/switched-assembly.scad`](cad/switched-assembly.scad) | Switched board in its tray with stand-in parts and the main rocker (fit check only) |
| [`pcb/`](pcb/) | Six-output carrier PCB, generated by [`pcb/generate.py`](pcb/generate.py) |
| [`pcb/switched/`](pcb/switched/) | Eight-channel switched board, generated by [`pcb/switched/generate.py`](pcb/switched/generate.py) ([design notes](docs/switched-board.md)) |
| [`cad/pd-panel.scad`](cad/pd-panel.scad) | PD panel: eight USB-C PD modules on edge (`role = "pd"`) |
| [`cad/pd-holder.scad`](cad/pd-holder.scad) | The PD module holder and its dimensions (derived from ShrikeLab's PDU, see [Credits](#credits)) |
| [`cad/pd-clamps.scad`](cad/pd-clamps.scad), [`cad/pd-test.scad`](cad/pd-test.scad) | PD panel M3 clamps, and a one-module test piece |
| [`cad/pd-assembly.scad`](cad/pd-assembly.scad) | PD panel with stand-in parts and wiring (preview only) |
| [`cad/render.sh`](cad/render.sh) | Renders every variant to STL + PNG and fails on warnings or a non-manifold mesh |
| [`docs/layout.svg`](docs/layout.svg) | Front and top view with dimensions, drawn to scale |
| [`BOM.md`](BOM.md) | Bill of materials |

## Before printing

The model is parametric. Measure your parts and change the values at the top of the `.scad` file:

1. `ear_pitch` (236.5): your rack's hole spacing, center to center.
2. `buck_in` ([22, 20]): the pocket size for your buck module.
3. `jack_d` (12.2): use 8.2 for an M8-body DC jack. `jack_side` (`"rear"` or `"front"`) puts it in the rear wall or on the front panel at `jack_front_x`. The main panel uses the rear; the six-buck panel sets `"front"` in `six-panel.scad`.
4. `rocker` ([19.4, 13.1]): the cutout for your rocker switch.
5. `tray_w` (210): this must fit between your rack rails.

To export an STL:

```bash
openscad -o rack-power-panel.stl cad/rack-power-panel.scad
```

```bash
openscad -o expansion-panel.stl cad/expansion-panel.scad
```

```bash
openscad -o six-panel.stl cad/six-panel.scad
```

Or render all variants (STL + PNG preview) to `cad/out/` and check them:

```bash
cad/render.sh
```

It finds `openscad` on your PATH or an OpenSCAD AppImage in `~/AppImages` (or set `OPENSCAD=/path/to/openscad`). It fails if OpenSCAD reports a warning, an error or a non-manifold mesh.

All the files share every dimension, so a change in `rack-power-panel.scad` carries over to the other variants. To change just one variant, override the parameter in its wrapper file below the `include`. The six-buck layout has its own parameters (`buck6_x`, `buck6_y`, `wago6_pos`, `pi6_notch_x`).

The drawing in `docs/layout.svg` shows the main module before the link-out was added.

| | Main | Expansion | Six-buck |
|---|---|---|---|
| Input | 5.5×2.1 DC jack (rear wall) | XT30 pigtail through a rear notch | 5.5×2.1 DC jack (front panel) |
| Fuse | 5 A inline, with tie-down | none | 5 A inline, with tie-down |
| Rocker | yes | optional (`expansion_rocker`) | yes |
| Bucks | 3, one row | 3, one row | 6, two rows of three |
| Wago | 221-415 + 221-413 | 221-415 | 4× 221-415 |
| Rear notches | link out, GS308, Pi ×3 | link in, Pi ×3 | GS308, Pi ×6 |
| Strain relief | zip slots at the link-out | zip slots at the link-in | none (no link) |

**Printing:** print with the tray floor on the bed and the front panel standing up, so nothing needs supports. PETG is preferred. If your parts differ from the defaults, print a thin test strip of the front panel first to check the rack holes and the switch cutout.

## Bring-up checklist

1. Power the 12 V bus with nothing connected and check polarity at each Wago output.
2. Measure each buck's output. It should read **5.1–5.2 V**.
3. Check that the GS308 pigtail is **center-positive**.
4. Connect the devices, boot, and run `vcgencmd get_throttled` on each Pi. `0x0` means no under-voltage.

## Status

All three variants render cleanly in OpenSCAD 2021.01 (no warnings, manifold meshes). Nothing has been test-printed yet, so expect to adjust the model after a test print.

## Credits

The PD module holder in `cad/pd-holder.scad` is derived from the PCB tray in [ShrikeLab's HomeLab-PDU-V1](https://github.com/Shrike-Lab/HomeLab-PDU-V1), licensed under CERN-OHL-S v2. The file header lists what was taken and what changed.

## License and disclaimer

Licensed under the [CERN Open Hardware Licence Version 2 - Strongly Reciprocal](LICENSE) (CERN-OHL-S-2.0). You may use, modify, share and sell this design. If you pass on a modified version, or a product made from it, you must make its source available under the same licence.

**Use at your own risk.** This is a hobby design, provided as is with no warranty, and the author accepts no liability to the extent the law allows. Most of it has not been built or tested. Check polarity, voltages, fusing and temperatures yourself before connecting equipment or leaving it running unattended.

Source: https://github.com/96daysleft/rack-10in-power-panel
