# Autonomous 4WD Mini-Car

Skid-steer car on four driven wheels. The two left wheels are wired as one
side and the two right wheels as the other, so it still steers like a
differential drive: straight = both sides at the same speed, turn = sides
at different speeds or opposite directions.

Build in stages. Don't start Stage 3 until Stage 1 drives reliably.

![System architecture](docs/architecture.png)

Data flow: laptop (Python + OpenCV) -> Wi-Fi -> ESP32-CAM -> UART -> Arduino Uno -> L298N -> motors.

Full architecture notes: [docs/architecture.md](docs/architecture.md).

<!-- site:skip-start -->
### 📚 Learn it as a course

**→ https://diarraaaa.github.io/mini-car/**

All the written material is also a small website: chapters in order, a
progress tracker, the wiring diagram and the 3D model built in. It also
works offline — open [site/index.html](site/index.html) by double-clicking,
no server needed. See [site/README.md](site/README.md) to rebuild and
republish it after editing any doc.

---
<!-- site:skip-end -->

**New to electronics? Start here:**
[docs/electronics-101.md](docs/electronics-101.md). It explains the
concepts behind Stage 1 — voltage and current, ground, why a motor needs a
driver, the H-bridge, PWM — and ends with exercises you can do today with
nothing but an Arduino and a USB cable.

Then [docs/reading-diagrams.md](docs/reading-diagrams.md) for how to read
pinouts, wiring diagrams, schematics and datasheets, and which of those
actually matter for this project.

**Stage 1 wiring diagram:**

![Stage 1 wiring](docs/wiring-stage1.svg)

What to buy, stage by stage: [docs/bom.md](docs/bom.md). Short version —
Stage 1 needs no breadboard and no resistors, but it does need a soldering
iron, because the motors ship with bare tabs.

**Interactive 3D layout:** open [docs/3d/electronics.html](docs/3d/electronics.html)
in a browser. Drag to turn, scroll to zoom, and use the checkboxes to show
or hide each part. Dimensions come from the published board sizes, so treat
them as close but not exact; the parts are built from primitives, not real
CAD models. It loads three.js from a CDN, so it needs internet.

---

## Stage 1 - Basic mobility

### Concepts

- **L298N** is a motor driver: it switches motor power using the Arduino's logic signals. Each *channel* needs 3 pins: two direction pins (IN1/IN2 for left, IN3/IN4 for right) and one PWM "enable" pin (ENA/ENB) that sets speed.
- **Two channels, four motors.** The driver has two channels, so each one carries a whole side: the two left motors in parallel, and the two right motors in parallel. Watch the current — see [docs/architecture.md](docs/architecture.md) section 2.1.
- **Direction table** for one motor:

  | IN_A | IN_B | Result        |
  |------|------|---------------|
  | HIGH | LOW  | forward       |
  | LOW  | HIGH | reverse       |
  | LOW  | LOW  | off (coast)   |

- **PWM** (`analogWrite`) rapidly switches power on and off. The duty cycle sets average speed: 0-255.
- **Deadband**: below some PWM value the motor hums but does not turn. `MIN_PWM` handles this.
- **Watchdog**: if commands stop arriving, the car stops. This is the core safety rule: the default state is always stop.

### Wiring (Arduino Uno -> L298N)

| Arduino pin | L298N pin | Function                 |
|-------------|-----------|--------------------------|
| D9          | ENA       | left side speed (PWM)    |
| D7          | IN1       | left side direction      |
| D6          | IN2       | left side direction      |
| D10         | ENB       | right side speed (PWM)   |
| D5          | IN3       | right side direction     |
| D4          | IN4       | right side direction     |
| GND         | GND       | common ground (required) |

Power:

