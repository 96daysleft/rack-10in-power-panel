#!/usr/bin/env python3
"""Generate the switched eight-channel power board (schematic + PCB) from one netlist.

Single source of truth: PARTS (symbol, footprint, placement), NETS and ROUTES below.
Writes switched.kicad_sch, .kicad_pcb and .kicad_pro next to this file.

Signal chain (see ../../docs/switched-board.md):
  12 V IN (5.5x2.1 barrel jack J18 through the front panel) -> main fuse -> TVS
      -> main panel rocker (J20, pluggable) -> +12 V bus
  per channel: blade fuse -> 78xx-footprint buck (always on; no per-channel switch or LED)
               -> TPS25810 Type-C source controller (VBUS off until a device's Rd is seen,
                  1.5 A advertisement and limit, no back-feed) -> power-only USB-C receptacle
  plus a fused 12 V AUX output (J19, pluggable) for the GS308, ahead of the rocker

Run via build.sh (it clears the desktop app's environment and runs ERC/DRC).
Requires KiCad 8+ (pcbnew Python module, stock libraries).
"""
import json
import math
import os
import uuid

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = "switched"
TITLE, REV = "Rack power board, eight fused USB-C channels", "0.3"
SYM_DIR = os.environ.get("KICAD_SYMBOL_DIR", "/usr/share/kicad/symbols")
FP_DIR = os.environ.get("KICAD_FOOTPRINT_DIR", "/usr/share/kicad/footprints")

# Board outline (KiCad page coords, mm). Front edge (toward the panel) is y = 100.
BX0, BY0, BW, BH = 100.0, 100.0, 196.0, 84.0
NCH = 8                 # channels
CH_X0, CH_P = 125.0, 21.0  # first channel's left edge, channel pitch
BUS_Y = 133.0           # +12 V bus (F.Cu)
LED_Y = 112.5           # right-angle LED pin row (lens reaches the front edge)
FUSE_Y = 128.0          # channel fuse (pad row nearest the bus)
CAP_Y = 141.0
REG_Y = 145.0           # regulator pin row
OUT_Y = 173.0           # rear pluggable output pin row

R0805, C1206 = "Resistor_SMD:R_0805_2012Metric", "Capacitor_SMD:C_1206_3216Metric"
LED_RA = "LED_THT:LED_D3.0mm_Horizontal_O6.35mm_Z6.0mm"
FUSE = "Fuse:Fuseholder_Blade_Mini_Keystone_3568"
PLUG = "Connector_Phoenix_MSTB:PhoenixContact_MSTBA_2,5_2-G-5,08_1x02_P5.08mm_Horizontal"
PLUG_V = "Connector_Phoenix_MSTB:PhoenixContact_MSTBVA_2,5_2-G-5,08_1x02_P5.08mm_Vertical"
REG = "Converter_DCDC:Converter_DCDC_RECOM_R-78B-2.0_THT"
HOLE = "MountingHole:MountingHole_3.2mm_M3"
USBC = "Connector_USB:USB_C_Receptacle_GCT_USB4125-xx-x_6P_TopMnt_Horizontal"
USBC_Y = 184 - 3.4      # receptacle origin: its PCB-edge line (y + 3.4) on the rear edge
USB_HOLE_Y = 180.0      # USB clamp screw holes, between every second pair of ports
JACK = "Connector_BarrelJack:BarrelJack_CUI_PJ-063AH_Horizontal"
T2 = "Connector_Generic:Conn_01x02"

MPN_PLUG = "Phoenix Contact 1757242 (MSTBA 2,5/2-G-5,08) header; mating plug 1757019 (MSTB 2,5/2-ST-5,08)"
MPN_FUSE = "Keystone 3568 mini blade fuse holder"
MPN_CIN = "Murata GRM31CR71E106KA12L or equiv. (10uF 25V X7R 1206)"
MPN_COUT = "Murata GRM31CR61E226KE15L or equiv. (22uF 25V X5R 1206; 25 V so the 12 V bypass is safe)"
MPN_LED = "any 3 mm green LED (or Dialight 551-0207F right-angle housing)"
# The regulator is socketed by default so a module can be swapped without desoldering:
# the fab fits the socket, the module is bought separately and plugged in.
MPN_REG = ("3-pin 2.54 mm turned-pin SIP socket (Mill-Max 315 / Preci-Dip 315 style); "
           "plug in a RECOM R-78B5.0-2.0 or any 5 V 7805-pinout buck, ordered separately")

