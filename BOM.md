# Bill of materials

Prices are rough USD estimates (late 2026) and vary by vendor.

## Power

| Qty | Part | Example | Notes | ~Cost |
|---|---|---|---|---|
| 1 | 12 V 5 A (60 W) power brick, 5.5×2.1 mm plug | Mean Well GST60A12-P1J | About 2–3× the real load, so it runs cool. Avoid no-name bricks. | $20–25 |
| 3 | 12 V→5 V buck converter, ≥3 A continuous | Mini560 (5 V 5 A) or Pololu D24V30F5 (5 V 3 A) | One per Pi. Avoid LM2596 boards. If you use an adjustable buck, set it to 5.15–5.2 V before connecting a Pi. | $3–15 total |

## Connectors and wiring

| Qty | Part | Notes | ~Cost |
|---|---|---|---|
| 1 | Panel-mount female 5.5×2.1 mm DC jack, M12 body | Goes in the rear wall. Use `jack_d = 8.2` in the model for the M8 type. | $2 |
| 1 | Male 5.5×2.1 mm barrel pigtail | Powers the GS308. Check that your adapter is 5.5×2.1 and center-positive. | $2 |
| 3 | Micro-USB male power pigtails, 20 AWG preferred | Keep them 10–15 cm long. | $5 |
| 1 | Inline blade fuse holder + 5 A fuse | Goes right after the DC jack. | $3 |
| 1 | KCD1-style snap-in rocker switch, rated ≥5 A at 12 V DC | Front panel cutout is 19.4 × 13.1 mm. | $1 |
| 1 | 5 mm LED + ~1 kΩ resistor (optional) | Power indicator, run off 12 V. | $1 |
| 1 | Wago 221-415 (5-port) lever connector | 12 V distribution. A matching GND connector is also needed (a second 221-415 or a 221-413). | $3 |
| — | 18 AWG red/black wire | For the 12 V bus. | $5 |
| — | Heat-shrink, small zip ties (≤4 mm wide), optional ferrules | | $5 |

## Mounting

| Qty | Part | Notes |
|---|---|---|
| 1 | Printed panel + tray (`cad/rack-power-panel.scad`) | PETG preferred, PLA is OK. About 60–80 g of filament. |
| 4 | Rack screws + cage nuts (M6 or M5) | Whatever your 10" rack uses. |

## Tools

- A multimeter (required, for checking polarity and buck output voltage)
- A soldering iron
- Wire strippers, and crimpers if you use ferrules

**Estimated total (main module):** about $40–55 plus filament.

## Main module additions for the link-out

| Qty | Part | Notes | ~Cost |
|---|---|---|---|
| 1 | Wago 221-413 (3-port) | +12 V tap for the link-out. A matching GND connector is also needed. | $2 |
| 1 | XT30 female pigtail, 18 AWG | Link out, through the rear notch with zip-tie strain relief | $2 |

## Expansion module (Pi 4–6, same brick)

| Qty | Part | Notes | ~Cost |
|---|---|---|---|
| 3 | 12 V→5 V buck converter, ≥3 A | Same as the main module | $3–15 total |
| 3 | Micro-USB male power pigtails | 10–15 cm | $5 |
| 1 | XT30 male pigtail, 18 AWG | Link in | $2 |
| 1 | 18 AWG jumper, under 30 cm, XT30 on both ends | Panel 1 to panel 2. Or join the two pigtails directly. | $2 |
| 2 | Wago 221-415 | One each for +12 V and GND | $5 |
| 1 | KCD1 rocker switch (optional) | Local on/off for Pi 4–6 | $1 |
| 1 | Printed panel + tray (`cad/expansion-panel.scad`) | | — |
| 4 | Rack screws + cage nuts | | — |

No brick and no fuse: the expansion panel runs from the main module's brick and 5 A fuse. **One 60 W brick handles 6 Pi 3B+ total.**

**Estimated total (expansion):** about $20–30 plus filament.

