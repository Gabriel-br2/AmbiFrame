// AmbiFrame - ESP32 + WS2812B. Biblioteca necessária: FastLED
#include <WiFi.h>
#include <WebServer.h>
#include <ESPmDNS.h>
#include <Preferences.h>
#include <FastLED.h>

const char* SSID = "SUA_REDE";
const char* PASS = "SUA_SENHA";

#define PIN 5
#define MAX_LEDS 300

CRGB leds[MAX_LEDS], base[MAX_LEDS];
WebServer server(80);
Preferences prefs;
int n = 0, mode = 0, bri = 150;
float spd = 1.0, k = 0.5, t = 0;
String hexData;
unsigned long dirtyAt = 0, last = 0;

void apply() {
  n = min((int)hexData.length() / 6, MAX_LEDS);
  for (int i = 0; i < n; i++) {
    uint32_t v = strtoul(hexData.substring(i * 6, i * 6 + 6).c_str(), NULL, 16);
    base[i] = CRGB(v >> 16, v >> 8, v);
  }
  FastLED.clear();
  FastLED.setBrightness(bri);
}

void handleSet() {
  if (server.arg("c").length() < 6) { server.send(400, "text/plain", "sem cores"); return; }
  hexData = server.arg("c");
  bri = constrain(server.arg("b").toInt(), 0, 255);
  mode = server.arg("m").toInt();
  spd = server.arg("s").toInt() / 10.0;
  k = server.arg("p").toInt() / 100.0;
  apply();
  dirtyAt = millis();  // grava depois, para poupar a flash
  server.send(200, "text/plain", "recebido, " + String(n) + " LEDs");
}

void render() {
  for (int i = 0; i < n; i++) {
    CRGB c = base[i];
    float f = 1;
    if (mode == 1) f = 1 - k * .6 * (.5 - .5 * cos(t * 1.6));
    else if (mode == 2) {
      float p = fmod(i + k * n * .08 * sin(t * .5) + n, n);
      int a = (int)p % n;
      c = blend(base[a], base[(a + 1) % n], (p - (int)p) * 255);
    }
    else if (mode == 3) f = 1 - k * .5 * (.5 + .5 * sin(t * 2.3 + i * 1.7) * sin(t * 1.1 + i * .6));
    else if (mode == 4) f = 1 - k * .7 * (.5 - .5 * cos(TWO_PI * i / n - t * 1.2));
    c.nscale8_video(f * 255);
    leds[i] = napplyGamma_video(c, 2.2);
  }
  FastLED.show();
}

void setup() {
  Serial.begin(115200);
  FastLED.addLeds<WS2812B, PIN, GRB>(leds, MAX_LEDS);
  FastLED.setMaxPowerInVoltsAndMilliamps(5, 2000);  // ajuste à sua fonte
  prefs.begin("ambi");
  hexData = prefs.getString("c", "");
  bri = prefs.getInt("b", 150);
  mode = prefs.getInt("m", 0);
  spd = prefs.getFloat("s", 1);
  k = prefs.getFloat("p", .5);
  apply();
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.begin(SSID, PASS);
  for (int i = 0; i < 40 && WiFi.status() != WL_CONNECTED; i++) delay(500);
  Serial.println(WiFi.localIP());
  MDNS.begin("ambilight");
  server.on("/ping", []() { server.send(200, "text/plain", "online"); });
  server.on("/set", HTTP_POST, handleSet);
  server.begin();
}

void loop() {
  server.handleClient();
  unsigned long now = millis();
  if (now - last >= 20) {
    t += (now - last) / 1000.0 * spd;
    last = now;
    render();
  }
  if (dirtyAt && now - dirtyAt > 5000) {
    prefs.putString("c", hexData);
    prefs.putInt("b", bri);
    prefs.putInt("m", mode);
    prefs.putFloat("s", spd);
    prefs.putFloat("p", k);
    dirtyAt = 0;
  }
}
