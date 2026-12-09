// Two push buttons are the inputs A and B, three LEDs are the gate outputs.
const byte PIN_A = 2;
const byte PIN_B = 3;
const byte PIN_AND = 8;
const byte PIN_OR = 9;
const byte PIN_XOR = 10;

void setup() {
  pinMode(PIN_A, INPUT_PULLUP);
  pinMode(PIN_B, INPUT_PULLUP);
  pinMode(PIN_AND, OUTPUT);
  pinMode(PIN_OR, OUTPUT);
  pinMode(PIN_XOR, OUTPUT);
}

void loop() {
  bool a = !digitalRead(PIN_A);   // pressed button = logic 1
  bool b = !digitalRead(PIN_B);

  digitalWrite(PIN_AND, a && b);  // AND gate
  digitalWrite(PIN_OR, a || b);   // OR gate
  digitalWrite(PIN_XOR, a != b);  // XOR gate
}
