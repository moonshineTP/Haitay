// Minimal host stubs so sketch.ino compiles and runs under g++. Scratch only.
#pragma once
#include <cstdarg>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <cstdlib>

#define IRAM_ATTR
#define LOW 0
#define HIGH 1
#define INPUT_PULLUP 2

extern int64_t g_now_us;
extern uint8_t g_pin[64];
extern bool g_rtc_ok, g_oled_ok;
extern uint32_t g_rtc_unix;

inline void pinMode(uint8_t, uint8_t) {}
inline int digitalRead(uint8_t pin) { return g_pin[pin]; }
inline uint32_t millis() { return (uint32_t)(g_now_us / 1000); }
inline uint32_t micros() { return (uint32_t)g_now_us; }
inline void delay(uint32_t) {}

// Status lamp. Silent unless LAMP_TRACE is set, so the record and timing checks see no change.
#define ESP_ARDUINO_VERSION_MAJOR 3
inline void rgbLedWrite(uint8_t pin, uint8_t r, uint8_t g, uint8_t b) {
  if (std::getenv("LAMP_TRACE")) std::printf("# lamp pin=%u r=%u g=%u b=%u\n", pin, r, g, b);
}

struct SerialStub {
  // Bytes the PC has "sent". feed() is how the harness delivers an ACK line, since the host
  // build has no real serial input.
  char in[256] = {0};
  int head = 0, tail = 0;
  void feed(const char *s) {
    for (; *s && head < (int)sizeof in - 1; ++s) in[head++] = *s;
  }
  int available() { return head - tail; }
  int read() { return tail < head ? (unsigned char)in[tail++] : -1; }
  void begin(unsigned long) {}
  void println(const char *s) { std::printf("%s\n", s); }
  void printf(const char *f, ...) {
    va_list a;
    va_start(a, f);
    std::vprintf(f, a);
    va_end(a);
  }
};
extern SerialStub Serial;