# --------------------------------------------------------------------------
# Parts: ref -> (symbol, value, footprint, (x, y, rot_deg), schematic (x, y))
# --------------------------------------------------------------------------
PARTS = {
    # Input section, left of the channels
    # 12 V AUX out (GS308): own 1 A fuse off the bus, unswitched, pluggable
    "J19": (T2, "12V AUX OUT (1=+ 2=-)", PLUG, (117, OUT_Y, 0), (20, 20)),
    "F10": ("Device:Fuse", "1A mini blade", FUSE, (121, 161, 180), (45, 70)),
    # Barrel jack (the only input), front-left corner, opening flush with the front edge
    # so the brick plugs in through the front panel
    "J18": ("Connector:Barrel_Jack_MountingPin", "DC 12V 5.5x2.1", JACK, (106.6, 112.6, 180), (20, 45)),
    "F1": ("Device:Fuse", "5A mini blade", FUSE, (111, 150, 0), (45, 20)),
    "D10": ("Device:D_Zener", "SMCJ15A (TVS)", "Diode_SMD:D_SMC", (114.5, 140, 180), (70, 20)),
    "C17": ("Device:C_Polarized", "470uF 25V", "Capacitor_THT:CP_Radial_D10.0mm_P5.00mm", (115, 126, 0), (90, 20)),
    # Main rocker (off-board, on the front panel): a vertical 12 A Phoenix header, since the
    # switch carries the whole bus (up to F1's 5 A); the plug goes in from above
    "J20": (T2, "MAIN SW (panel rocker)", PLUG_V, (129, 107.5, 0), (150, 20)),
    "R1": ("Device:R", "2k2", R0805, (121, 117.5, 0), (110, 20)),
    "D1": ("Device:LED", "PWR green", LED_RA, (123, LED_Y, 180), (130, 20)),
    "H1": ("Mechanical:MountingHole", "M3", HOLE, (103, 121, 0), (20, 178)),  # behind the jack
    "H2": ("Mechanical:MountingHole", "M3", HOLE, (293, 103, 0), (35, 178)),
    "H3": ("Mechanical:MountingHole", "M3", HOLE, (103, 181.5, 0), (50, 178)),
    "H4": ("Mechanical:MountingHole", "M3", HOLE, (293, 181.5, 0), (65, 178)),
    # USB clamp: M3 holes between CH1/2, 3/4, 5/6, 7/8 at the rear edge. A printed bar
    # screws down over the USB-C row through these into tray standoffs, so cable
    # forces go into the tray instead of the receptacle's solder joints.
    **{f"H{5 + i}": ("Mechanical:MountingHole", "M3", HOLE, (CH_X0 + CH_P * 2 * i + 19, USB_HOLE_Y, 0), (80 + 15 * i, 178))
       for i in range(4)},
    "#FLG01": ("power:PWR_FLAG", "PWR_FLAG", None, None, (85, 178)),
    "#FLG02": ("power:PWR_FLAG", "PWR_FLAG", None, None, (100, 178)),
}
MPN = {
    "J19": MPN_PLUG,
    "F10": MPN_FUSE + " (+ 1 A mini blade fuse, e.g. Littelfuse 0297001)",
    "J18": "CUI PJ-063AH (5.5 x 2.0 mm pin, 8 A 24 V; takes standard 5.5 x 2.1 brick plugs)",
    "F1": MPN_FUSE + " (+ 5 A mini blade fuse, e.g. Littelfuse 0297005)",
    "D10": "Littelfuse SMCJ15A (unidirectional TVS, 15 V standoff)",
    "C17": "Panasonic EEU-FR1E471 or equiv. (470uF 25V radial 10 mm, 5 mm pitch)",
    "J20": "Phoenix Contact 1755736 (MSTBVA 2,5/2-G-5,08) header; mating plug 1757019 (MSTB 2,5/2-ST-5,08)",
    "R1": "any 2.2k 1% 0805 thick film",
    "D1": MPN_LED,
}
OPTIONAL = set()
NO_CONNECT = []
HIDE_REF = set()   # footprints whose silk reference would collide with a neighbour
NO_BOM = {f"H{i}" for i in range(1, 9)}
NETS = {
    "VIN": [("J18", "1"), ("F1", "1")],
    "+12V_F": [("F1", "2"), ("F10", "1"), ("D10", "1"), ("J20", "1")],   # fused, ahead of the rocker
    "+12V": [("J20", "2"), ("C17", "1"), ("R1", "2"), ("#FLG02", "1")],
    "PWR_LED": [("R1", "1"), ("D1", "2")],
    "AUX12V": [("F10", "2"), ("J19", "1")],
    "GND": [("J19", "2"), ("J18", "2"), ("J18", "MP"), ("D10", "2"), ("C17", "2"), ("D1", "1"), ("#FLG01", "1")],
}

