#include <WiFi.h>
#include <WebSocketsServer.h>

// ==============================
// WiFi (Laptop Hotspot)
// ==============================
const char* ssid = "LAPTOP-O1B8I1SR 0035";
const char* password = "adilmuhammad";

WebSocketsServer webSocket = WebSocketsServer(81);

// ==============================
// LED CONFIG
// ==============================
int ledPins[8] = {2, 4, 5, 18, 19, 21, 22, 23};

const int freq = 5000;
const int resolution = 8;

// ==============================
// SETUP
// ==============================
void setup() {
  Serial.begin(115200);

  Serial.println("Connecting to WiFi...");

  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\n✅ WiFi Connected!");
  Serial.print("📡 IP Address: ");
  Serial.println(WiFi.localIP());

  // ==========================
  // LED SETUP (IMPORTANT FIX)
  // ==========================
  for (int i = 0; i < 8; i++) {
    ledcAttach(ledPins[i], freq, resolution);  
    ledcWrite(ledPins[i], 255);                
  }

  // ==========================
  // WEBSOCKET START
  // ==========================
  webSocket.begin();
  webSocket.onEvent(webSocketEvent);

  Serial.println("🚀 WebSocket Server Started on port 81");
}

// ==============================
// LOOP
// ==============================
void loop() {
  webSocket.loop();
}

// ==============================
// WEBSOCKET EVENT
// ==============================
void webSocketEvent(uint8_t num, WStype_t type, uint8_t * payload, size_t length) {

  switch (type) {

    case WStype_CONNECTED:
      Serial.println("✅ Client Connected");
      break;

    case WStype_DISCONNECTED:
      Serial.println("❌ Client Disconnected");
      break;

    case WStype_TEXT: {

      String cmd = String((char*)payload);
      cmd.trim();

      Serial.print("📩 Received: ");
      Serial.println(cmd);

      if (cmd.length() >= 10) {

        String left = cmd.substring(1,5);
        String right = cmd.substring(6,10);
        String full = left + right;

        // Reset brightness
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
      break;
    }
  }
}

// ==============================
// GRADIENT FUNCTION
// ==============================
void applyGradient(int center) {

  ledcWrite(ledPins[center], 0);

  if (center - 1 >= 0)
    ledcWrite(ledPins[center - 1], 30);

  if (center + 1 < 8)
    ledcWrite(ledPins[center + 1], 30);

  if (center - 2 >= 0)
    ledcWrite(ledPins[center - 2], 60);

  if (center + 2 < 8)
    ledcWrite(ledPins[center + 2], 60);
}