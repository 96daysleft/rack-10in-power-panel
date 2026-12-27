# DIY USB-C to micro-USB cables (charge only)

To power the Pi 3B+s, you can build your own cables. Each one needs 5 V, ground and one 5.1 kΩ resistor.

**Why the 5.1 kΩ (Rd):** USB-C uses the same plug at both ends, so a port can't assume there's a device on the other end. A USB-C port keeps VBUS **off** until it sees a 5.1 kΩ pull-down on CC that says "a device is here." A micro-USB device such as the Pi 3B+ is older than USB-C and has no CC pin, so the cable has to carry that resistor for it. Store-bought USB-C to micro-USB cables should have one, but some cheap ones don't.

- **The PD modules need it too.** Each one is a USB-C source, so expect **0 V** from a cable without the 5.1 kΩ, just like on a USB-C charger or power bank.

## Easiest method: cut a USB-C to USB-C cable

A basic C-to-C cable already has a CC wire inside, so the resistor can go at the cut end. Each cable makes **two** Pi cables, so four cover all eight ports.

**Buy** a basic 60 W / 3 A, USB 2.0 cable. Skip 100 W, 240 W and Thunderbolt cables, which have extra wires and chips. These don't work:

- **USB-A to USB-C cables:** no CC wire, and the plug has a 56 kΩ resistor meant for USB-A.
- **2-wire USB-C pigtails**, unless the listing says 5.1 kΩ is built in.
- **4-wire USB-C pigtails** (red, black, green, white): green and white are data, not CC.

**Wire colors** in the cable tested for this build. Other cables can differ, so always run the test below:

| Wire | Use | Connect to |
|---|---|---|
| Red | VBUS, 5 V | Micro-USB red |
| Bare | GND | Micro-USB ground (usually black) |
| Blue | CC | 5.1 kΩ resistor to bare |
| Green, white | Data | Nothing: trim and insulate each one |

```
cut USB-C cable                      micro-USB pigtail
 red  ─────────────────────────────── red
 bare ─────────────┬───────────────── black
 blue ──[ 5.1 kΩ ]─┘
 green, white: trimmed and insulated
```

**Find CC with the resistor test:**

1. Cut the cable, strip the ends and keep them all apart.
2. With it **unplugged**, connect the 5.1 kΩ between blue and bare.
3. Plug it into a USB-C charger that stays off with nothing connected. Some USB-C ports, such as those on surge protectors, can have 5 V on all the time and will pass any cable.
4. Measure red to bare: **about 5 V** means blue is CC. Flip the plug over and check again.
5. If you get 0 V, unplug it and try white, then green, in place of blue. **Never red.**

**Then join it:** unplug it, solder the resistor and the red and ground joints, and insulate every joint and the bare wire separately. Cover the whole splice with heat-shrink for strain relief. Test both halves of the cable, then run the [checks below](#before-first-use).

## Building from a bare USB-C plug

Only two wires run the length of the cable, plus one resistor in the USB-C plug:

```
USB-C plug                                   micro-USB plug
 VBUS (A4/A9/B4/B9) ────── red, 20-22 AWG ──── VBUS (pin 1)
 GND  (A1/A12/B1/B12) ──── black, 20-22 AWG ── GND  (pin 5)
 CC   (A5) ──[ 5.1 kΩ ]── GND    (in the USB-C plug)
 D+, D−, SBU, VCONN: not connected            D+ (2), D− (3), ID (4): not connected
```

- **One resistor per cable.** A USB-C plug has only one CC pin.
- **Check the plug first.** Many DIY USB-C plug breakout boards already have the 5.1 kΩ on them, often marked `R1 5K1` or `5.1K`. Don't add a second one: two in parallel make 2.55 kΩ, which a charger reads as a fault.
- **Never** put a resistor in series in VBUS or GND.

**Fitting the resistor:**

1. **On a plug breakout board (best):** solder a 0603 or 0805 SMD 5.1 kΩ, or a 1/8 W through-hole one, straight across the `CC` and `GND` pads. Then close the plug shell, or heat-shrink over the whole board.
2. **Inline, on a bare plug with solder cups:** the resistor goes from the CC pin to ground, so it can't sit in either of the two cable wires on its own.
   - Use a small 1/8 W axial resistor and trim its legs short.
   - Solder one leg to the **CC (A5)** cup.
   - Solder the other leg to the **GND** cup, or to the black wire where it joins the plug.
   - Put 1.5 mm heat-shrink over the resistor and its bare legs first, so they can't touch VBUS or the metal shell.
   - Then shrink a larger piece (6–9 mm, ideally adhesive-lined) over the whole plug end and the start of the cable. That also gives the joints strain relief.
3. **Not mid-cable:** with a bare plug, CC is right there, so running a third wire just to put the resistor further along adds nothing. A cut C-to-C cable is different, because its CC wire is already there.

**Leave the data pins open on the Pi cables.** A Pi 3B+ takes full power with no data lines. If a cable is ever meant for charging a phone, bridging D+ to D− inside the micro-USB plug (pins 2–3) makes it charge faster. Don't do that on the Pi cables.

## Before first use

1. **Continuity:** with a meter, check VBUS to VBUS and GND to GND end to end, with **no** continuity between VBUS and GND.
2. **Resistor:** measure about 5.1 kΩ between CC and GND.
3. **Voltage and polarity:** plug it into a PD module or USB-C charger and check about 5 V at the micro-USB end, the right way round, **before** connecting a Pi.
4. **On the Pi:** after it boots under load, `vcgencmd get_throttled` should return `0x0`.
