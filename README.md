# rack-10in-power-panel

A 3D-printable 1U power panel for a 10" rack. Eight off-the-shelf USB-C PD modules power **Raspberry Pi 3B+** nodes, and a 12 V lead powers a **Netgear GS308** switch, all from one 12 V brick. There is no custom PCB, and no mains wiring inside the rack.

![PD panel, from the rear](docs/pd-assembly.png)

**Status:** draft. It renders cleanly and stand-in parts clear the tray and clamps, but it hasn't been printed or checked against a real module.

## How it works

```
Brick 12V ─► front DC jack ─► 5A fuse ─► rocker ─► 3× Wago 221-415 per rail ─┬─► GS308 (12 V direct)
                                                                            └─► 2A slow-blow ─► PD module (×8) ─► USB-C to micro-USB ─► Pi
```

![Top view (front panel at the bottom)](docs/pd-assembly-top.png)

![Front: rocker, DC jack, LED, vents](docs/pd-assembly-front.png)

- **Holder:** each module stands on edge. It drops into a slot at the rear wall and a rail on the floor. A front stop takes the push when you plug a cable in, the rear wall takes the pull, and a screw-down bar stops the modules tipping.
- **M3 clamps:** four printed clamps hold the modules, the Wagos, the main fuse holder and the GS308 lead. They take 10 × M3 × 8 screws into heat-set inserts.
- **Power budget:** all eight ports and the GS308 share the 60 W brick. A Pi 3B+ draws 5–6 W at worst, so eight Pis plus the switch come to about 50 W, before the modules' own losses. Fast-charging a phone or laptop from a spare port can overload the brick and reset the Pis.
- **Voltages:** from a 12 V input, expect 5 and 9 V, and about 12 V at best. There is no 20 V, so no 65 W laptop charging.

## Wiring

Ports on the three Wagos of each rail:

| Wago | +12 V rail | GND rail |
|---|---|---|
| A | Rocker output, GS308, link to B, modules 1–2 | Jack −, GS308, link to B, modules 1–2 |
| B | Link to A, link to C, modules 3–5 | Link to A, link to C, modules 3–5 |
| C | Link to B, panel LED (through 1 kΩ), modules 6–8 | Link to B, panel LED, modules 6–8 |

![The three Wagos of each rail joined by 18 AWG links: A to B, and B to C](docs/wago-links.svg)

Four 18 AWG links in total: two red, two black. Never link a +12 V Wago to a GND one.

- **Module fuses:** there's no room for eight inline blade holders. Solder a **2 A slow-blow axial pigtail fuse, rated 32 V DC or higher**, into each module's + lead, so one shorted module is less likely to take down the rest.
  - **Why this type:** a Pi 3B+ draws only about 0.6 A at 12 V, so 2 A leaves plenty of room. Slow-blow ignores the surge when a module powers up.
  - **Fitting:** put it close to the Wago so it protects most of the wire. It works either way round. Cover the fuse and both joints with heat-shrink.
  - **Limits:** a blown fuse has to be cut out and replaced. In a hard short the brick may shut down before the fuse blows, and everything stays off until you disconnect the bad module.

