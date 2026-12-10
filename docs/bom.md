# Bill of materials and wiring

What you actually need to buy, stage by stage. The point of splitting it
this way is that **Stage 1 needs almost nothing beyond the kit** — don't
buy the Stage 3 parts until Stage 1 drives.

Nothing here has been bought or tested yet. Quantities are for one car.

---

## Stage 1 — basic mobility

### Do you need a breadboard? No.

Not for Stage 1. Every connection is pin-to-pin:

- Arduino → L298N is six signal wires plus a ground.
- Motors → L298N go into screw terminals.
- Battery → L298N goes into a screw terminal.

A breadboard adds wobble and contact resistance for no benefit here. It
starts earning its place at Stage 3, where several boards need to share 5 V
and ground — see below.

### Do you need resistors? No.

Not for Stage 1. Resistors appear at Stage 3, for one voltage divider.

### What you do need

| Item | Qty | Notes |
|------|-----|-------|
| Jumper wires, **male-to-female**, 20 cm | ~20 | Arduino headers are female sockets, L298N logic pins are male. This is the combination you need; buying only male-to-male is the usual mistake. |
| Hook-up wire, 22 AWG, red and black | ~2 m | Motor and battery power. Thinner than 22 AWG will heat up. Your kit includes some. |
| **Soldering iron + solder** | 1 | See below — this is the one that stops people. |
| Heat-shrink tubing or electrical tape | — | Over every soldered motor tab. |
| Small flat screwdriver | 1 | L298N screw terminals are ~2.5 mm. |
| Phillips screwdriver | 1 | Chassis assembly. |

### The soldering iron is not optional

TT gear motors ship with bare metal tabs and no wires. You have to solder a
red and a black wire to each of the four motors. There is no clip-on
alternative that survives vibration.

If you have never soldered: tin the tab, tin the wire, then touch them
together with the iron. Keep it brief — too much heat melts the plastic
end bell. Sleeve each joint with heat shrink, because the tabs sit right
next to the spinning gearbox.

### For learning, before any motors

| Item | Qty | Notes |
|------|-----|-------|
| 5 mm LED, any colour | 2-4 | Stand-ins for a motor channel |
| 220 Ω resistor, 1/4 W | 2-4 | One per LED, always |

A few cents, and they let you watch the firmware's direction logic and PWM
on the bench before any motor or battery is involved. See
[electronics-101.md](electronics-101.md) section 9. An LED must always have
a resistor in series with it — on its own it draws more than an Arduino pin
can give and burns out.

### Motor noise capacitors — cheap, and worth doing now

| Item | Qty | Notes |
|------|-----|-------|
| 0.1 µF (100 nF) ceramic capacitor | 4 | One soldered directly across each motor's two terminals. |

Brushed DC motors throw electrical noise back down their power wires every
time a brush crosses a commutator segment. That noise is a common cause of
the Arduino resetting at random, and later of the ESP32-CAM browning out
mid-stream. A 10-cent capacitor across each motor's terminals suppresses
most of it.

Solder them at the same time as the motor wires. Retro-fitting means taking
the chassis apart again.

---

## Stage 2 — voice control

Nothing new in hardware. Voice recognition runs on the laptop and reaches
the car over the serial link you already have.

---

## Stage 3 — camera and autonomy

### Now you need a breadboard

| Item | Qty | Notes |
|------|-----|-------|
| Mini breadboard, 170 or 400 tie points | 1 | Zip-tie or double-sided tape it to the deck. |

Two jobs it does:

1. **Common ground and 5 V distribution.** The Arduino, the ESP32-CAM, the
   HC-SR04 and the buck converter all need to share a ground. A single
   ground point avoids the star of daisy-chained jumpers that causes
   intermittent faults.
2. **Holding the voltage divider** below.

If you would rather make it permanent, a small piece of perfboard soldered
up does the same job and survives vibration better.

### Now you need resistors — two of them

| Item | Qty | Notes |
|------|-----|-------|
| 1 kΩ resistor, 1/4 W | 1 | Divider, high side |
| 2 kΩ resistor, 1/4 W | 1 | Divider, low side |

Only **one** of the two serial lines needs shifting:

- **Uno TX → ESP32-CAM RX** needs the divider. The Uno drives 5 V, and the
  ESP32's pins are 3.3 V. Feeding 5 V in stresses the pin and can damage it.
  With 1 kΩ and 2 kΩ: `5 V × 2/(1+2) = 3.33 V`. Correct.
- **ESP32-CAM TX → Uno RX** connects directly. The ATmega328P reads
  anything above `0.6 × 5 V = 3.0 V` as HIGH, and the ESP32 drives 3.3 V.
  That is only 0.3 V of margin, so it works but is not generous. If you see
  corrupted characters, that line is the first suspect.

```
  Uno TX (5V) ----[ 1k ]----+---- ESP32-CAM RX (3.3V)
                            |
                          [ 2k ]
                            |
                           GND
```