W12, WCH, WS, WSN = 2.5, 1.0, 0.5, 0.25
ROUTES = [
    # 12 V AUX: main-fuse output -> F10 -> J19 (rear)
    ("+12V_F", WCH, [(120.92, 153.4), (121, 157.6)]),
    ("+12V_F", WCH, [(121, 157.6), (121, 161)]),                 # fuse clip: join its two pads
    ("AUX12V", WCH, [(111.08, 157.6), (111.08, 161)]),        # fuse clip: join its two pads
    ("AUX12V", WCH, [(111.08, 161), (111.08, 166.5), (117, 169.5), ("pad", "J19", "1")]),
    ("VIN", W12, [("pad", "J18", "1"), (106.6, 146.6), ("pad", "F1", "1")]),  # front jack down the left edge
    ("VIN", W12, [(111, 150), (111, 153.4)]),                 # fuse clip: join its two pads
    ("+12V_F", W12, [(120.92, 150), (120.92, 153.4)]),        # fuse clip: join its two pads
    ("+12V_F", W12, [(120.92, 150), (120.92, 140)]),          # main fuse up to the TVS
    # main fuse -> rocker header on B.Cu (under the bus), rocker -> bus on F.Cu
    ("+12V_F", W12, [(120.92, 150), (124, 146.9), (124, 116), (129, 109), ("pad", "J20", "1")], "B"),
    ("+12V", W12, [("pad", "J20", "2"), (134.08, BUS_Y)]),
    ("+12V", W12, [("pad", "C17", "1"), (115, BUS_Y), (CH_X0 + CH_P * (NCH - 1) + 15, BUS_Y)]),
    ("+12V_F", W12, [("pad", "D10", "1"), (120.92, 140)]),
    ("GND", WS, [("pad", "D10", "2"), ("via", 111.1, 143.2)]),
    ("+12V", WS, [("pad", "R1", "2"), (124, 119.5), (124, BUS_Y)]),
    ("PWR_LED", WS, [("pad", "R1", "1"), (120.46, 116), ("pad", "D1", "2")]),
]
SILK = [  # (text, x, y, size_mm)
    ("switched v0.3", 105.5, 167.8, 0.9),
    ("+ 12V AUX -", 119.54, 168.5, 1.0),
    ("AUX 1A", 104.3, 159.3, 0.9),
    ("DC IN", 106.6, 116.2, 0.9),
    ("MAIN 5A", 104.5, 151.7, 0.9),
    ("PWR", 116, 107, 0.9),
    ("MAIN SW", 131.5, 113.3, 0.9),
]

