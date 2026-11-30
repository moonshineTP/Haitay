#pragma once
#include <Arduino.h>
#include <Wire.h>

#define SSD1306_WHITE 1
#define SSD1306_SWITCHCAPVCC 2

struct Adafruit_SSD1306 {
  Adafruit_SSD1306(int, int, WireStub *, int) {}
  bool begin(int, int) { return g_oled_ok; }
  void clearDisplay() {}
  void setTextColor(int) {}
  void setTextSize(int) {}
  void setCursor(int, int) {}
  void print(const char *) {}
  void printf(const char *, ...) {}
  void display() {}
};
