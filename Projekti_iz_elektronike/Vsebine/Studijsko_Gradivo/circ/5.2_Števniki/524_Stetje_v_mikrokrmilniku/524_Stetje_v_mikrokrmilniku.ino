// Timer1 counts the pulses on pin D5 (T1) without help from the program.
void setup() {
  pinMode(5, INPUT_PULLUP);        // T1: external counter input
  DDRB |= 0x0F;                    // D8..D11 as outputs

  TCCR1A = 0;
  TCCR1B = bit(CS12) | bit(CS11);  // count falling edges on T1
}

void loop() {
  PORTB = (PORTB & 0xF0) | (TCNT1 & 0x0F);  // show the lowest four bits
}