# Eight identical channels: fuse -> regulator -> TPS25810 USB-C source controller -> USB-C output
TPS = "Package_DFN_QFN:Texas_RVC0020A_WQFN-20-1EP_3x4mm_P0.5mm_EP1.6x2.6mm"
CP63 = "Capacitor_SMD:CP_Elec_6.3x5.8"
C0603, C0805, R0603 = "Capacitor_SMD:C_0603_1608Metric", "Capacitor_SMD:C_0805_2012Metric", "Resistor_SMD:R_0603_1608Metric"
TPS_Y = 159.0           # controller centre; rotated 270 so the IN pins face the regulator, OUT/CC face the USB-C
MPN_TPS = "Texas Instruments TPS25810RVCR (USB Type-C DFP controller with 5 V power switch, WQFN-20 3x4 mm)"
MPN_CBULK = "100uF 10V SMD aluminium electrolytic, 6.3 x 5.8 mm (e.g. Panasonic FK series)"
MPN_CBYP = "100nF 16V X7R 0603"
MPN_CVBUS = "10uF 10V X5R 0805 (e.g. Murata GRM21BR61A106KE19L) or equiv."
MPN_RREF = "100k 1% 100 ppm 0603 thick film (TPS25810 REF: sets current limit and advertisement)"
for k in range(NCH):
    n = k + 1
    x0 = CH_X0 + CH_P * k
    f, u, cin, cout, jo, flg = (f"F{1 + n}", f"U{n}", f"C{n}", f"C{8 + n}", f"J{9 + n}", f"#FLG{10 + n}")
    t, rr = f"U{8 + n}", f"R{9 + n}"                                 # TPS25810, its REF resistor
    cb, cby, cv = f"C{17 + n}", f"C{25 + n}", f"C{33 + n}"           # IN bulk, IN bypass, VBUS cap
    cx = x0 + 8.5                                  # USB-C centre
    cy = TPS_Y
    sx = 40 + 28 * k
    so = 0 if k % 2 == 0 else 45                   # stagger the wide controller symbols on the sheet
    PARTS[f] = ("Device:Fuse", "2A mini blade", FUSE, (x0 + 15, FUSE_Y, 180), (sx, 50))
    PARTS[u] = ("Converter_DCDC:R-78B1.2-2.0", "R-78B5.0-2.0", REG, (x0 + 7.58, REG_Y, 0), (sx, 95))
    PARTS[cin] = ("Device:C", "10uF 25V X7R", C1206, (x0 + 4.5, CAP_Y, 0), (sx - 8, 115))
    PARTS[cout] = ("Device:C", "22uF 25V X5R", C1206, (x0 + 16.5, CAP_Y, 0), (sx + 8, 115))
    PARTS[cb] = ("Device:C_Polarized", "100uF 10V", CP63, (x0 + 15.9, 155.5, 0), (sx - 8, 135))
    PARTS[cby] = ("Device:C", "100nF", C0603, (cx - 2.0, 155.5, 0), (sx + 8, 135))
    PARTS[t] = ("Interface_USB:TPS25810RVC", "TPS25810", TPS, (cx, cy, 270), (sx, 165 + so))
    PARTS[rr] = ("Device:R", "100k 1%", R0603, (cx - 3.6, cy + 0.5, 90), (sx - 12, 192 + so))
    PARTS[jo] = ("Connector:USB_C_Receptacle_PowerOnly_6P", f"OUT{n} USB-C 5V", USBC, (cx, USBC_Y, 0), (sx, 210 + so))
    PARTS[cv] = ("Device:C", "10uF 10V X5R", C0805, (cx + 4.5, 170.5, 270), (sx + 12, 192 + so))
    PARTS[flg] = ("power:PWR_FLAG", "PWR_FLAG", None, None, (sx + 10, 80))
    MPN[f] = MPN_FUSE + " (+ 2 A mini blade fuse, e.g. Littelfuse 0297002)"
    MPN[u], MPN[jo] = MPN_REG, "GCT USB4125-GF-A (power-only USB-C, 3 A)"
    MPN[cin], MPN[cout] = MPN_CIN, MPN_COUT
    MPN[t], MPN[rr], MPN[cb], MPN[cby], MPN[cv] = MPN_TPS, MPN_RREF, MPN_CBULK, MPN_CBYP, MPN_CVBUS
    HIDE_REF.add(cb)   # its reference would sit on the regulator's outline
    NETS["+12V"] += [(f, "1")]
    NETS[f"FUSED{n}"] = [(f, "2"), (u, "1"), (cin, "2"), (flg, "1")]
    # regulator 5 V feeds the controller's IN1/IN2/AUX, and ties EN and CHG high
    NETS[f"OUT{n}"] = [(u, "3"), (cout, "1"), (cb, "1"), (cby, "2")] + [(t, p) for p in ("2", "3", "4", "5", "6", "7")]
    NETS[f"VBUS{n}"] = [(t, "14"), (t, "15"), (jo, "A9"), (jo, "B9"), (cv, "1")]
    NETS[f"CC1_{n}"] = [(jo, "A5"), (t, "11")]
    NETS[f"CC2_{n}"] = [(jo, "B5"), (t, "13")]
    NETS[f"REF{n}"] = [(t, "10"), (rr, "1")]
    NETS[f"REFRTN{n}"] = [(t, "9"), (rr, "2")]
    # CHG_HI low = advertise 1.5 A (limit 1.58-1.82 A): the R-78B is a 2 A part
    NETS["GND"] += [(u, "2"), (cin, "1"), (cout, "2"), (jo, "A12"), (jo, "B12"), (jo, "SH"),
                    (t, "8"), (t, "12"), (t, "21"), (cb, "2"), (cby, "1"), (cv, "2")]
    NO_CONNECT += [(t, p) for p in ("1", "16", "17", "18", "19", "20")]  # FAULT and status outputs unused

    ROUTES += [
        # bus -> fuse; fuse clips are two pads each, join them
        ("+12V", WCH, [(x0 + 15, BUS_Y), ("pad", f, "1")]),
        ("+12V", WCH, [(x0 + 15, FUSE_Y), (x0 + 15, FUSE_Y - 3.4)]),
        (f"FUSED{n}", WCH, [(x0 + 5.08, FUSE_Y), (x0 + 5.08, FUSE_Y - 3.4)]),
        # fused 12 V under the bus on B.Cu to the regulator
        (f"FUSED{n}", WCH, [(x0 + 5.08, FUSE_Y), (x0 + 7.58, FUSE_Y + 2.5), ("via", x0 + 7.58, 137)], "B"),
        (f"FUSED{n}", WCH, [(x0 + 7.58, 137), ("pad", u, "1")]),
        (f"FUSED{n}", WCH, [("pad", cin, "2"), (x0 + 7.58, CAP_Y)]),
        ("GND", WS, [("pad", cin, "1"), ("via", x0 + 1.3, CAP_Y)]),
        # regulator output: output cap, then down to the bulk cap and across to the controller
        (f"OUT{n}", WCH, [("pad", u, "3"), (x0 + 15.02, REG_Y), ("pad", cout, "1")]),
        ("GND", WS, [("pad", cout, "2"), ("via", x0 + 19.7, CAP_Y)]),
        (f"OUT{n}", WCH, [("pad", u, "3"), (x0 + 12.66, 155.5)]),
        (f"OUT{n}", WCH, [(x0 + 12.66, 155.5), ("pad", cb, "1")]),
        ("GND", WCH, [("pad", cb, "2"), ("via", x0 + 18.6, 158.6)]),
        (f"OUT{n}", WCH, [(x0 + 12.66, 155.5), (cx - 0.25, 155.5)]),
        (f"OUT{n}", 0.6, [(cx - 0.25, 155.5), ("pad", cby, "2")]),
        ("GND", WS, [("pad", cby, "1"), ("via", cx - 3.8, 155.5)]),
        (f"OUT{n}", 0.6, [(cx - 0.25, 155.5), (cx - 0.25, cy - 1.4)]),
        # IN1 x2, IN2, AUX, EN along the top pin row; CHG (left side) joins EN round the corner
        (f"OUT{n}", WSN, [("pad", t, "2"), ("pad", t, "6")]),
        (f"OUT{n}", WSN, [("pad", t, "7"), (cx - 2.5, cy - 0.75), (cx - 2.5, cy - 2.0), (cx - 1.25, cy - 2.0), ("pad", t, "6")]),
        # CHG_HI and pin-12 GND into the thermal pad; two vias from the pad to the B.Cu pour
        ("GND", WSN, [("pad", t, "8"), (cx - 1.0, cy - 0.25)]),
        ("GND", WSN, [("pad", t, "12"), (cx - 0.75, cy + 0.5)]),
        ("GND", WSN, [("via", cx - 0.5, cy), ("via", cx + 0.5, cy)]),
        # REF resistor, kept off the GND plane and short
        (f"REFRTN{n}", WSN, [("pad", t, "9"), (cx - 2.7, cy + 0.25), ("pad", rr, "2")]),
        (f"REF{n}", WSN, [("pad", t, "10"), (cx - 2.7, cy + 0.75), ("pad", rr, "1")]),
        # VBUS: both OUT pins, then a trunk to the T-bar at y 168 feeding both VBUS pads and the 10 uF
        (f"VBUS{n}", WSN, [("pad", t, "14"), (cx + 0.25, cy + 2.7), (cx + 0.75, cy + 2.7)]),
        (f"VBUS{n}", WSN, [("pad", t, "15"), (cx + 0.75, cy + 2.7)]),
        (f"VBUS{n}", WCH, [(cx + 0.75, cy + 2.9), (cx + 1.52, cy + 3.9), (cx + 1.52, 168)]),
        (f"VBUS{n}", WCH, [(cx - 1.52, 168), (cx + 4.5, 168)]),
        (f"VBUS{n}", WS, [(cx - 1.52, 168), (cx - 1.52, 175.5), ("pad", jo, "B9")]),
        (f"VBUS{n}", WS, [(cx + 1.52, 168), (cx + 1.52, 175.5), ("pad", jo, "A9")]),
        (f"VBUS{n}", WS, [(cx + 4.5, 168), ("pad", cv, "1")]),
        ("GND", WS, [("pad", cv, "2"), ("via", cx + 4.5, 173.0)]),
        # CC: down from the controller, under the VBUS T-bar on B.Cu, up beside the receptacle
        (f"CC1_{n}", WSN, [("pad", t, "11"), (cx - 1.25, cy + 2.3), ("via", cx - 1.6, cy + 3.0)]),
        (f"CC1_{n}", WSN, [(cx - 1.6, cy + 3.0), (cx - 1.6, 173.2), (cx - 0.5, 174.3)], "B"),
        (f"CC1_{n}", WSN, [("pad", jo, "A5"), ("via", cx - 0.5, 174.3)]),
        (f"CC2_{n}", WSN, [("pad", t, "13"), (cx - 0.25, cy + 2.5), ("via", cx - 0.5, cy + 3.8)]),
        (f"CC2_{n}", WSN, [(cx - 0.5, cy + 3.8), (cx + 0.5, cy + 4.8), (cx + 0.5, 174.3)], "B"),
        (f"CC2_{n}", WSN, [("pad", jo, "B5"), ("via", cx + 0.5, 174.3)]),
        ("GND", WSN, [("pad", jo, "A12"), ("via", cx + 2.75, 175.8)]),
        ("GND", WSN, [("pad", jo, "B12"), ("via", cx - 2.75, 175.8)]),
    ]
    SILK += [
        (f"CH{n}", x0 + 3.0, 165.5, 1.1),
        ("2A", x0 + 10, 122.2, 0.8),
    ]