A **4-channel logic level converter module** (BSS138 or TXS0108E, about the
price of a coffee) replaces the divider, works in both directions, and
removes the marginal-threshold worry on the other line. If you are buying
anyway, buy that instead of the resistors.

The **HC-SR04 needs no resistors** with a 5 V Arduino. Its ECHO pin outputs
5 V, which the Uno reads directly. You would only need a divider if a 3.3 V
board were reading it.

### The part that will block you: a USB-to-serial adapter

| Item | Qty | Notes |
|------|-----|-------|
| USB-to-TTL serial adapter (CP2102, CH340 or FTDI) | 1 | Must support 3.3 V logic. |

**The ESP32-CAM has no USB port.** You cannot plug it into your laptop. To
flash it you wire an external adapter to its U0R/U0T pins, bridge **GPIO0 to
GND** to put it in download mode, power-cycle it, upload, then remove the
GPIO0 jumper and power-cycle again.

The alternative is an **ESP32-CAM-MB** baseboard, which is the same adapter
pre-wired with a micro-USB socket and a boot button. If you are ordering the
camera now, order the MB baseboard with it — it is a few dollars and saves a
lot of fiddling.

### Power

| Item | Qty | Notes |
|------|-----|-------|
| 5 V buck converter (LM2596 or MP1584) | 1 | Dedicated supply for the ESP32-CAM. |

The ESP32-CAM pulls bursts of several hundred mA when the camera and Wi-Fi
are both active. Do not run it from the Arduino's 5 V pin — the Arduino's
regulator cannot supply that, and the dips will crash the camera.

See [architecture.md](architecture.md) section 6 for the full power layout,
and section 2.1 for why four motors on one L298N is the open question.

---

## Test equipment

| Item | Notes |
|------|-------|
| **Multimeter** | The single most useful thing you can own for this. |

You need it for three specific jobs in this project:

1. **Continuity**, before applying power, to catch a short between a motor
   terminal and the chassis screws.
2. **Measuring stall current** of one motor, which decides whether one
   L298N can carry four motors or whether you need two. See below.
3. **Checking the battery under load.** Four AA cells read 6 V unloaded and
   can sag a long way with four motors pulling. A pack that reads fine at
   rest and collapses under load looks exactly like a firmware bug.

### What stall current is, and how to measure it

A motor draws current in proportion to how hard it is working:

| State | Current | Why |
|-------|---------|-----|
| Spinning freely, no load | lowest | A spinning motor generates a voltage that opposes the supply (back-EMF), which limits the current. |
| Driving the car | middle | |
| **Stalled** — powered but held still | **highest** | No rotation means no back-EMF, so nothing limits the current except the winding's own resistance. |

So **stall current is the worst case**: the most a motor can ever pull. It
happens in normal use — the car pushes against a wall, a wheel jams on a
rug, or the motor is asked to start moving a car that is too heavy. It is
the number a driver must survive, not the average.

For a TT motor at 6 V, expect very roughly 1 A stalled against roughly
0.15 A free-running. But the spread between cheap motors is wide, which is
exactly why it is worth measuring your own rather than trusting a figure.

**Why it decides the driver question.** Two motors in parallel on one L298N
channel draw the sum of their currents. If one stalls at 1.2 A, that
channel sees 2.4 A in the worst case, against the L298N's ~2 A rating. That
is the whole argument in [architecture.md](architecture.md) section 2.1,
and it turns on a number you do not have yet.

**How to measure it:**

1. Set the multimeter to **DC amps**, and move the red probe to the **10 A
   jack**. Do not use the mA jack — it is fused at a few hundred mA and you
   will blow the fuse on the first try.
2. Wire the meter **in series** with one motor, so the current flows
   through it: `battery + → meter → motor → motor → battery −`.
3. Run it at the voltage you will actually use, not a bench 12 V.
4. Note the free-running reading first.
5. Grip the wheel so it cannot turn, and read the current. **Hold it for
   under a second.** A stalled motor turns all that power into heat and
   will cook its own windings if you leave it.
6. Repeat for each of the four motors; take the highest.

Then: `2 × highest stall current` is what one L298N channel must survive.
Compare with 2 A and decide.

---

## Summary: what to buy now vs later

**To learn with, before anything else:** 2-4 LEDs and matching 220 Ω
resistors. Pennies, and they teach the firmware's logic safely.

**Before Stage 1:** soldering iron, solder, heat shrink, male-to-female
jumpers, 22 AWG wire, 4 × 0.1 µF capacitors, screwdrivers, multimeter.

**Before Stage 3:** mini breadboard, USB-to-TTL adapter (or ESP32-CAM-MB),
logic level converter or 1 kΩ + 2 kΩ, 5 V buck converter.

**Possibly also:** a second L298N or a TB6612FNG, and a larger battery pack,
depending on what the stall-current measurement says.
