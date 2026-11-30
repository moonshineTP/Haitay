#pragma once
#include <Arduino.h>

#define ESP_TIMER_TASK 1

typedef void (*esp_timer_cb_t)(void *);
typedef void *esp_timer_handle_t;
struct esp_timer_create_args_t {
  esp_timer_cb_t callback;
  int dispatch_method;
  const char *name;
};

inline int64_t esp_timer_get_time() { return g_now_us; }
inline int esp_timer_create(const esp_timer_create_args_t *, esp_timer_handle_t *) { return 0; }
inline int esp_timer_start_periodic(esp_timer_handle_t, uint64_t) { return 0; }