# --------------------------------------------------------------------------
# Minimal s-expression reader/writer for KiCad symbol libraries
# --------------------------------------------------------------------------
class Q(str):
    """A quoted string atom."""


def sexp_parse(text):
    tokens, i, n = [], 0, len(text)
    while i < n:
        c = text[i]
        if c in "()":
            tokens.append(c); i += 1
        elif c.isspace():
            i += 1
        elif c == '"':
            j, buf = i + 1, []
            while text[j] != '"':
                if text[j] == "\\":
                    buf.append(text[j:j + 2]); j += 2
                else:
                    buf.append(text[j]); j += 1
            tokens.append(Q("".join(buf))); i = j + 1
        else:
            j = i
            while j < n and not text[j].isspace() and text[j] not in '()"':
                j += 1
            tokens.append(text[i:j]); i = j
    stack = [[]]
    for t in tokens:
        if t == "(" and not isinstance(t, Q):
            stack.append([])
        elif t == ")" and not isinstance(t, Q):
            done = stack.pop(); stack[-1].append(done)
        else:
            stack[-1].append(t)
    return stack[0][0]


def sexp_dump(x, ind=0):
    if isinstance(x, list):
        if all(not isinstance(e, list) for e in x):
            return "(" + " ".join(sexp_dump(e) for e in x) + ")"
        pad = "  " * (ind + 1)
        head = " ".join(sexp_dump(e) for e in x if not isinstance(e, list))
        body = "\n".join(pad + sexp_dump(e, ind + 1) for e in x if isinstance(e, list))
        return "(" + head + "\n" + body + ")"
    if isinstance(x, Q):
        return '"' + x + '"'
    return str(x)


