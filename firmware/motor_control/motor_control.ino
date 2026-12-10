/*
  Stage 1 - Basic mobility
  Arduino Uno + L298N + two DC gear motors (differential drive).

  Serial commands (115200 baud, one per line, newline-terminated):
    F[speed]   forward         B[speed]   backward
    L[speed]   pivot left      R[speed]   pivot right
    S          stop
    T          self-test (runs each move for 1 s, then stops)

  speed is optional, 0-255, default DEFAULT_SPEED.

  Safety:
    - Any unknown or malformed command stops the car.
    - If no valid command arrives for COMMAND_TIMEOUT_MS, the car stops.
      The laptop/ESP32 must keep resending F/B/L/R while driving.
    - Motors are stopped on boot.
*/

// ---------- Pin map: Arduino Uno -> L298N ----------
const uint8_t ENA = 9;    // PWM: left motor speed   (remove ENA jumper)
const uint8_t IN1 = 7;    // left motor direction A
const uint8_t IN2 = 6;    // left motor direction B
const uint8_t ENB = 10;   // PWM: right motor speed  (remove ENB jumper)
const uint8_t IN3 = 5;    // right motor direction A
const uint8_t IN4 = 4;    // right motor direction B

// ---------- Tunables ----------
const uint8_t DEFAULT_SPEED = 150;
const uint8_t MIN_PWM = 70;                  // below this, the motor may not turn (deadband)
const unsigned long COMMAND_TIMEOUT_MS = 500;
const bool LEFT_INVERT = false;              // set true if left wheel spins the wrong way
const bool RIGHT_INVERT = false;             // set true if right wheel spins the wrong way

unsigned long lastCommandMs = 0;
bool moving = false;

char lineBuf[16];
uint8_t lineLen = 0;

// Drive one motor. speed: -255..255 (negative = reverse, 0 = off).
void setMotor(uint8_t en, uint8_t inA, uint8_t inB, bool invert, int speed) {
  if (invert) speed = -speed;
  if (speed == 0) {
    digitalWrite(inA, LOW);
    digitalWrite(inB, LOW);
    analogWrite(en, 0);
    return;
  }
  digitalWrite(inA, speed > 0 ? HIGH : LOW);
  digitalWrite(inB, speed > 0 ? LOW : HIGH);
  analogWrite(en, constrain(abs(speed), MIN_PWM, 255));
}

// Set both wheels. Positive = forward, negative = backward.
void drive(int left, int right) {
  setMotor(ENA, IN1, IN2, LEFT_INVERT, left);
  setMotor(ENB, IN3, IN4, RIGHT_INVERT, right);
  moving = (left != 0 || right != 0);
}

void stopCar() {
  drive(0, 0);
}

// Run one command. Returns false if the command is not recognised.
bool runCommand(char cmd, int speed) {
  switch (cmd) {
    case 'F': drive(speed, speed);   break;   // both forward
    case 'B': drive(-speed, -speed); break;   // both backward
    case 'L': drive(-speed, speed);  break;   // left wheels back, right forward = pivot left
    case 'R': drive(speed, -speed);  break;   // right wheels back, left forward = pivot right
    case 'S': stopCar();             break;
    default:  return false;
  }
  return true;
}

// Parse one complete line such as "F", "F200", "L120", "S".
void handleLine(const char* line) {
  if (line[0] == '\0') return;

  char cmd = toupper(line[0]);
  int speed = DEFAULT_SPEED;
  if (line[1] != '\0') speed = atoi(line + 1);
  speed = constrain(speed, 0, 255);

  if (cmd == 'T') {
    selfTest();
    return;
  }

  if (runCommand(cmd, speed)) {
    lastCommandMs = millis();
  } else {
    stopCar();                 // invalid command -> fail safe
    Serial.print("Rejected '");
    Serial.print(cmd);
    Serial.println("': stopped");
  }
}

// Stage 1 test: each move for 1 second, then stop.
void selfTest() {
  const char seq[] = {'F', 'S', 'B', 'S', 'L', 'S', 'R', 'S'};
  for (uint8_t i = 0; i < sizeof(seq); i++) {
    runCommand(seq[i], DEFAULT_SPEED);
    Serial.print("Test: ");
    Serial.println((char)seq[i]);
    delay(seq[i] == 'S' ? 300 : 1000);
  }
  stopCar();
  lastCommandMs = millis();
}

void setup() {
  pinMode(ENA, OUTPUT);
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(ENB, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);
  stopCar();

  Serial.begin(115200);
  Serial.println("Mini-car ready. Send F/B/L/R/S or T.");
}

void loop() {
  // 1. Read serial input line by line.
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') {
      lineBuf[lineLen] = '\0';
      handleLine(lineBuf);
      lineLen = 0;
    } else if (lineLen < sizeof(lineBuf) - 1) {
      lineBuf[lineLen++] = c;
    } else {
      lineLen = 0;             // line too long -> discard it
      stopCar();
      Serial.println("Line too long: stopped");
    }
  }

  // 2. Watchdog: stop if commands stop arriving.
  if (moving && millis() - lastCommandMs > COMMAND_TIMEOUT_MS) {
    stopCar();
    Serial.println("Timeout: stopped");
  }
}