## Six-buck panel (Pi 1–6 in one panel, instead of main + expansion)

Start from the main module list above, then change these:

| Change | Part | Notes | ~Cost |
|---|---|---|---|
| 3 → 6 | 12 V→5 V buck converter, ≥3 A | One per Pi | +$3–15 |
| 3 → 6 | Micro-USB male power pigtails | 10–15 cm, 20 AWG preferred | +$5 |
| 2 → 4 | Wago 221-415 | Two per rail (+12 V and GND), each pair joined by a short 18 AWG jumper | +$5 |
| drop | Wago 221-413 and XT30 pigtail | No link-out | −$4 |
| — | Printed panel + tray (`cad/six-panel.scad`) | PETG recommended (six bucks in one tray) | — |

**Estimated total (six-buck panel):** about $55–75 plus filament. That's less than main + expansion, which need a second print, an XT30 link and more Wagos.

## Six-output carrier PCB (fully assembled; replaces the bucks, Wagos and internal wiring)

References match `pcb/six-carrier.kicad_sch`. `pcb/build.sh` also writes this list as `pcb/out/six-carrier-bom.csv` for the assembly quote.

| Ref | Qty | Part | Footprint |
|---|---|---|---|
| — | 1 | PCB 160 × 84 mm, 2-layer, 2 oz copper | — |
| U1–U6 | 6 | RECOM R-78B5.0-2.0 (5 V 2 A switching regulator) | SIP-3 THT |
| C1–C6 | 6 | 10 µF 25 V X7R (e.g. Murata GRM31CR71E106KA12L) | 1206 |
| C7–C12 | 6 | 22 µF 10 V X5R (e.g. Murata GRM31CR61A226KE19L) | 1206 |
| R1 | 1 | 2.2 kΩ (panel LED) | 0805 |
| R2–R7 | 6 | 1 kΩ (status LEDs) | 0805 |
| D1–D6 | 6 | Green LED | 0805 |
| F1 | 1 | Keystone 3568 mini blade fuse holder + 5 A mini blade fuse | THT |
| J1–J10 | 10 | Phoenix Contact 1715721 (MKDS 1,5/2-5,08) screw terminal | THT |

**Off-board:** a pre-wired 5.5×2.1 panel-mount jack (front panel), the rocker with 2 leads, a 5 mm LED with 2 leads, the GS308 barrel pigtail, six micro-USB pigtails, 4 × M3 × 6 screws and 4 × M3 heat-set inserts for the standoffs, and the printed panel + tray (`cad/six-pcb-panel.scad`).

**Rough cost:** about $60–90 in parts per board (the six R-78Bs are most of it) plus PCBWay's board and assembly charges. Get their quote for a run of 5.

## Switched board (8 USB-C channels, draft v0.3)

References match `pcb/switched/switched.kicad_sch`. `pcb/switched/build.sh` also writes this list as `pcb/switched/out/switched-bom.csv`. See [`docs/switched-board.md`](docs/switched-board.md) for the design notes.