_lib_cache = {}


def lib_symbol(lib_id):
    lib, name = lib_id.split(":")
    if lib not in _lib_cache:
        with open(os.path.join(SYM_DIR, lib + ".kicad_sym")) as f:
            tree = sexp_parse(f.read())
        _lib_cache[lib] = {e[1]: e for e in tree if isinstance(e, list) and e[0] == "symbol"}
    sym = _lib_cache[lib][name]
    if any(isinstance(e, list) and e[0] == "extends" for e in sym):
        raise SystemExit(f"{lib_id} extends another symbol; pick a base symbol")
    out = list(sym)
    out[1] = Q(lib_id)
    return out


def symbol_pins(sym):
    """pin number -> (x, y, angle) in symbol coordinates (y up)."""
    pins = {}

    def walk(node):
        for e in node:
            if isinstance(e, list):
                if e[0] == "pin":
                    at = next(a for a in e if isinstance(a, list) and a[0] == "at")
                    num = next(a for a in e if isinstance(a, list) and a[0] == "number")[1]
                    pins[str(num)] = (float(at[1]), float(at[2]), float(at[3]) if len(at) > 3 else 0.0)
                else:
                    walk(e)
    walk(sym)
    return pins


def symbol_pin_names(sym):
    """pin number -> pin name, as written in the symbol."""
    names = {}

    def walk(node):
        for e in node:
            if isinstance(e, list):
                if e[0] == "pin":
                    name = next(a for a in e if isinstance(a, list) and a[0] == "name")[1]
                    num = next(a for a in e if isinstance(a, list) and a[0] == "number")[1]
                    names[str(num)] = str(name)
                else:
                    walk(e)
    walk(sym)
    return names


# --------------------------------------------------------------------------
# Schematic: every pin gets a short wire stub and a net label
# --------------------------------------------------------------------------
def uid():
    return str(uuid.uuid4())


def snap(v, g=1.27):
    return round(round(v / g) * g, 4)


def write_schematic(root_uuid, sym_uuids):
    pin_net = {(ref, pin): net for net, members in NETS.items() for ref, pin in members}
    used_libs, lib_syms, items = set(), [], []
    font = ["effects", ["font", ["size", "1.27", "1.27"]]]
    for ref, (lib_id, value, fp, _pcb, (sx, sy)) in PARTS.items():
        sym = lib_symbol(lib_id)
        if lib_id not in used_libs:
            used_libs.add(lib_id); lib_syms.append(sym)
        sx, sy = snap(sx * 1.6, 2.54), snap(sy * 1.6, 2.54)  # spread over the A2 sheet, keep on grid
        pins = symbol_pins(sym)

        def prop(k, v, dx, dy, hide=False):
            eff = ["effects", ["font", ["size", "1.27", "1.27"]]] + (["hide"] if hide else [])
            return ["property", Q(k), Q(v), ["at", str(sx + dx), str(sy + dy), "0"], eff]

        virtual = fp is None  # power flags: schematic only
        yn = lambda b: "yes" if b else "no"
        node = ["symbol", ["lib_id", Q(lib_id)], ["at", str(sx), str(sy), "0"], ["unit", "1"],
                ["in_bom", yn(not virtual and ref not in NO_BOM)], ["on_board", yn(not virtual)], ["dnp", yn(ref in OPTIONAL)],
                ["uuid", Q(sym_uuids[ref])],
                prop("Reference", ref, 3.81, -2.54, hide=virtual), prop("Value", value, 3.81, 2.54),
                prop("Footprint", fp or "", 0, 5.08, hide=True), prop("Datasheet", "~", 0, 7.62, hide=True),
                prop("MPN", MPN.get(ref, ""), 0, 10.16, hide=True)]
        for num in pins:
            node.append(["pin", Q(num), ["uuid", Q(uid())]])
        node.append(["instances", ["project", Q(NAME), ["path", Q("/" + root_uuid), ["reference", Q(ref)], ["unit", "1"]]]])
        items.append(node)

        for num, (px, py, ang) in pins.items():
            net = pin_net.get((ref, num))
            ax, ay = sx + px, sy - py  # symbol y is up, schematic y is down
            if (ref, num) in NO_CONNECT:
                items.append(["no_connect", ["at", str(round(ax, 4)), str(round(ay, 4))], ["uuid", Q(uid())]])
                continue
            if net is None:
                raise SystemExit(f"{ref} pin {num} is not on any net")
            ox, oy = -math.cos(math.radians(ang)), math.sin(math.radians(ang))
            ex, ey = round(ax + 2.54 * ox, 4), round(ay + 2.54 * oy, 4)
            items.append(["wire", ["pts", ["xy", str(round(ax, 4)), str(round(ay, 4))], ["xy", str(ex), str(ey)]],
                          ["stroke", ["width", "0"], ["type", "default"]], ["uuid", Q(uid())]])
            rot = {(-1, 0): 180, (1, 0): 0, (0, -1): 90, (0, 1): 270}[(round(ox), round(oy))]
            just = "left" if rot in (0, 90) else "right"
            items.append(["label", Q(net), ["at", str(ex), str(ey), str(rot)], ["fields_autoplaced"],
                          ["effects", ["font", ["size", "1.27", "1.27"]], ["justify", just, "bottom"]], ["uuid", Q(uid())]])

    sch = ["kicad_sch", ["version", "20230121"], ["generator", "eeschema"], ["uuid", Q(root_uuid)],
           ["paper", "A2"],
           ["title_block", ["title", Q(TITLE)], ["rev", Q(REV)],
            ["comment", "1", Q("Generated by pcb/generate.py - edit the script, not this file")]],
           ["lib_symbols"] + lib_syms] + items + [["sheet_instances", ["path", Q("/"), ["page", Q("1")]]]]
    with open(os.path.join(HERE, NAME + ".kicad_sch"), "w") as f:
        f.write(sexp_dump(sch) + "\n")


