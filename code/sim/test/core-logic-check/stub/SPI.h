#pragma once
#include <cstdint>

struct SPIClass {
  void begin(int8_t = -1, int8_t = -1, int8_t = -1, int8_t = -1) {}
};
extern SPIClass SPI;
