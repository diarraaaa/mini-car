# Phase 1 Architecture

Status: draft. Stage 1 firmware exists; the ESP32-CAM link, the rangefinder
and the laptop side are not built yet.

The car is a **4WD skid-steer** on the kit chassis: four TT gear motors,
four wheels, no caster.

![System architecture](architecture.png)

The diagram above still shows the 2WD layout and one camera. The parts and
data flow are unchanged; only the number of motors and the added
rangefinder differ. For the current physical layout, open the interactive
3D view in [the 3D model](3d/electronics.html).

## 1. Goals

- Skid steer on four driven wheels. The two left wheels act as one side, the
  two right wheels as the other, so it still controls like a differential
  drive: forward, backward, turn left and right, stop.
- Control from a laptop (Python + OpenCV) through an ESP32-CAM that streams video and relays commands.
- Safe by default: the car stops whenever it stops hearing valid commands.

## 2. Components

| Part | Role | Notes |
|------|------|-------|
| Arduino Uno | Motor controller | Parses commands, sets motor speed and direction, runs watchdog |
| L298N | Dual H-bridge | Two channels, one per side; see section 2.1 |
| 4 x TT gear motors | Drive | 4WD kit chassis, not yet assembled |
| 4 x wheels, 65 mm | Drive | ~180 mm track, ~120 mm wheelbase |
| ESP32-CAM + OV2640 | Camera and Wi-Fi bridge | Streams video; forwards commands to Arduino over UART |
| HC-SR04 | Ultrasonic rangefinder | Front bumper; distance to the obstacle ahead |
| Laptop | Vision and decisions | Python + OpenCV; sends one command at a time |
| Battery pack, 4 x AA | Motor power | Under the deck; must stay at or below 12 V for the L298N |
| 5 V buck converter | ESP32-CAM supply | Planned; the ESP32-CAM needs a clean 5 V with high peak current |

### 2.1 Four motors on a two-channel driver

The L298N has two channels, and this car has four motors. Wire the two
left motors in parallel to OUT1/OUT2, and the two right motors in parallel
to OUT3/OUT4. The firmware does not change: each channel still drives one
side of the car.

The catch is current. Parallel motors draw the sum of their currents, and
a stalled TT motor can pull well over 1 A. The L298N is rated about 2 A per
channel and drops roughly 2 V across its bridge, so it runs hot. Three
things to do about it:

- Keep the heatsink on, and give it air.
- Measure the stall current of one motor before trusting the pair.
- If it overheats or the car is weak, use two L298N boards, one per axle,
  or move to a MOSFET driver such as the TB6612FNG or a BTS7960.

Both motors on a side must turn the same way. If one runs backwards,
swap that motor's two wires rather than changing the code.

### 2.2 Why the ultrasonic sensor as well as the camera

The camera tells the car *what* is ahead, but judging distance from one
camera is unreliable. The HC-SR04 gives a direct distance in centimetres,
cheaply and fast. Use it as the last line of defence: the Arduino can stop
on its own when something is closer than a set distance, without waiting
for the laptop. That keeps the emergency stop local and quick.

## 3. Data flow

1. ESP32-CAM streams camera frames to the laptop over Wi-Fi.
2. The laptop decides the next move from the frames.
3. The laptop sends one command (`F`, `B`, `L`, `R`, `S`) to the ESP32-CAM over Wi-Fi.
4. The ESP32-CAM writes the command to the Arduino over UART.
5. The Arduino drives the L298N, which drives the motors.

The laptop must resend the current command about every 100 ms while moving. If it stops, the Arduino stops the car after `COMMAND_TIMEOUT_MS` (500 ms in the current firmware).

## 4. Command protocol

Text, one command per line, newline-terminated. Matches the firmware in `firmware/motor_control/motor_control.ino`.

| Command | Meaning | Motors |
|---------|---------|--------|
| `F[speed]` | Forward | both sides forward |
| `B[speed]` | Backward | both sides reverse |
| `L[speed]` | Pivot left | left side reverse, right side forward |
| `R[speed]` | Pivot right | left side forward, right side reverse |
| `S` | Stop | both sides off |
| `T` | Self-test (bench only) | runs F, B, L, R with stops |

- `speed` is optional, 0-255. Default 150.
- Unknown or malformed input stops the car.
- Maximum line length is 15 characters.

Open decision: the link between ESP32-CAM and Arduino. The firmware currently reads USB serial at 115200 baud. The UART link is not built yet, so it can still change. Two points to settle:

- **Baud rate.** `SoftwareSerial` on the Uno is unreliable above about 9600 baud, so the link probably needs 9600. The firmware would then take the link baud as a constant.
- **Pins.** On the Uno, the hardware UART (D0/D1) shares the USB connection, so the ESP32 cannot use it while the Uno is connected to a PC. Options: use `SoftwareSerial` on D2/D3 at 9600, or move to a board with a second hardware UART for Stage 3.