- Battery `+` -> L298N `+12V` (or `VS`). Battery `-` -> L298N `GND`.
- **Remove the ENA and ENB jumpers** on the L298N. Those jumpers hard-wire full speed; you need the Arduino to control them.
- Motors: front-left **and** rear-left both to OUT1/OUT2; front-right **and** rear-right both to OUT3/OUT4. Each pair must turn the same way — if one is backwards, swap that motor's two wires.
- Power the Uno from USB while testing. Don't connect the Uno's 5V pin to the L298N 5V output at the same time.
- Keep the battery voltage at or below 12 V. Use 6-9 V for first tests if your motors are small.
- Connect a common ground between the Uno, L298N and battery.

### Test plan

1. **Power off**, check every wire against the table. Check battery polarity twice.
2. Upload `firmware/motor_control/motor_control.ino`.
   - Arduino IDE: open the `.ino`, select **Arduino Uno** and the COM port, click Upload.
3. Open the Serial Monitor at **115200 baud**, line ending **Newline**.
4. Test one motor at a time first, before wiring any pair in parallel. Wheels off the ground.
   - Send `F`. The motor should turn forward. If it goes backward, swap that motor's two wires.
   - Repeat for all four. Only then wire each side's pair in parallel.
5. With all four wired, send `F`. All four wheels should turn forward. If a whole side is backwards, flip `LEFT_INVERT` or `RIGHT_INVERT` in the code.
6. Send `B`, `L`, `R`. Check directions:
   - `L` should turn the car left (right side forward, left side back).
   - `R` should turn right.
7. Send `T` for the automatic self-test (each move for 1 s).
8. Test the watchdog: send `F`, then stop typing. The car should stop after about 0.5 s and print `Timeout: stopped`.
9. Test the deadband: if a wheel doesn't start at low speed, raise `MIN_PWM`. Try `F80`, `F120`, `F200`.

### Troubleshooting

| Symptom                            | Likely cause                                         |
|------------------------------------|------------------------------------------------------|
| Motors never turn                  | ENA/ENB jumpers still on, or no battery power, or no common ground |
| One motor always full speed        | ENA/ENB jumper still installed                       |
| Car turns the wrong way            | Swap motor wires, or flip `LEFT_INVERT`/`RIGHT_INVERT` |
| Arduino resets when motors start   | Battery too weak or shared supply sagging; use separate supply or bigger battery |
| Wheel hums but doesn't turn        | Raise `MIN_PWM`                                       |
| Serial Monitor shows garbage       | Wrong baud rate                                      |
| Two wheels on one side fight each other | They are wired in opposite directions; swap one motor's wires |
| L298N gets very hot                | Four motors on two channels; see architecture 2.1     |
| Car is weak or crawls              | 4 x AA (6 V) is low for four motors; try a bigger pack |

---

## Stage 2 - Voice control (planned)

Idea: voice -> text -> one of F/B/L/R/S -> serial to Arduino. Options: an offline recognizer on the laptop, or a small keyword model (ML). Manual override must always beat voice.

## Stage 3 - Vision and autonomous navigation (planned)

Rough path:

1. ESP32-CAM streams video over Wi-Fi. It sits at the front on a mast, tilted about 20 degrees down so it sees the road ahead.
2. Laptop (Python + OpenCV) reads the stream and finds the path, for example by color or edge detection of a lane.
3. Laptop sends `F`, `L`, `R` or `S` every ~100 ms. Silence = Arduino stops.
4. ML step: collect (image, command) pairs while you drive manually, then train a small CNN to predict the command. This is called behavioral cloning and is a good first ML project for this car.

### Obstacle sensing (HC-SR04)

An ultrasonic rangefinder on the front bumper gives a direct distance in
centimetres, which one camera cannot do reliably. Plan: `TRIG` on D11,
`ECHO` on D12. Its `ECHO` output is 5 V, so it connects straight to the Uno
with no level shifting.

The point of it is a *local* emergency stop: the Arduino refuses forward
motion when something is too close, without waiting for the laptop. That
keeps the stop working even if Wi-Fi drops. Neither the wiring nor the
firmware for this exists yet.

Level shifting: the ESP32 uses 3.3 V logic. The Uno's RX reads 3.3 V unreliably, so add a level shifter or a resistor divider on that line. Don't flash the ESP32 while the Uno is wired to its UART pins.