# --------------------------------------------------------------------------
# PCB
# --------------------------------------------------------------------------
def mm(x, y):
    return pcbnew.VECTOR2I_MM(x, y)


def write_pcb(root_uuid, sym_uuids):
    board = pcbnew.BOARD()
    nets = {}
    for name in NETS:
        ni = pcbnew.NETINFO_ITEM(board, "/" + name)  # match the schematic's local-label net names
        board.Add(ni); nets[name] = ni
    pin_net = {(ref, pin): net for net, members in NETS.items() for ref, pin in members}

    fps = {}
    for ref, (lib_id, value, fpid, place, _s) in PARTS.items():
        if fpid is None:
            continue
        x, y, rot = place
        lib, name = fpid.split(":")
        fp = pcbnew.FootprintLoad(os.path.join(FP_DIR, lib + ".pretty"), name)
        if fp is None:
            raise SystemExit(f"footprint not found: {fpid}")
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(ref); fp.SetValue(value)
        fp.Value().SetVisible(False)
        if ref.startswith(("H", "J")) or ref in HIDE_REF:  # holes, connectors with their own silk labels
            fp.Reference().SetVisible(False)  # avoid clutter on holes and buck pads
        fp.SetPosition(mm(x, y)); fp.SetOrientationDegrees(rot)
        fp.SetPath(pcbnew.KIID_PATH("/" + sym_uuids[ref]))
        fp.SetDNP(ref in OPTIONAL)
        fp.SetField("MPN", MPN.get(ref, ""))  # match the schematic field (parity check)
        fp.GetField("MPN").SetVisible(False)
        board.Add(fp); fps[ref] = fp
        names = None
        for pad in fp.Pads():
            num = pad.GetNumber()
            net = pin_net.get((ref, num))
            if net:
                pad.SetNet(nets[net])
            elif (ref, num) in NO_CONNECT:
                # give a no-connect pin the same net name the schematic does (parity check)
                names = names or symbol_pin_names(lib_symbol(lib_id))
                ni = pcbnew.NETINFO_ITEM(board, f"unconnected-({ref}-{names[num]}-Pad{num})")
                board.Add(ni); pad.SetNet(ni)

    def resolve(pt, near):
        if pt[0] == "pad":
            _, ref, num = pt
            cands = [p for p in fps[ref].Pads() if p.GetNumber() == num]
            if near is None:
                p = cands[0]
            else:
                p = min(cands, key=lambda c: (c.GetPosition().x / 1e6 - near[0]) ** 2 + (c.GetPosition().y / 1e6 - near[1]) ** 2)
            return (p.GetPosition().x / 1e6, p.GetPosition().y / 1e6)
        if pt[0] == "via":
            return (pt[1], pt[2])
        return pt

    if os.environ.get("PRINT_PADS"):
        for ref in os.environ["PRINT_PADS"].split(","):
            for p in fps[ref].Pads():
                b = p.GetBoundingBox()
                print(ref, p.GetNumber(), "%.3f %.3f" % (p.GetPosition().x / 1e6, p.GetPosition().y / 1e6),
                      "box x %.2f..%.2f y %.2f..%.2f" % (b.GetLeft() / 1e6, b.GetRight() / 1e6, b.GetTop() / 1e6, b.GetBottom() / 1e6))

    for route in ROUTES:
        net, width, pts = route[:3]
        layer = pcbnew.B_Cu if len(route) > 3 and route[3] == "B" else pcbnew.F_Cu
        small = width < 0.4  # fine-pitch signals get small vias
        coords = []
        for i, pt in enumerate(pts):
            near = None
            if pt[0] == "pad":
                nb = pts[i + 1] if i + 1 < len(pts) else pts[i - 1]
                near = nb[1:] if nb[0] == "via" else (nb if nb[0] != "pad" else None)
            coords.append(resolve(pt, near))
            if pt[0] == "via":
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(mm(*coords[-1])); v.SetDrill(pcbnew.FromMM(0.3 if small else 0.4))
                v.SetWidth(pcbnew.FromMM(0.6 if small else 0.8)); v.SetNet(nets[net])
                board.Add(v)
        for a, b in zip(coords, coords[1:]):
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(mm(*a)); t.SetEnd(mm(*b)); t.SetWidth(pcbnew.FromMM(width))
            t.SetLayer(layer); t.SetNet(nets[net])
            board.Add(t)

    # Fab/assembly origin at the board's bottom-left corner (placement CSV, Gerbers, drill)
    board.GetDesignSettings().SetAuxOrigin(mm(BX0, BY0 + BH))

    edge = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_RECT)
    edge.SetStart(mm(BX0, BY0)); edge.SetEnd(mm(BX0 + BW, BY0 + BH))
    edge.SetLayer(pcbnew.Edge_Cuts); edge.SetWidth(pcbnew.FromMM(0.1))
    board.Add(edge)

    for text, x, y, size in SILK:
        t = pcbnew.PCB_TEXT(board)
        t.SetText(text); t.SetPosition(mm(x, y)); t.SetLayer(pcbnew.F_SilkS)
        t.SetTextSize(mm(size, size)); t.SetTextThickness(pcbnew.FromMM(size * 0.15))
        board.Add(t)

    zone = pcbnew.ZONE(board)
    zone.SetLayer(pcbnew.B_Cu); zone.SetNet(nets["GND"])
    zone.SetLocalClearance(pcbnew.FromMM(0.5))
    zone.SetMinThickness(pcbnew.FromMM(0.25))
    ol = zone.Outline(); ol.NewOutline()
    for x, y in [(BX0 + .5, BY0 + .5), (BX0 + BW - .5, BY0 + .5), (BX0 + BW - .5, BY0 + BH - .5), (BX0 + .5, BY0 + BH - .5)]:
        ol.Append(pcbnew.FromMM(x), pcbnew.FromMM(y))
    board.Add(zone)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())

    board.Save(os.path.join(HERE, NAME + ".kicad_pcb"))