## 5. Pin map (Arduino Uno)

| Pin | Connected to | Function |
|-----|--------------|----------|
| D9 | L298N ENA | Left side speed (PWM) |
| D7 | L298N IN1 | Left side direction |
| D6 | L298N IN2 | Left side direction |
| D10 | L298N ENB | Right side speed (PWM) |
| D5 | L298N IN3 | Right side direction |
| D4 | L298N IN4 | Right side direction |
| D2 / D3 | ESP32-CAM link (planned) | SoftwareSerial RX / TX, if used |
| D11 | HC-SR04 TRIG (planned) | 10 us pulse to start a ping |
| D12 | HC-SR04 ECHO (planned) | Pulse width gives the distance |

Pins D2 and D3 are reserved for the ESP32 link, and D11/D12 for the
rangefinder. None of them may be used for motors. This document does not
yet fix the level-shifter or divider for the Uno's RX line; see section 6.

The HC-SR04 ECHO pin outputs 5 V, so it connects straight to the Uno with
no level shifting. That is only true for the Uno; a 3.3 V board would need
a divider on ECHO.

Free after this: D8, D13 and A0-A5. The firmware does not use any of them yet.

## 6. Power and wiring

- **Battery** feeds the L298N `+12V` (6-12 V). The L298N's ENA and ENB jumpers are removed so the Uno controls speed. The 4 x AA holder is slung under the deck, which keeps the top free and the mass low.
- **Four motors, two channels:** left pair in parallel on OUT1/OUT2, right pair on OUT3/OUT4. See section 2.1 for the current limits.
- **Common ground** between battery, L298N, Uno and ESP32-CAM. Required.
- **Uno** powered from USB during bench tests. When running from the battery, decide between the L298N 5 V output and a separate regulator; do not connect both.
- **ESP32-CAM** powered from a dedicated 5 V buck converter, not from the Uno's 5 V pin. The camera and Wi-Fi draw bursts of several hundred mA.
- **Logic levels:** the divider goes on the **Uno TX -> ESP32 RX** line (5 V down to 3.3 V), not the other way. The ESP32's 3.3 V output clears the Uno's 3.0 V input threshold, so that direction connects directly, with little margin. See [the parts list](bom.md) for the resistor values and the alternative level-converter module. Do not flash the ESP32 while the Uno is wired to the link pins.
- **Motor noise:** solder a 0.1 uF ceramic capacitor across each motor's terminals. Brush noise is a common cause of random Arduino resets and ESP32 brownouts, and it is far easier to fit before assembly than after.

## 7. Safety

- Default state is stop. The firmware stops on boot, on invalid input, on line overflow, and when the watchdog expires.
- The watchdog is the main protection against link loss. Keep the timeout short. Measure the distance the car travels after a link drop at your test speed and tune `COMMAND_TIMEOUT_MS` from that.
- Keep a physical power switch on the battery.
- Test with the wheels off the ground before any driving tests.
- Manual override (Stage 2) must always be able to send `S`, and it takes priority over autonomous commands.
- **Local emergency stop (planned):** once the HC-SR04 is wired, the Arduino refuses forward motion below a set distance, whatever the laptop sends. This runs on the Arduino so it keeps working if Wi-Fi drops.
- Skid steer scrubs the tyres when turning. Four driven wheels turn more slowly than two and draw more current doing it; expect turns to need more speed than on a 2WD car.

## 8. Testing

Each layer is tested alone before connecting the next:

1. One motor at a time, before anything is in parallel. Confirm each of the four turns the right way.
2. Both motors of one side in parallel on one channel. Measure the current; compare with one motor alone.
3. Motors: `T` self-test over USB serial. See README.
4. Watchdog: send `F`, then stop sending. The car must stop within about 0.5 s.
5. Rangefinder alone: print the distance over serial, check it against a tape measure at 10, 50 and 200 cm.
6. Link: send commands from the ESP32-CAM to the Arduino with the laptop out of the loop. Check that a dropped Wi-Fi connection stops the car.
7. Video: check the stream latency and frame rate from the laptop.
8. Closed loop: laptop decides commands; test at low speed on a clear floor.

## 9. Open questions

- Battery voltage and pack type. Four AA cells give 6 V, which is low for four motors under load; six cells or a 2S Li-ion pack may be needed.
- Whether one L298N can carry four motors, or whether to use two (section 2.1).
- Whether to keep the Uno for Stage 3 or move to a board with more serial ports.
- Link baud rate and pins (section 4).
- Whether the Arduino or the laptop enforces the minimum time between commands.
- The stop distance for the rangefinder, and whether it also slows the car before stopping.
