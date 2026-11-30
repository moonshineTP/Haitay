#pragma once
#include <Arduino.h>

#define ILI9341_BLACK 0x0000
#define ILI9341_WHITE 0xFFFF
#define ILI9341_GREEN 0x07E0
#define ILI9341_YELLOW 0xFFE0
#define ILI9341_CYAN 0x07FF
#define ILI9341_RED 0xF800

struct Adafruit_ILI9341 {
  Adafruit_ILI9341(uint8_t, uint8_t, uint8_t) {}
  void begin(uint32_t = 0) {}
  void setRotation(uint8_t) {}
  void fillScreen(uint16_t) {}
  void fillRect(int16_t, int16_t, int16_t, int16_t, uint16_t) {}
  void setTextColor(uint16_t) {}
  void setTextSize(uint8_t) {}
  void setCursor(int16_t, int16_t) {}
  void print(const char *) {}
};