| Ref | Qty | Part | Footprint |
|---|---|---|---|
| — | 1 | PCB 196 × 84 mm, 2-layer, 2 oz copper | — |
| U1–U8 | 8 | **3-pin 2.54 mm turned-pin SIP socket** (Mill-Max 315 / Preci-Dip 315 style). The fab fits the socket; the regulator plugs in | SIP-3 THT |
| (U1–U8) | 8 | **Regulator modules, ordered separately:** RECOM R-78B5.0-2.0, or any **5 V** 7805-pinout buck (TSR 2-2450, K7805-2000R3) | Plugs into the socket |
| C1–C8 | 8 | 10 µF 25 V X7R (regulator input) | 1206 |
| C9–C16 | 8 | 22 µF 25 V X5R (regulator output) | 1206 |
| C17 | 1 | 470 µF 25 V electrolytic, 10 mm, 5 mm pitch | Radial THT |
| D1 | 1 | 3 mm green LED, right-angle (PWR) | THT, horizontal |
| D10 | 1 | SMCJ15A unidirectional TVS (also blows F1 on reverse polarity) | SMC |
| R1 | 1 | 2.2 kΩ (PWR LED) | 0805 |
| U9–U16 | 8 | TI TPS25810RVCR USB-C source controller with 5 V power switch (VBUS off until a device is seen, 1.5 A limit, no back-feed) | WQFN-20 3 × 4 mm |
| R10–R17 | 8 | 100 kΩ 1 % 100 ppm (TPS25810 REF) | 0603 |
| C18–C25 | 8 | 100 µF 10 V SMD aluminium electrolytic (TPS25810 input bulk) | 6.3 × 5.8 mm SMD |
| C26–C33 | 8 | 100 nF 16 V X7R (TPS25810 input bypass) | 0603 |
| C34–C41 | 8 | 10 µF 10 V X5R (VBUS at the receptacle) | 0805 |
| F1 | 1 | Keystone 3568 mini blade holder + **5 A** mini blade fuse | THT |
| F2–F9 | 8 | Keystone 3568 mini blade holder + **2 A** mini blade (ATM) fuse | THT |
| F10 | 1 | Keystone 3568 mini blade holder + **1 A** mini blade fuse (12 V AUX) | THT |
| J10–J17 | 8 | GCT USB4125-GF-A, power-only USB-C receptacle, 3 A | SMD + THT shell |
| J19 | 1 | Phoenix MSTBA 2,5/2-G-5,08 header (1757242) **+ mating MSTB 2,5/2-ST-5,08 plug (1757019)** (12 V AUX) | THT |
| J20 | 1 | Phoenix MSTBVA 2,5/2-G-5,08 vertical header (1755736) **+ mating MSTB 2,5/2-ST-5,08 plug (1757019)** (main rocker) | THT |
| J18 | 1 | CUI PJ-063AH barrel jack, 5.5 × 2.0 mm, 8 A (takes 5.5×2.1 brick plugs) | THT |

**Off-board:** 1 × mini rocker switch, 12 V 20 A, T85, 2-pin SPST (KCD1-style snap-in, 13 × 19 mm cutout), wired into the J20 plug with 18 AWG leads and 4.8 mm **90° flag** receptacles. The 12 V brick plugs into the J18 barrel jack through the front panel. You also need 8 **short (≤ 30 cm) USB-C to micro-USB charging cables** and the GS308's barrel pigtail wired into the J19 plug, 4 × M3 × 6 screws for the board corners, 4 × M3 × 12 screws for the USB clamp bar, 8 × M3 heat-set inserts for the tray standoffs, and the printed panel + tray (`cad/switched-panel.scad`) and USB clamp bar (`cad/switched-usb-clamp.scad`), all PETG.

**Rough cost:** about $70–110 in parts (the eight R-78Bs are most of it; the sockets add a few dollars) plus board and assembly. Get a quote for 5.

## PD panel (8 USB-C PD modules, no PCB, draft)

Start from the main module list, then change these:

| Change | Part | Notes |
|---|---|---|
| drop | Buck converters, micro-USB pigtails, Wago 221-413, XT30 pigtail | |
| 8 | PD65W USB-C module, **8–30 V input**, bare solder pads, about 32 × 20 mm | Measure before printing |
| 8 | 2 A axial pigtail fuse + heat-shrink | One in each module's + lead |
| 6 | Wago 221-415 | Three per rail |
| 8 | Short (≤ 30 cm) USB-C to micro-USB cable | Must have the 5.1 kΩ CC resistor |
| 10 | M3 × 8 screw + M3 heat-set insert | Module bar 3, Wago bar 3, fuse strap 2, GS308 lead strap 2. Replaces the zip ties |
| — | Printed panel + tray (`cad/pd-panel.scad`) and clamps (`cad/pd-clamps.scad`) | PETG. Print `cad/pd-test.scad` first |
