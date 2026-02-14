/********************************************************************
 * Pi-Arduino Bridge
 * 
 * A simple serial bridge for Raspberry Pi and Arduino communication
 * 
 * This sketch receives JSON commands from Pi and responds with JSON
 * 
 * Hardware: Arduino Uno/Nano/Compatible
 * Connection: Serial (USB or UART)
 ********************************************************************/

#include <Arduino.h>

// Pin definitions
const int LED_BUILTIN_PIN = 13;
const int STATUS_LED = 12;

// Serial settings
const long BAUD_RATE = 115200;
const int MAX_JSON_SIZE = 256;

// Buffer for incoming JSON
char jsonBuffer[MAX_JSON_SIZE];
int bufferIndex = 0;

// Function prototypes
void processCommand(const char* json);
void sendResponse(const char* status, const char* data);
void sendError(const char* message);
void handleLedOn(int pin);
void handleLedOff(int pin);
void handleReadAnalog(int pin);
void handleReadDigital(int pin);
void handleSetPwm(int pin, int value);
void blinkStatus(int times);

void setup() {
  // Initialize serial
  Serial.begin(BAUD_RATE);
  while (!Serial && millis() < 3000) {
    ; // Wait for serial port (Leonardo/Micro only, safe for others)
  }
  
  // Initialize pins
  pinMode(LED_BUILTIN_PIN, OUTPUT);
  pinMode(STATUS_LED, OUTPUT);
  
  // Default all digital pins to input
  for (int i = 2; i <= 13; i++) {
    pinMode(i, INPUT);
  }
  
  // Status blink
  blinkStatus(3);
  
  // Send ready message
  Serial.println("{\"type\":\"status\",\"message\":\"Arduino ready\",\"version\":\"1.0\"}");
}

void loop() {
  // Read incoming serial data
  while (Serial.available() > 0) {
    char c = Serial.read();
    
    if (c == '\n' || c == '\r') {
      // End of JSON message
      if (bufferIndex > 0) {
        jsonBuffer[bufferIndex] = '\0';
        processCommand(jsonBuffer);
        bufferIndex = 0;
      }
    } else if (bufferIndex < MAX_JSON_SIZE - 1) {
      // Add to buffer
      jsonBuffer[bufferIndex++] = c;
    }
  }
  
  // Optional: Send periodic sensor data
  // Uncomment below to send analog readings every 5 seconds
  /*
  static unsigned long lastSend = 0;
  if (millis() - lastSend > 5000) {
    int sensorValue = analogRead(A0);
    Serial.print("{\"type\":\"sensor\",\"name\":\"A0\",\"value\":");
    Serial.print(sensorValue);
    Serial.println("}");
    lastSend = millis();
  }
  */
}

void processCommand(const char* json) {
  digitalWrite(STATUS_LED, HIGH);
  
  // Simple JSON parsing (for production, use ArduinoJson library)
  String jsonStr = String(json);
  
  // Check if valid JSON command
  if (jsonStr.indexOf("\"type\":\"command\"") == -1 && 
      jsonStr.indexOf("\"type\": \"command\"") == -1) {
    sendError("Invalid message type");
    digitalWrite(STATUS_LED, LOW);
    return;
  }
  
  // Extract action
  String action = extractValue(jsonStr, "action");
  int pin = extractIntValue(jsonStr, "pin");
  
  if (action == "led_on") {
    handleLedOn(pin > 0 ? pin : LED_BUILTIN_PIN);
  }
  else if (action == "led_off") {
    handleLedOff(pin > 0 ? pin : LED_BUILTIN_PIN);
  }
  else if (action == "read_analog") {
    handleReadAnalog(pin >= A0 ? pin : A0);
  }
  else if (action == "read_digital") {
    handleReadDigital(pin > 0 ? pin : 7);
  }
  else if (action == "set_pwm") {
    int value = extractIntValue(jsonStr, "value");
    handleSetPwm(pin > 0 ? pin : 9, value);
  }
  else if (action == "ping") {
    sendResponse("ok", "\"pong\"");
  }
  else {
    sendError("Unknown action");
  }
  
  digitalWrite(STATUS_LED, LOW);
}

void handleLedOn(int pin) {
  pinMode(pin, OUTPUT);
  digitalWrite(pin, HIGH);
  String data = "\"pin\":" + String(pin) + ",\"state\":\"high\"";
  sendResponse("ok", data.c_str());
}

void handleLedOff(int pin) {
  pinMode(pin, OUTPUT);
  digitalWrite(pin, LOW);
  String data = "\"pin\":" + String(pin) + ",\"state\":\"low\"";
  sendResponse("ok", data.c_str());
}

void handleReadAnalog(int pin) {
  int value = analogRead(pin);
  String data = "\"pin\":" + String(pin) + ",\"value\":" + String(value);
  sendResponse("ok", data.c_str());
}

void handleReadDigital(int pin) {
  pinMode(pin, INPUT);
  int value = digitalRead(pin);
  String data = "\"pin\":" + String(pin) + ",\"value\":" + String(value);
  sendResponse("ok", data.c_str());
}

void handleSetPwm(int pin, int value) {
  pinMode(pin, OUTPUT);
  value = constrain(value, 0, 255);
  analogWrite(pin, value);
  String data = "\"pin\":" + String(pin) + ",\"pwm\":" + String(value);
  sendResponse("ok", data.c_str());
}

void sendResponse(const char* status, const char* data) {
  Serial.print("{\"type\":\"response\",\"status\":\"");
  Serial.print(status);
  Serial.print("\",\"data\":{");
  Serial.print(data);
  Serial.println("}}");
}

void sendError(const char* message) {
  Serial.print("{\"type\":\"response\",\"status\":\"error\",\"message\":\"");
  Serial.print(message);
  Serial.println("\"}");
}

void blinkStatus(int times) {
  for (int i = 0; i < times; i++) {
    digitalWrite(STATUS_LED, HIGH);
    delay(100);
    digitalWrite(STATUS_LED, LOW);
    delay(100);
  }
}

// Helper function to extract string value from JSON
String extractValue(const String& json, const String& key) {
  String searchKey = "\"" + key + "\":\"";
  int start = json.indexOf(searchKey);
  if (start == -1) {
    searchKey = "\"" + key + "\": \"";
    start = json.indexOf(searchKey);
  }
  if (start == -1) return "";
  
  start += searchKey.length();
  int end = json.indexOf("\"", start);
  if (end == -1) return "";
  
  return json.substring(start, end);
}

// Helper function to extract integer value from JSON
int extractIntValue(const String& json, const String& key) {
  String searchKey = "\"" + key + "\":";
  int start = json.indexOf(searchKey);
  if (start == -1) return 0;
  
  start += searchKey.length();
  // Skip spaces
  while (start < json.length() && json.charAt(start) == ' ') start++;
  
  int end = start;
  while (end < json.length() && (isDigit(json.charAt(end)) || json.charAt(end) == '-')) {
    end++;
  }
  
  return json.substring(start, end).toInt();
}
