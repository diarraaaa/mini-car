# Electronics 101 for Phase 1

Written for someone who can program but has not done electronics. Read it
once through, then work the exercises at the end. You can start today with
nothing but an Arduino and a USB cable.

Everything here is aimed at one goal: understanding **why Stage 1 is wired
the way it is**, so the wiring table in the [README](../README.md) stops
being a magic spell you copy.

---

## 1. The three quantities

Electricity is easiest to picture as water in pipes.

![Voltage, current and resistance as water in a pipe](figures/water-analogy.svg)

| Quantity | Unit | Water analogy | In this project |
|----------|------|---------------|-----------------|
| **Voltage** (V) | volts | Pressure | 6 V from the battery, 5 V logic, 3.3 V on the ESP32 |
| **Current** (I) | amps | Flow rate | ~0.15 A per motor spinning, ~1 A stalled |
| **Resistance** (R) | ohms | How narrow the pipe is | The motor windings, the resistors in a divider |

They relate by **Ohm's law**: `V = I × R`.

### The one idea beginners get backwards

**You supply voltage. The load decides the current.**

A 6 V battery does not "push 2 amps into" a motor. It holds 6 V across
whatever you connect, and that thing draws however much current it wants,
following Ohm's law. A motor that is working hard has low effective
resistance, so it draws a lot. A motor spinning freely draws little.

This is why a power supply is rated like "5 V, 2 A": the 5 V is what it
*gives*, the 2 A is the most it can *tolerate being taken*. Exceed it and
the voltage sags or something burns.

Almost every power problem in this project is a version of that sentence.

---

## 2. Circuits are loops, and that is what ground means

Current has to flow out of a source and back to it. A wire that goes
somewhere and stops does nothing. Every circuit is a complete loop.

![A circuit is a loop, and ground is the shared zero](figures/shared-ground.svg)

The return path is called **ground** (GND). On your car, every board's
ground connects together, and that shared connection does two jobs:

1. **It completes the loops.** Current from the battery through the motor
   has to get back to the battery.
2. **It is the reference for every voltage.** This is the subtle one.

### Why "voltage" is meaningless without a reference

Voltage is always a *difference between two points*. Saying "this pin is at
3.3 V" is shorthand for "3.3 V higher than ground".

If the Arduino and the ESP32-CAM do not share a ground, then "3.3 V" on one
board and "3.3 V" on the other are measured against different zeros. They
can differ by any amount. The ESP32 sends what it thinks is a clean HIGH
and the Arduino reads noise.

If you are a programmer: it is the same class of bug as two services
exchanging timestamps without agreeing on a timezone. Both numbers are
correct locally and meaningless together.

**This is why "common ground" appears in every wiring instruction and why
forgetting it causes symptoms that look like software bugs.**

---

## 3. Why the Arduino cannot drive a motor

Here is the whole reason the L298N exists.

![Pin current versus motor current, drawn to scale](figures/current-scale.svg)

| | Current |
|---|---|
| What one Arduino pin can safely source | **20 mA** |
| Absolute maximum before damage | 40 mA |
| Maximum for the whole chip, all pins together | 200 mA |
| What one TT motor draws spinning freely | **~150 mA** |
| What one TT motor draws stalled | **~1000 mA** |

A motor wants roughly **50 times** more current than a pin can give.
Connect one directly to a pin and you destroy the pin, probably the chip.

So the job splits in two:

- The **Arduino decides**. It outputs tiny signals: "left side forward, at
  60% speed". These carry almost no current.
- The **L298N does**. It takes those signals and switches the battery's
  big current through to the motors.

The L298N is a **motor driver**: a device that lets a small signal control
a large current. Nothing more conceptual than that.

The battery's current never goes near the Arduino. It goes
`battery → L298N → motor → L298N → battery`. The Arduino only whispers
instructions from the side.

---

## 4. Inside the driver: the H-bridge

To make a DC motor spin the other way, you **reverse the polarity** across
it. Swap its two wires and it runs backwards.

Obviously you cannot swap wires while driving. So the driver contains four
electronic switches arranged in an H shape, with the motor as the crossbar.
Which pair you close decides which way the current crosses the motor:

![The H-bridge in forward, reverse and shoot-through](figures/h-bridge.svg)

| Closed switches | Current through motor | Result |
|-----------------|----------------------|--------|
| S1 and S4 | left to right | Forward |
| S2 and S3 | right to left | Reverse |
| None | none | Coast (freewheel) |
| S2 and S4 | shorted together | Brake |
| **S1 and S2** | **straight to ground** | **Dead short. Destroys the driver.** |

That last row is called **shoot-through**, and it is why you never control
the switches individually. The L298N exposes two pins per channel —
`IN1` and `IN2` — and its internal logic guarantees it never shorts itself.

That is where the direction table in the README comes from:

| IN1 | IN2 | Meaning |
|-----|-----|---------|
| HIGH | LOW | Forward (S1 + S4) |
| LOW | HIGH | Reverse (S2 + S3) |
| LOW | LOW | Coast |

In the firmware, `setMotor()` is doing exactly this and nothing else:

