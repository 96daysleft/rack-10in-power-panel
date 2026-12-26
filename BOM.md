# Bill of materials

Prices are rough USD estimates (late 2026) and vary by vendor.

## Power

| Qty | Part | Notes | ~Cost |
|---|---|---|---|
| 1 | 12 V 5 A (60 W) brick, 5.5×2.1 mm plug | e.g. Mean Well GST60A12-P1J. Avoid no-name bricks | $20–25 |
| 8 | PD65W USB-C module | **8–30 V input**, bare solder pads, about 32 × 20 mm. Measure before printing | varies |

## Connectors and wiring

| Qty | Part | Notes | ~Cost |
|---|---|---|---|
| 1 | Panel-mount 5.5×2.1 mm DC jack, M12 body | Use `jack_d = 8.2` for the M8 type | $2 |
| 1 | Inline blade fuse holder + 5 A fuse | Right after the DC jack | $3 |
| 1 | KCD1-style snap-in rocker, ≥ 5 A at 12 V DC | 19.4 × 13.1 mm cutout | $1 |
| 1 | 5 mm LED + ~1 kΩ resistor (optional) | Power indicator, run off 12 V | $1 |
| 6 | Wago 221-415 (5-port) | Three per rail | $8 |
| 8 | 2 A **slow-blow** axial pigtail fuse, rated ≥ 32 V DC | One soldered into each module's + lead, under heat-shrink. A few spares help, since a blown one has to be cut out | varies |
| 1 | Male 5.5×2.1 mm barrel pigtail | Powers the GS308. Check it's center-positive | $2 |
| 8 | USB-C to micro-USB cable, ≤ 30 cm | Must have the 5.1 kΩ CC resistor ([make your own](docs/usb-c-cables.md)) | varies |
| — | 18 AWG and 20 AWG red/black wire, heat-shrink | | $10 |

## Mounting

| Qty | Part | Notes |
|---|---|---|
| 10 | M3 × 8 screw + M3 heat-set insert | Module bar 3, Wago bar 3, fuse strap 2, GS308 lead strap 2 |
| 1 | Printed panel + tray (`cad/pd-panel.scad`) | PETG |
| 1 | Printed clamp set (`cad/pd-clamps.scad`) | PETG |
| 4 | Rack screws + cage nuts (M6 or M5) | Whatever your 10" rack uses |

## Tools

A multimeter (required), a soldering iron (also sets the inserts), and wire strippers.
