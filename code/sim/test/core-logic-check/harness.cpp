// Host harness: compiles the real sketch.ino against stubs and drives it through the same
// sampleCb -> queue -> processSample path the firmware uses. Scratch verification only.
#include <Arduino.h>
#include <Wire.h>
#include <SPI.h>

int64_t g_now_us = 0;
uint8_t g_pin[64];
bool g_rtc_ok = true, g_oled_ok = true;
uint32_t g_rtc_unix = 1794557628u;
SerialStub Serial;
WireStub Wire;
SPIClass SPI;

#include "../../../wokwi/sketch.ino"

static void drain() {
  while (qTail != qHead) {
    Sample s = queue[qTail];
    qTail = (qTail + 1) % QSIZE;
    processSample(s);
  }
}

// One 1 ms tick with the pads driven directly, as copper foil would.
static void step(uint8_t bits, int64_t ms) {
  g_now_us = ms * 1000;
  g_pin[PIN_PAD_L] = (bits & 1) ? LOW : HIGH;
  g_pin[PIN_PAD_R] = (bits & 2) ? LOW : HIGH;
  g_pin[PIN_BOTH] = HIGH;
  sampleCb(nullptr);
  drain();
}

// One 1 ms tick with both pads open and only the presenter button driven.
static void stepBoth(bool down, int64_t ms) {
  g_now_us = ms * 1000;
  g_pin[PIN_PAD_L] = HIGH;
  g_pin[PIN_PAD_R] = HIGH;
  g_pin[PIN_BOTH] = down ? LOW : HIGH;
  sampleCb(nullptr);
  drain();
}

static int64_t idle(int64_t ms, int n) {
  for (int i = 0; i < n; i++) step(0, ms + i);
  return ms + n;
}

int main(int argc, char **argv) {
  for (int i = 0; i < 64; i++) g_pin[i] = HIGH;
  setup();
  int64_t t = 1000;

  std::printf("@@@ phase traces\n");
  if (argc > 1) {
    FILE *f = std::fopen(argv[1], "r");
    int n = 0;
    if (f && std::fscanf(f, "%d", &n) == 1) {
      for (int k = 0; k < n; k++) {
        int len = 0;
        if (std::fscanf(f, "%d", &len) != 1) break;
        char *buf = (char *)std::malloc(len + 4);
        if (std::fscanf(f, "%s", buf) != 1) { std::free(buf); break; }
        for (int i = 0; i < len; i++) step((uint8_t)(buf[i] - '0'), t + i);
        t = idle(t + len, 400);
        std::free(buf);
      }
    }
    if (f) std::fclose(f);
  }

  // The presenter button alone must arm, start and stop a solve of a known length.
  std::printf("@@@ phase both expect_ms=3000\n");
  for (int i = 0; i < 2000; i++) stepBoth(true, t + i);        // hold: arm at t, READY at t+1500
  for (int i = 0; i < 3000; i++) stepBoth(false, t + 2000 + i);  // release: the solve runs
  for (int i = 0; i < 300; i++) stepBoth(true, t + 5000 + i);   // press again: stop at t+5000
  t += 5300;
  t = idle(t, 400);

  // A penalty decided after that commit must travel as an edit record.
  std::printf("@@@ phase edit target=%lu\n", (unsigned long)lastSeq);
  onSelect();

  std::printf("@@@ phase sync\n");
  onSync();

  // Printing is sending, not acknowledging. After the dump the backlog must still stand, and
  // only an ACK line from the PC may clear it, which is the hard invariant of code/AGENTS.md.
  std::printf("@@@ phase ackhold unsynced=%lu\n", (unsigned long)(head - lastAck));
  Serial.feed("ACK 1\n");          // partial: the PC committed the solve but not the edit
  readAck();
  std::printf("@@@ phase ackpart unsynced=%lu\n", (unsigned long)(head - lastAck));
  Serial.feed("ACK 1\n");          // repeat: no longer newer, so it is refused
  Serial.feed("NOPE\n");           // not an ACK line at all
  Serial.feed("ACK 99\n");         // past the end: means all of it
  readAck();
  std::printf("@@@ phase ackall unsynced=%lu\n", (unsigned long)(head - lastAck));

  // The regression that a 60 minute demo hits: with 32-bit micros() the gap between a fresh
  // edge and a stamp left over from boot exceeds 2^31 us after 35.8 min, the signed compare
  // flips, and the stale stamp wins. This solve must still read 5000 ms.
  std::printf("@@@ phase late expect_ms=5000\n");
  const int64_t L = 3600000;  // 60 minutes of uptime
  for (int i = 0; i < 10; i++) step(0, L + i);
  for (int i = 0; i < 1700; i++) step(3, L + 10 + i);     // both pads: arm, then READY
  for (int i = 0; i < 5000; i++) step(1, L + 1710 + i);   // right pad lifts: the solve runs
  for (int i = 0; i < 300; i++) step(3, L + 6710 + i);    // right pad lands: the solve stops
  // A sync pressed mid-solve must be refused, or printing the log starves the 1 kHz drain and
  // the 255 ms queue overflows. Allowed only in IDLE and STOPPED.
  std::printf("@@@ phase syncguard\n");
  const int64_t S = L + 8000;
  for (int i = 0; i < 400; i++) step(0, S + i);           // hands off, back to a quiet board
  for (int i = 0; i < 1700; i++) step(3, S + 400 + i);    // both pads: arm, then READY
  onSync();                                              // refused in READY
  for (int i = 0; i < 500; i++) step(1, S + 2100 + i);    // one pad lifts: RUNNING
  onSync();                                              // refused in RUNNING
  for (int i = 0; i < 300; i++) step(3, S + 2600 + i);    // both pads land: STOPPED, commit
  onSync();                                              // allowed in STOPPED

  std::printf("@@@ done head=%lu unsynced=%lu drops=%lu\n", (unsigned long)head,
              (unsigned long)(head - lastAck), (unsigned long)queueDrops);
  return 0;
}
