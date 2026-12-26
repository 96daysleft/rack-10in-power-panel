# DIY USB-C to micro-USB cables (charge only)

To power the Pi 3B+s, you can build your own cables. Only two wires run the length of the cable, plus one resistor in the USB-C plug:

```
USB-C plug                                   micro-USB plug
 VBUS (A4/A9/B4/B9) ────── red, 20-22 AWG ──── VBUS (pin 1)
 GND  (A1/A12/B1/B12) ──── black, 20-22 AWG ── GND  (pin 5)
 CC   (A5) ──[ 5.1 kΩ ]── GND    (in the USB-C plug)
 D+, D−, SBU, VCONN: not connected            D+ (2), D− (3), ID (4): not connected
```

**Why the 5.1 kΩ (Rd):** USB-C uses the same plug at both ends, so a port can't assume there's a device on the other end. A USB-C port keeps VBUS **off** until it sees a 5.1 kΩ pull-down on CC that says "a device is here." A micro-USB device such as the Pi 3B+ is older than USB-C and has no CC pin, so the cable has to carry that resistor for it. Every store-bought USB-C to micro-USB cable has one.

- **The PD modules need it too.** Each one is a USB-C source, so expect **0 V** from a cable without the 5.1 kΩ, just like on a USB-C charger or power bank.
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
3. **Not mid-cable:** the resistor needs both CC and GND, and CC exists only inside the USB-C plug. Running a third wire just to put the resistor halfway along adds nothing.

**Leave the data pins open on the Pi cables.** A Pi 3B+ takes full power with no data lines. If a cable is ever meant for charging a phone, bridging D+ to D− inside the micro-USB plug (pins 2–3) makes it charge faster. Don't do that on the Pi cables.

**Before first use:**

1. **Continuity:** with a meter, check VBUS to VBUS and GND to GND end to end, with **no** continuity between VBUS and GND.
2. **Resistor:** measure about 5.1 kΩ between the USB-C plug's CC and GND, or between the CC pin and the shell if the shell is grounded.
3. **Voltage:** plug it into a PD module and check about 5 V at the micro-USB end.
4. **On the Pi:** after it boots under load, `vcgencmd get_throttled` should return `0x0`.
