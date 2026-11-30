// ======================================
// Smooth Gradient Matrix Headlight
// ESP32 Core 3.x Compatible
// ======================================

int ledPins[8] = {2, 4, 5, 18, 19, 21, 22, 23};

const int freq = 5000;
const int resolution = 8;  // 0–255 PWM

void setup() {
  Serial.begin(9600);

  for (int i = 0; i < 8; i++) {
    ledcAttach(ledPins[i], freq, resolution);  // NEW SYNTAX
    ledcWrite(ledPins[i], 255);                // Use pin directly
  }
}

void loop() {

  if (Serial.available()) {

    String cmd = Serial.readStringUntil('\n');
    cmd.trim();

    if (cmd.length() >= 10) {

      String left = cmd.substring(1,5);
      String right = cmd.substring(6,10);
      String full = left + right;

      // Reset all to full brightness
      for (int i = 0; i < 8; i++) {
        ledcWrite(ledPins[i], 255);
      }

      // Apply gradient
      for (int i = 0; i < 8; i++) {
        if (full[i] == '0') {
          applyGradient(i);
        }
      }
    }
  }
}

// ======================================
// Gradient Function
// ======================================
void applyGradient(int center) {

  ledcWrite(ledPins[center], 0);  // Strong dim

  if (center - 1 >= 0)
    ledcWrite(ledPins[center - 1], 30);

  if (center + 1 < 8)
    ledcWrite(ledPins[center + 1], 30);

  if (center - 2 >= 0)
    ledcWrite(ledPins[center - 2], 60);

  if (center + 2 < 8)
    ledcWrite(ledPins[center + 2], 60);
}