![One module's wiring: the 2 A slow-blow fuse goes in the red wire, close to the +12 V Wago](docs/module-fuse.svg)

The fuses are the yellow sleeves on the red wires in the pictures above.

- **Wire:** 18 AWG for the input and links, 20 AWG or thicker for the modules.
- **Pi cables:** USB-C to micro-USB, 30 cm or shorter, **with the 5.1 kΩ CC resistor**. Store-bought cables should have it. To make your own by cutting USB-C to USB-C cables in half, see [`docs/usb-c-cables.md`](docs/usb-c-cables.md).

## Printing

1. **Print [`cad/pd-test.scad`](cad/pd-test.scad) first.** It holds one module. Check the fit, and that the rail and bar don't touch any parts near the board's edges.
2. **Measure your parts** and set these in [`cad/pd-holder.scad`](cad/pd-holder.scad):

   | Parameter | Default | What |
   |---|---|---|
   | `pd_len`, `pd_h` | 32, 20 | Module board size |
   | `pd_usb_dx`, `pd_usb_dz` | 1.45, 0 | USB-C port position |
   | `pd_wago_h` | 8.5 | Wago height, levers closed |
   | `pd_fuse_h` | 9 | Main fuse holder height |
   | `pd_cable_d` | 4.5 | GS308 lead diameter |

3. **Check the rack and panel values** in [`cad/pd-panel.scad`](cad/pd-panel.scad): `ear_pitch` (hole spacing), `tray_w` (must fit between the rails), `rocker`, `jack_d` (12.2 for an M12 jack, 8.2 for M8) and `standoff_hole` (4.0 for M3 inserts). `jack_side = "rear"` moves the DC jack to the rear wall.
4. **Print** `cad/pd-panel.scad` and [`cad/pd-clamps.scad`](cad/pd-clamps.scad) in PETG, tray floor on the bed, no supports.

```bash
cad/render.sh
```

This writes every STL and preview to `cad/out/`, and fails on any OpenSCAD warning or non-manifold mesh. It uses `openscad` on your PATH or an AppImage in `~/AppImages`, or set `OPENSCAD=/path/to/openscad`. After a layout change, copy the `pd-assembly*.png` previews to `docs/`.

## Bring-up checklist

1. With no modules wired, power the 12 V rails and check polarity at each Wago.
2. Wire **one** module, checking its + and − markings first. Don't rely on it having reverse-polarity protection.
3. Plug in a Pi, check for about 5 V, and run `vcgencmd get_throttled`. `0x0` means no under-voltage.
4. Check that the GS308 lead is **center-positive** before plugging it in.
5. Wire the rest, test, then fit the Wago bar. It covers the levers, so it goes on last. Tighten it gently.
6. After an hour under load, check that no module or Wago is too hot to touch.

## Repo layout

| Path | What |
|---|---|
| [`cad/pd-panel.scad`](cad/pd-panel.scad) | Front panel and tray |
| [`cad/pd-holder.scad`](cad/pd-holder.scad) | Module cradles, M3 clamps and their dimensions |
| [`cad/pd-clamps.scad`](cad/pd-clamps.scad) | The four clamps, laid out for printing |
| [`cad/pd-test.scad`](cad/pd-test.scad) | One-module test piece |
| [`cad/pd-assembly.scad`](cad/pd-assembly.scad) | Preview with stand-in parts and wiring (not for printing) |
| [`cad/render.sh`](cad/render.sh) | Renders and checks everything |
| [`docs/usb-c-cables.md`](docs/usb-c-cables.md) | Making USB-C to micro-USB cables |
| [`BOM.md`](BOM.md) | Bill of materials |

**Older designs** (the buck-converter panels, the six-output carrier PCB and the switched USB-C board) are on the `archive/pre-pd-panel` branch.

## Credits

The PD module holder in `cad/pd-holder.scad` is derived from the PCB tray in [ShrikeLab's HomeLab-PDU-V1](https://github.com/Shrike-Lab/HomeLab-PDU-V1), licensed under CERN-OHL-S v2. The file header lists what was taken and what changed.

## License and disclaimer

Licensed under the [CERN Open Hardware Licence Version 2 - Strongly Reciprocal](LICENSE) (CERN-OHL-S-2.0). You may use, modify, share and sell this design. If you pass on a modified version, or a product made from it, you must make its source available under the same licence.

**Use at your own risk.** This is a hobby design, provided as is with no warranty, and the author accepts no liability to the extent the law allows. Most of it has not been built or tested. Check polarity, voltages, fusing and temperatures yourself before connecting equipment or leaving it running unattended.

Source: https://github.com/96daysleft/rack-10in-power-panel
