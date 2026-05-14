#include <Wire.h>
// #include <Adafruit_AHTX0.h>

// Adafruit_AHTX0 aht;

// Pin definitions
#define LIGHT_PIN 12
#define TDS_PIN   A15

void setup() {
  Serial.begin(9600);
  Wire.begin();
  
  // Initialize AHT25
//   if (!aht.begin()) {
//     Serial.println("❌ AHT25 not detected!");
//     while (1);
//   } else {
//     Serial.println("✅ AHT25 detected!");
//   }

  // Light
  pinMode(LIGHT_PIN, INPUT);
}

void loop() {

  int lightState = digitalRead(LIGHT_PIN);
  int tdsValue   = analogRead(TDS_PIN);

  // AHT25 Read
//   sensors_event_t humidity, temp;
//   aht.getEvent(&humidity, &temp);


//   Serial.print("TDS: ");
  Serial.print(tdsValue);

  Serial.print(" ");

//   Serial.print("LIGHT: ");
  Serial.println(lightState ? 0 : 1);

//   Serial.print("Temperature: ");
//   Serial.print(temp.temperature);
//   Serial.println(" °C");

//   Serial.print("Humidity: ");
//   Serial.print(humidity.relative_humidity);
//   Serial.println(" %");

  delay(100);
}