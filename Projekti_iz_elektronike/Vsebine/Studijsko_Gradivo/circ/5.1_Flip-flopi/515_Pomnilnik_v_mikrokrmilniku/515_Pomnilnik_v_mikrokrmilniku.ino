// One push button switches the LED on and off (software T flip-flop).
const byte PIN_BUTTON = 2;
const byte PIN_LED = 13;

bool ledState = false;    // the memory cell
bool lastButton = false;  // previous button state

void setup() {
  pinMode(PIN_BUTTON, INPUT_PULLUP);
  pinMode(PIN_LED, OUTPUT);
}

void loop() {
  bool button = !digitalRead(PIN_BUTTON);

  if (button && !lastButton) {  // rising edge, like on a CLK input
    ledState = !ledState;       // toggle
    digitalWrite(PIN_LED, ledState);
  }
  lastButton = button;
  delay(20);                    // ignore contact bounce
}
