# Reading electronics diagrams

Short answer to "do I need to learn this?": **yes, but not all of it, and
not all at once.** There are four different things people call "the
diagram", they are not equally important, and you can finish Stages 1 and 2
knowing only the first two.

Here they are in the order they will pay off for you.

---

## 1. Pinout diagrams — learn these today

A photo or drawing of a board with every pin labelled. Not a circuit
diagram at all; just a map of which hole is which.

You cannot wire anything without these, and there is nothing to learn
beyond "find the pin, read the label". Fifteen minutes with the board in
your hand.

The ones you need:

- **Arduino Uno:** the pins are printed on the board itself. The `~` next
  to 3, 5, 6, 9, 10 and 11 marks PWM.
- **L298N:** the pin names are silkscreened next to each header.
- **ESP32-CAM:** this one you *must* look up, because the pins are **not
  fully labelled on the board** and several are shared with the camera and
  the SD card. Getting this wrong is the usual way people brick an evening.

**Gotcha:** clone boards sometimes differ from the diagram you found
online. If something behaves strangely, check your physical board, not the
picture.

---

## 2. Wiring diagrams — what you will actually use

A picture of the real components with coloured lines between them. The one
in this repo is exactly this:

![Stage 1 wiring](wiring-stage1.svg)

Good for: building the thing. You can hold it next to the bench and follow
it wire by wire.

Bad for: anything complicated. Lines cross, components hide each other, and
you cannot see the *logic* of the circuit — only its plumbing. The
"Fritzing" breadboard pictures you see in tutorials are this style, and
they fall apart past about twenty connections.

### The conventions in that diagram, which are standard

| Convention | Meaning |
|------------|---------|
| **Thick line** | Carries real current — battery, motors |
| **Thin line** | Signal, almost no current |
| **Red** | Positive supply |
| **Black** | Ground / return |
| **Filled dot at a crossing** | The wires are **joined** |
| **No dot at a crossing** | They just pass over each other, **not joined** |

That dot convention is the single most important one on this page. Miss it
and you will read a circuit backwards.

---

## 3. Schematics — worth a focused hour, eventually

A **schematic** throws away physical layout entirely and draws the circuit
as symbols. It looks less friendly and is far more useful, because it shows
what the circuit *does* rather than where the wires sit.

You do not need to draw them. You do need to read them, because:

- Every datasheet and every module's official documentation uses them.
- Tutorials past beginner level assume them.
- When you want to know what the ENA jumper is really connected to, the
  module schematic is the only honest answer.

### The symbols you will meet in this project

```
   Resistor            Capacitor         Polarised cap       Diode
   ──/\/\/\──          ──┤├──            ──┤(──              ──▷|──
                                           +                  (current flows
                                                               with the arrow)

   LED                 Battery            Motor              Switch
   ──▷|──              ──┤├─┤├──          ──(M)──            ──o/ o──
     ↗↗                  + -
```

Ground is drawn as a descending stack of lines, and it is the one symbol
that really changes how a schematic reads:

```
      │
      ⏚     or     ═══
                    ═
```

### Three conventions that confuse everyone at first

**1. Positive at the top, ground at the bottom.** Current is drawn flowing
down the page. Signals flow left to right. Once you expect this, schematics
get much easier to skim.

**2. Ground symbols are all the same net.** A schematic may have twenty
ground symbols scattered around with no wires between them. They are *all
connected*. Drawing every ground wire would make the page unreadable, so
the symbol means "this joins the common ground".

This is the same idea as the common ground in
[electronics-101.md](electronics-101.md) section 2 — the diagram convention
exists because the electrical reality is one shared net.

**3. Net labels replace wires.** A wire ending in a name like `TRIG` or
`+5V`, going nowhere, is not a mistake. Every wire with that same name is
connected. Beginners hunt for the missing line; there isn't one.

If you are a programmer: ground symbols and net labels are the same idea as
a global variable. The name *is* the connection.

---

## 4. Datasheets — learn to skim, never to read

The manufacturer's full document for a part. Often 40 pages. You will never
read one end to end, and you are not supposed to.

Learn to jump to two sections:

- **Absolute Maximum Ratings** — the numbers that destroy the part. This is
  where "40 mA per pin" comes from.
- **Electrical Characteristics** — the numbers that make it work. Logic
  thresholds, voltage drops, current limits.

That is the whole skill. Everything else in a datasheet is reference
material for when you have a specific question.

---

## What to do, concretely

**Now, before you buy anything:**

1. Look at the wiring diagram above and find every connection from the
   README table in it. Check them off one by one. They do agree — I checked
   the diagram against both the table and the firmware's pin constants —
   so this is practice at reading, not a hunt for errors. But if you *do*
   find a mismatch, trust the firmware and tell me.
2. Find the `~` symbols on an Arduino Uno pinout and confirm D9 and D10
   have them, and D4 to D7 do not. Now you know why the firmware chose
   those pins.

**When you have the L298N in hand:**

3. Search for "L298N module schematic". Find the ENA pin on it, and trace
   what the jumper cap connects it to. You will see it tied to +5 V. That
   is the whole "remove the jumpers" instruction, explained by a diagram
   rather than asserted by me.

**Before Stage 3:**

4. Read the ESP32-CAM pinout properly, and note which pins the camera
   already uses. There are fewer free pins than the board suggests.

**Skip for now:** drawing your own schematics, KiCad, PCB layout. Real
skills, wrong time. The moment they become worth learning is when you want
a custom board instead of modules and jumper wires — which is a long way
past this project.