```c
digitalWrite(inA, speed > 0 ? HIGH : LOW);
digitalWrite(inB, speed > 0 ? LOW : HIGH);
```

### The enable pin

Each channel also has an **enable** pin, `ENA` or `ENB`. Think of it as the
channel's master switch: LOW means the whole bridge is off regardless of
IN1/IN2. That is the pin we feed PWM into for speed, which is the next
section.

**This is why you remove the ENA/ENB jumpers.** The board ships with little
plastic jumper caps tying those pins to 5 V, which means "always fully on".
Leave them on and the motor only ever runs at full speed, ignoring your
code. Remove them, wire those pins to the Arduino, and you control speed.

---

## 5. PWM: faking an analog voltage

A digital pin can only do two things: 5 V (HIGH) or 0 V (LOW). There is no
`digitalWrite(pin, 2.5)`.

So how do you run a motor at half speed? You switch the pin on and off very
fast — about 490 times a second on the Uno — and vary the fraction of time
it spends on. That fraction is the **duty cycle**. The dashed line is the
average the motor actually feels:

![PWM waveforms at 25, 50 and 100 percent duty cycle](figures/pwm.svg)

The motor's own inertia smooths this into steady motion; it physically
cannot start and stop 490 times a second. It just feels an average.

In code: `analogWrite(pin, 0..255)`, where 255 is 100%. The name is
misleading — it is not analog, it is pulse-width modulation.

**Only some pins can do it.** On the Uno: **3, 5, 6, 9, 10, 11**, marked
with a `~` on the board. That is why the firmware puts ENA on D9 and ENB on
D10 and nothing else there. The direction pins do not need PWM, because
they are only ever fully on or fully off.

A programmer's framing: PWM is time-slicing a boolean to approximate a
float.

### Deadband: why low numbers do nothing

Below some duty cycle there is not enough torque to overcome the gearbox's
own friction. The motor hums audibly and does not turn — which is bad for
it, since current flows and nothing moves.

That is what `MIN_PWM` in the firmware is for: it refuses to output a value
in the useless range. Find your real value experimentally and set it.

---

## 6. The power problems you will actually hit

### Voltage drop across the driver

The L298N is an old design built from bipolar transistors, and its switches
are not perfect. They **drop roughly 2 V**:

![Two of six volts lost in the driver, four reach the motors](figures/voltage-drop.svg)

That is why the BOM flags 4 × AA as marginal for four motors. It is also
where the heat comes from: those 2 V times the current are turned into
warmth in that black heatsink. At 2 A that is about 4 watts of heat.

Newer drivers (TB6612FNG, or anything MOSFET-based) drop a fraction of that.
This is the single best upgrade if the car feels weak.

### Brownout: why the Arduino resets when motors start

When motors kick in, they yank a large current. The battery's voltage dips
for a moment. If the Arduino is fed from the same sagging supply and the
voltage falls below its minimum, it **reboots** — mid-drive.

![Supply voltage dipping below the reset threshold](figures/brownout.svg)

The symptom is a car that restarts whenever it starts moving, which looks
exactly like a software crash. It is not. Fixes: a stronger battery,
separate supplies for logic and motors, and the capacitors below.

### Motors are electrically noisy

Inside a brushed motor, carbon brushes physically scrape across the
commutator, making and breaking contact thousands of times a second. Each
break is a tiny spark that throws electrical noise back down the power
wires.

A **0.1 µF capacitor across each motor's terminals** absorbs most of it.
This is why the BOM says to solder them on while you have the iron out.

### Back-EMF and why you are already protected

A motor is a coil of wire, and a coil resists sudden changes in current.
When the driver switches a motor off, the collapsing magnetic field
produces a brief high-voltage spike in the opposite direction — hundreds of
volts, from a 6 V supply.

![The switch-off spike, and the diode that absorbs it](figures/flyback.svg)

Left unhandled, this destroys switching transistors. It is handled by
**flyback diodes**, which give the spike a harmless path.

**Good news: the L298N board already has them.** That diode array on the
board is exactly this. You do not need to add anything. But if you ever
drive a motor or relay from a bare transistor, remember this section.

---

## 7. Serial: how the Arduino hears commands

Serial is one wire carrying bits one after another, plus a shared ground.
There is no clock line — both ends just agree in advance how fast the bits
come. That agreed speed is the **baud rate**.

If the two ends disagree, you get garbage characters. That is the *only*
cause of the "Serial Monitor shows garbage" row in the troubleshooting
table. The firmware says `Serial.begin(115200)`, so the Serial Monitor must
also say 115200.

Two more terms you will meet:

- **TX** is transmit, **RX** is receive. They always cross: one device's
  TX goes to the other's RX.
- **Logic level** is what voltage counts as a 1. The Arduino uses 5 V, the
  ESP32-CAM uses 3.3 V. Mismatched levels is what the resistor divider in
  the BOM solves — but that is a Stage 3 problem.

---

## 8. Reading the Stage 1 wiring with understanding

![Stage 1 wiring](wiring-stage1.svg)

Now the table should explain itself:

