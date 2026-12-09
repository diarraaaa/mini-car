# Phase 1 Architecture

Status: draft. Stage 1 firmware exists; the ESP32-CAM link and the laptop side are not built yet.

![System architecture](architecture.png)

## 1. Goals

- Differential drive: two independent DC motors. Forward, backward, pivot left and right, stop.
- Control from a laptop (Python + OpenCV) through an ESP32-CAM that streams video and relays commands.
- Safe by default: the car stops whenever it stops hearing valid commands.

## 2. Components

| Part | Role | Notes |
|------|------|-------|
| Arduino Uno | Motor controller | Parses commands, sets motor speed and direction, runs watchdog |
| L298N | Dual H-bridge | Drives both motors from PWM and direction pins |
| 2 x DC gear motors + caster | Drive | 2WD chassis, not yet assembled |
| ESP32-CAM + OV2640 | Camera and Wi-Fi bridge | Streams video; forwards commands to Arduino over UART |
| Laptop | Vision and decisions | Python + OpenCV; sends one command at a time |
| Battery pack | Motor power | Voltage TBD; must stay at or below 12 V for the L298N |
| 5 V buck converter | ESP32-CAM supply | Planned; the ESP32-CAM needs a clean 5 V with high peak current |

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
| `F[speed]` | Forward | both forward |
| `B[speed]` | Backward | both reverse |
| `L[speed]` | Pivot left | left reverse, right forward |
| `R[speed]` | Pivot right | left forward, right reverse |
| `S` | Stop | both off |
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
| D9 | L298N ENA | Left speed (PWM) |
| D7 | L298N IN1 | Left direction |
| D6 | L298N IN2 | Left direction |
| D10 | L298N ENB | Right speed (PWM) |
| D5 | L298N IN3 | Right direction |
| D4 | L298N IN4 | Right direction |
| D2 / D3 | ESP32-CAM link (planned) | SoftwareSerial RX / TX, if used |

Pins D2 and D3 are reserved for the link. They must not be used for motors. This document does not yet fix the level-shifter or divider for the Uno's RX line; see section 6.

## 6. Power and wiring

- **Battery** feeds the L298N `+12V` (6-12 V). The L298N's ENA and ENB jumpers are removed so the Uno controls speed.
- **Common ground** between battery, L298N, Uno and ESP32-CAM. Required.
- **Uno** powered from USB during bench tests. When running from the battery, decide between the L298N 5 V output and a separate regulator; do not connect both.
- **ESP32-CAM** powered from a dedicated 5 V buck converter, not from the Uno's 5 V pin. The camera and Wi-Fi draw bursts of several hundred mA.
- **Logic levels:** the ESP32 outputs 3.3 V. Use a level shifter or a resistor divider on the Uno's RX line. Do not flash the ESP32 while the Uno is wired to the link pins.

## 7. Safety

- Default state is stop. The firmware stops on boot, on invalid input, on line overflow, and when the watchdog expires.
- The watchdog is the main protection against link loss. Keep the timeout short. Measure the distance the car travels after a link drop at your test speed and tune `COMMAND_TIMEOUT_MS` from that.
- Keep a physical power switch on the battery.
- Test with the wheels off the ground before any driving tests.
- Manual override (Stage 2) must always be able to send `S`, and it takes priority over autonomous commands.

## 8. Testing

Each layer is tested alone before connecting the next:

1. Motors: `T` self-test over USB serial. See README.
2. Watchdog: send `F`, then stop sending. The car must stop within about 0.5 s.
3. Link: send commands from the ESP32-CAM to the Arduino with the laptop out of the loop. Check that a dropped Wi-Fi connection stops the car.
4. Video: check the stream latency and frame rate from the laptop.
5. Closed loop: laptop decides commands; test at low speed on a clear floor.

## 9. Open questions

- Battery voltage and pack type.
- Whether to keep the Uno for Stage 3 or move to a board with more serial ports.
- Link baud rate and pins (section 4).
- Whether the Arduino or the laptop enforces the minimum time between commands.
