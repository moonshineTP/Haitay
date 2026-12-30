#pragma once
#include <Arduino.h>

class DateTime {
  uint32_t t;
 public:
  DateTime(uint32_t u = 0) : t(u) {}
  uint32_t unixtime() const { return t; }
  uint16_t year() const { return t >= 1700000000u ? 2026 : 1970; }
};

struct RTC_DS1307 {
  bool begin() { return g_rtc_ok; }
  bool isrunning() { return g_rtc_ok; }
  DateTime now() { return DateTime(g_rtc_unix); }  // frozen, so record bytes stay predictable
};
