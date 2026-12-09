// Running light on eight LEDs through a 74HC4094 shift register.
const byte PIN_DATA = 11;   // DATA
const byte PIN_LATCH = 10;  // STR
const byte PIN_CLOCK = 13;  // CP

void setup() {
  pinMode(PIN_DATA, OUTPUT);
  pinMode(PIN_LATCH, OUTPUT);
  pinMode(PIN_CLOCK, OUTPUT);
}

void loop() {
  for (byte i = 0; i < 8; i++) {
    digitalWrite(PIN_LATCH, LOW);
    shiftOut(PIN_DATA, PIN_CLOCK, MSBFIRST, 1 << i);
    digitalWrite(PIN_LATCH, HIGH);  // copy the shift register to the outputs
    delay(200);
  }
}
