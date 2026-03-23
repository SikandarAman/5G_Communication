#include <Wire.h>
#include <Adafruit_AHTX0.h>

Adafruit_AHTX0 aht;

// Pin definitions
#define LIGHT_PIN 12
#define TDS_PIN   A15

// Soil pins
#define SOIL_PWR  7
#define SOIL_OUT  8
#define SOIL_CTRL1 10
#define SOIL_CTRL2 11

void setup() {
  Serial.begin(9600);
  Wire.begin();

  Serial.println("=== Coral Gyan Sensor Test ===");

  // Initialize AHT25
  if (!aht.begin()) {
    Serial.println("❌ AHT25 not detected!");
    while (1);
  } else {
    Serial.println("✅ AHT25 detected!");
  }

  // Light
  pinMode(LIGHT_PIN, INPUT);

  // Soil
  pinMode(SOIL_PWR, OUTPUT);
  pinMode(SOIL_OUT, INPUT);
  pinMode(SOIL_CTRL1, OUTPUT);
  pinMode(SOIL_CTRL2, OUTPUT);

  digitalWrite(SOIL_PWR, HIGH);
  digitalWrite(SOIL_CTRL1, HIGH);
  digitalWrite(SOIL_CTRL2, HIGH);
}

void loop() {

  int lightState = digitalRead(LIGHT_PIN);
  int tdsValue   = analogRead(TDS_PIN);
  int soilState  = digitalRead(SOIL_OUT);

  // AHT25 Read
  sensors_event_t humidity, temp;
  aht.getEvent(&humidity, &temp);

  Serial.println("------ Sensor Readings ------");

  Serial.print("LIGHT: ");
  Serial.println(lightState ? "DARK" : "BRIGHT");

  Serial.print("TDS: ");
  Serial.println(tdsValue);

  Serial.print("SOIL: ");
  Serial.println(soilState ? "DRY" : "WET");

  Serial.print("Temperature: ");
  Serial.print(temp.temperature);
  Serial.println(" °C");

  Serial.print("Humidity: ");
  Serial.print(humidity.relative_humidity);
  Serial.println(" %");

  Serial.println("-----------------------------\n");

  delay(2000);
}