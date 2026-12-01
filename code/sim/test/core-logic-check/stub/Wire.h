#pragma once
#include <cstdint>

struct WireStub {
  void begin(uint8_t, uint8_t) {}
  void setClock(uint32_t) {}
};
extern WireStub Wire;
