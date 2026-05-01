#include <WiFi.h>
#include <HTTPClient.h>
#include "DHT.h"

// --- Configuration ---
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";
const char* serverUrl = "http://YOUR_BACKEND_IP:8000/sensor-data";

// --- Pin Definitions ---
#define DHTPIN 4
#define DHTTYPE DHT22
#define MQ135_PIN 34
#define PMS_RX 16
#define PMS_TX 17

// --- Object Initialization ---
DHT dht(DHTPIN, DHTTYPE);
HardwareSerial pmsSerial(2);

unsigned long previousMillis = 0;
const long interval = 5000; // Send data every 5 seconds

void setup() {
  Serial.begin(115200);
  pmsSerial.begin(9600, SERIAL_8N1, PMS_RX, PMS_TX);
  
  dht.begin();
  
  // Connect to WiFi
  Serial.print("Connecting to WiFi");
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nConnected to WiFi");
}

int readPM25() {
  // Simplistic reading from PMS5003 for demonstration
  // In a real scenario, implement full frame parsing (0x42 0x4d ...)
  if (pmsSerial.available() >= 32) {
    int count = 0;
    while (pmsSerial.available() && count < 32) {
      // Just clear buffer for sim if not fully implementing parsing to save space
      pmsSerial.read(); 
      count++;
    }
  }
  // Simulate or return a mock value if proper parsing isn't implemented
  // For actual production, use a library like Adafruit_PM25AQI
  return random(10, 150); // Simulated PM2.5 value
}

void loop() {
  unsigned long currentMillis = millis();

  if (currentMillis - previousMillis >= interval) {
    previousMillis = currentMillis;

    // Read Sensors
    float t = dht.readTemperature();
    float h = dht.readHumidity();
    int gasLevel = analogRead(MQ135_PIN);
    int pm25 = readPM25();

    if (isnan(t) || isnan(h)) {
      Serial.println("Failed to read from DHT sensor!");
      return;
    }

    Serial.printf("Temp: %.2fC | Hum: %.2f%% | Gas: %d | PM2.5: %d\n", t, h, gasLevel, pm25);

    // Send Data
    if (WiFi.status() == WL_CONNECTED) {
      HTTPClient http;
      http.begin(serverUrl);
      http.addHeader("Content-Type", "application/json");

      String httpRequestData = "{\"temperature\":" + String(t) + 
                               ",\"humidity\":" + String(h) + 
                               ",\"gas_level\":" + String(gasLevel) + 
                               ",\"pm2_5\":" + String(pm25) + "}";

      int httpResponseCode = http.POST(httpRequestData);

      if (httpResponseCode > 0) {
        Serial.print("HTTP Response code: ");
        Serial.println(httpResponseCode);
      } else {
        Serial.print("Error code: ");
        Serial.println(httpResponseCode);
      }
      http.end();
    } else {
      Serial.println("WiFi Disconnected");
    }
  }
}
