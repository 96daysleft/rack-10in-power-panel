# Bill of materials

Prices are rough USD estimates (late 2026) and vary by vendor.

## Power

| Qty | Part | Notes | ~Cost |
|---|---|---|---|
| 1 | 12 V 5 A (60 W) brick, 5.5×2.1 mm plug | e.g. Mean Well GST60A12-P1J. Avoid no-name bricks | $20–25 |
| 8 | PD65W USB-C module (PD3.1, QC3.0, SCP, PPS) | Usually sold in 10s, which leaves 2 spares. **8–32 V input** (8–30 V is also fine, 12 V minimum is not), 5 V 3 A output, **bare + and − solder pads**, no barrel jack. About 32 × 20 mm: **measure before printing**. Seller specs: 92–97% efficient, over-current and short-circuit protection. Reverse-polarity protection isn't listed | varies |

## Connectors and wiring

| Qty | Part | Notes | ~Cost |
|---|---|---|---|
| 1 | Panel-mount 5.5×2.1 mm DC jack, M12 body | Use `jack_d = 8.2` for the M8 type | $2 |
| 1 | Inline blade fuse holder + 5 A fuse | Right after the DC jack | $3 |
| 1 | KCD1-style snap-in rocker, ≥ 5 A at 12 V DC | 19.4 × 13.1 mm cutout | $1 |
| 1 | 5 mm LED + ~1 kΩ resistor (optional) | Power indicator, run off 12 V | $1 |
| 6 | Wago 221-415 (5-port) | Three per rail, joined by four short 18 AWG links ([diagram](docs/wago-links.svg)) | $8 |
| 8 | 2 A **slow-blow** (`T2A`, "slow break") axial-lead fuse, 3.6 × 10 mm, ≥ 32 V DC | Ceramic or glass, "straight pin", **not** fast (`F2A`). Many 250 V ones only state an AC rating, so check for a DC one. Smaller, with a 125 V DC rating: Littelfuse 473 series, 0473002. One goes in each module's + lead. Buy at least 10 | varies |
| 8 | Heat-shrink, 5–6 mm before shrinking, ~30 mm long | Covers each fuse and both solder joints | $2 |
| 1 | Male 5.5×2.1 mm barrel pigtail | Powers the GS308. Check it's center-positive | $2 |
| 8 | USB-C to micro-USB cable, ≤ 30 cm | Must have the 5.1 kΩ CC resistor. Buy them, or [make your own](docs/usb-c-cables.md) with the parts below | varies |
| 4 | USB-C to USB-C cable, 60 W / 3 A, USB 2.0 (only if making the Pi cables) | Cut in half, each makes two. Not USB-A to USB-C: those have no CC wire | varies |
| 8 | 5.1 kΩ resistor, 1/8 W or 1/4 W (only if making the Pi cables) | Between CC (blue in the cable tested) and ground | $1 |
| 8 | Micro-USB male pigtail (only if making the Pi cables) | Red and black are the only wires used | varies |
| — | 18 AWG and 20 AWG red/black wire, heat-shrink | | $10 |

## Mounting

| Qty | Part | Notes |
|---|---|---|
| 10 | M3 × 8 screw + M3 heat-set insert | Module bar 3, Wago bar 3, fuse strap 2, GS308 lead strap 2. Insert holes are 4.0 mm wide and 7 mm deep |
| 1 | Printed panel + tray (`cad/pd-panel.scad`) | PETG |
| 1 | Printed clamp set (`cad/pd-clamps.scad`) | PETG |
| 4 | Rack screws + cage nuts (M6 or M5) | Whatever your 10" rack uses |
| 7 | 8.8 × 8.8 × 5 mm heatsink + non-conductive thermal tape (optional) | Not needed for Pis. Only for regular fast charging. 5 mm tall at most, and leave module 4 bare (centre post) |

## Tools

A multimeter (required), a soldering iron (also sets the inserts), and wire strippers.