def write_lib_tables():
    """Project-local library tables so the project opens/checks without global KiCad setup."""
    sym_libs = sorted({p[0].split(":")[0] for p in PARTS.values()})
    fp_libs = sorted({p[2].split(":")[0] for p in PARTS.values() if p[2]})
    with open(os.path.join(HERE, "sym-lib-table"), "w") as f:
        f.write("(sym_lib_table\n  (version 7)\n")
        for lib in sym_libs:
            f.write(f'  (lib (name "{lib}")(type "KiCad")(uri "{SYM_DIR}/{lib}.kicad_sym")(options "")(descr ""))\n')
        f.write(")\n")
    with open(os.path.join(HERE, "fp-lib-table"), "w") as f:
        f.write("(fp_lib_table\n  (version 7)\n")
        for lib in fp_libs:
            f.write(f'  (lib (name "{lib}")(type "KiCad")(uri "{FP_DIR}/{lib}.pretty")(options "")(descr ""))\n')
        f.write(")\n")


def write_project():
    write_lib_tables()
    path = os.path.join(HERE, NAME + ".kicad_pro")
    pro = {"meta": {"filename": NAME + ".kicad_pro", "version": 1},
           "board": {"design_settings": {"rules": {"min_clearance": 0.2, "min_track_width": 0.25}}},
           "sheets": [], "text_variables": {}}
    with open(path, "w") as f:
        json.dump(pro, f, indent=2)




if __name__ == "__main__":
    # Stable UUIDs so regenerating doesn't churn every line of the outputs.
    ns = uuid.UUID("3b8f6a52-2d4e-4f7a-9c11-5e0d8b7f2c34")
    root = str(uuid.uuid5(ns, "root"))
    syms = {ref: str(uuid.uuid5(ns, "sym/" + ref)) for ref in PARTS}
    uuid.uuid4 = lambda _c=[0]: (_c.__setitem__(0, _c[0] + 1), uuid.uuid5(ns, f"item/{_c[0]}"))[1]
    write_project()
    write_schematic(root, syms)
    write_pcb(root, syms)
    print("wrote", NAME + ".kicad_sch", NAME + ".kicad_pcb", NAME + ".kicad_pro")
