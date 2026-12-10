# Autonomous 2WD Mini-Car

Differential-drive car: two independent motors. Going straight = both wheels same speed. Turning = wheels at different speeds or opposite directions.

Build in stages. Don't start Stage 3 until Stage 1 drives reliably.

![System architecture](docs/architecture.png)

Data flow: laptop (Python + OpenCV) -> Wi-Fi -> ESP32-CAM -> UART -> Arduino Uno -> L298N -> motors.

Full architecture notes: [docs/architecture.md](docs/architecture.md).

Interactive 3D layout of the electronics (approximate, stylized): open [docs/3d/electronics.html](docs/3d/electronics.html) in a browser. It loads three.js from a CDN, so it needs internet.

---

## Stage 1 - Basic mobility

### Concepts

- **L298N** is a motor driver: it switches motor power using the Arduino's logic signals. Each motor needs 3 pins: two direction pins (IN1/IN2 for left, IN3/IN4 for right) and one PWM "enable" pin (ENA/ENB) that sets speed.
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
| D9          | ENA       | left speed (PWM)         |
| D7          | IN1       | left direction           |
| D6          | IN2       | left direction           |
| D10         | ENB       | right speed (PWM)        |
| D5          | IN3       | right direction          |
| D4          | IN4       | right direction          |
| GND         | GND       | common ground (required) |

Power:

- Battery `+` -> L298N `+12V` (or `VS`). Battery `-` -> L298N `GND`.
- **Remove the ENA and ENB jumpers** on the L298N. Those jumpers hard-wire full speed; you need the Arduino to control them.
- Motors -> OUT1/OUT2 (left) and OUT3/OUT4 (right).
- Power the Uno from USB while testing. Don't connect the Uno's 5V pin to the L298N 5V output at the same time.
- Keep the battery voltage at or below 12 V. Use 6-9 V for first tests if your motors are small.
- Connect a common ground between the Uno, L298N and battery.

### Test plan

1. **Power off**, check every wire against the table. Check battery polarity twice.
2. Upload `firmware/motor_control/motor_control.ino`.
   - Arduino IDE: open the `.ino`, select **Arduino Uno** and the COM port, click Upload.
3. Open the Serial Monitor at **115200 baud**, line ending **Newline**.
4. Test one motor at a time first. Wheels off the ground helps.
   - Send `F`. Both wheels should turn forward. If one goes backward, flip `LEFT_INVERT` or `RIGHT_INVERT` in the code, or swap that motor's two wires.
   - Send `S`. Both should stop.
5. Send `B`, `L`, `R`. Check directions:
   - `L` should turn the car left (right wheel forward, left wheel back).
   - `R` should turn right.
6. Send `T` for the automatic self-test (each move for 1 s).
7. Test the watchdog: send `F`, then stop typing. The car should stop after about 0.5 s and print `Timeout: stopped`.
8. Test the deadband: if a wheel doesn't start at low speed, raise `MIN_PWM`. Try `F80`, `F120`, `F200`.

### Troubleshooting

| Symptom                            | Likely cause                                         |
|------------------------------------|------------------------------------------------------|
| Motors never turn                  | ENA/ENB jumpers still on, or no battery power, or no common ground |
| One motor always full speed        | ENA/ENB jumper still installed                       |
| Car turns the wrong way            | Swap motor wires, or flip `LEFT_INVERT`/`RIGHT_INVERT` |
| Arduino resets when motors start   | Battery too weak or shared supply sagging; use separate supply or bigger battery |
| Wheel hums but doesn't turn        | Raise `MIN_PWM`                                       |
| Serial Monitor shows garbage       | Wrong baud rate                                      |

---

## Stage 2 - Voice control (planned)

Idea: voice -> text -> one of F/B/L/R/S -> serial to Arduino. Options: an offline recognizer on the laptop, or a small keyword model (ML). Manual override must always beat voice.

## Stage 3 - Vision and autonomous navigation (planned)

Rough path:

1. ESP32-CAM streams video over Wi-Fi.
2. Laptop (Python + OpenCV) reads the stream and finds the path, for example by color or edge detection of a lane.
3. Laptop sends `F`, `L`, `R` or `S` every ~100 ms. Silence = Arduino stops.
4. ML step: collect (image, command) pairs while you drive manually, then train a small CNN to predict the command. This is called behavioral cloning and is a good first ML project for this car.

Level shifting: the ESP32 uses 3.3 V logic. The Uno's RX reads 3.3 V unreliably, so add a level shifter or a resistor divider on that line. Don't flash the ESP32 while the Uno is wired to its UART pins.