| Arduino | L298N | Why that pin |
|---------|-------|--------------|
| D9 | ENA | Left speed. **Must be PWM** → 3/5/6/9/10/11 only |
| D7 | IN1 | Left direction. Plain digital is enough |
| D6 | IN2 | Left direction, the other half of the pair |
| D10 | ENB | Right speed. **Must be PWM** |
| D5 | IN3 | Right direction |
| D4 | IN4 | Right direction |
| GND | GND | Shared reference, section 2. Not optional |

And the power side:

- Battery `+` and `−` into the L298N's screw terminals. **The big current
  lives entirely on this side** and never touches the Arduino.
- ENA/ENB jumper caps removed, or speed control does nothing (section 4).
- Arduino powered by USB while you are at the desk. Simple and safe.

If the diagram's conventions are unfamiliar — why some lines are thick,
what a dot at a crossing means — see
[Reading diagrams](reading-diagrams.md).

---

## 9. What to actually do, in order

### Today — Arduino and USB cable only, no other parts

1. **Install the Arduino IDE.** Select Board → Arduino Uno, and the right
   COM port. Upload `File → Examples → 01.Basics → Blink`. The onboard LED
   on pin 13 blinks. This proves your toolchain works, which is the single
   biggest source of wasted time later.
2. **Change the delay to 100 and re-upload.** You now own the edit-upload
   loop.
3. **Open the Serial Monitor** (115200 baud) and run a sketch that prints.
   Watch what happens if you set the monitor to 9600 instead — that is the
   garbage from section 7, so you recognise it later.
4. **Upload this project's `motor_control.ino` with nothing attached.**
   Nothing can be damaged; there is no motor to drive. Then:
   - Send `F`. Nothing visible happens, but about half a second later the
     monitor prints `Timeout: stopped`. **You just watched the safety
     watchdog work.**
   - Send `T` and watch it narrate the self-test sequence.
   - Send `Q`. It prints `Rejected 'Q': stopped`. **That is the fail-safe:
     anything it does not understand becomes a stop.**

   You have now tested the entire command parser and the watchdog without
   owning a single motor.

### Next — two LEDs and two 220 Ω resistors (a few cents)

5. **Make the firmware visible.** Put an LED in series with a 220 Ω
   resistor from pin D7 to GND, and another from D6 to GND. These are
   standing in for one motor channel.
   - Send `F`: one LED lights, the other stays dark.
   - Send `B`: they swap. **That is the H-bridge direction table from
     section 4, in front of you.**
   - Send `S`: both dark.
6. **See PWM.** Move an LED to D9 (ENA) and send `F60`, `F150`, `F255`. The
   brightness changes. That is duty cycle, and it is exactly what the motor
   will feel.

   The resistor is needed here and not elsewhere: an LED has almost no
   resistance of its own and would draw far more than 20 mA straight off
   the pin. The 220 Ω limits it to a safe ~15 mA. This is Ohm's law doing
   a real job.

### Then — the real hardware, in this order

7. One motor on the bench, not on the car. Battery, L298N, one motor. Check
   it spins both ways.
8. Measure stall current while you are there ([the parts list](bom.md)). You need
   this number.
9. Solder wires and capacitors to all four motors. Assemble the chassis.
10. All four motors, wheels **off the ground**, running the full test plan
    in the [README](../README.md).

Do not skip to 10. Every step above catches a specific class of fault while
it is still cheap and obvious.

---

## 10. Rules that will save you hardware

1. **Disconnect the battery before changing any wiring.** Every time.
2. **Check polarity twice.** Reversed power is the most common way to kill
   a board, and it is instant and permanent.
3. **Never connect a motor directly to an Arduino pin.** Section 3.
4. **Never wire two power sources to the same rail** — for example, the
   Arduino's 5 V pin and the L298N's 5 V output. They will fight.
5. **Wheels off the ground** until you trust the code.
6. **If something gets hot enough to be uncomfortable to touch,
   disconnect it and find out why** before continuing.
7. **Smell matters.** Hot plastic or sharp burning means power off, now.

None of this is fragile — these parts are cheap and designed for learning.
The rules above cover essentially everything that actually breaks them.

---

## Glossary

| Term | Meaning |
|------|---------|
| **Back-EMF** | Voltage a spinning motor generates against its supply. Limits current. |
| **Baud rate** | Agreed bits-per-second for a serial link. Must match on both ends. |
| **Brownout** | Supply voltage dipping low enough to reset the chip. |
| **Deadband** | PWM range too low to actually move the motor. |
| **Duty cycle** | Fraction of time a PWM signal is HIGH. Sets speed. |
| **Flyback diode** | Safety path for a motor's switch-off voltage spike. Built into the L298N. |
| **Ground (GND)** | The shared 0 V reference and the return path for current. |
| **H-bridge** | Four switches that let you reverse a motor electronically. |
| **Logic level** | The voltage that counts as a 1. 5 V on the Uno, 3.3 V on the ESP32. |
| **PWM** | Switching a pin on and off fast to approximate a middle voltage. |
| **Shoot-through** | Both switches in one H-bridge leg on at once. A dead short. |
| **Stall current** | Current drawn when a powered motor cannot turn. The worst case. |
| **TX / RX** | Transmit / receive. Always cross them between two devices. |
