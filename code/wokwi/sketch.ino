// Haitay speedcubing timer - Wokwi simulation on ESP32-S3.
// Pads are pushbuttons (touched = pressed), the solve log is a RAM ring with the same layout
// as the device's internal-flash ring, and every committed record is printed as "REC <32 hex>".
//
// Record layout, 16 bytes little-endian: seq u32 | time_ms u32 | ts u32 | session u8 | flags u8 | crc16 u16
// CRC-16/CCITT-FALSE (poly 0x1021, init 0xFFFF) over the first 14 bytes.
//
// Serial grammar: a line is either "REC <32 hex chars>" or "# <kind> key=value ...".
// SERIAL-FORMAT.md documents every kind with a real example. The "# " prefix keeps
// code/sim/wokwi_ingest.py ignoring everything that is not a record.
//
// Presenter button: GPIO 18 drives both pads at once, so one hand runs a live demo.

// Display branch: the ILI9341 colour TFT on SPI stands in for the ST7789 of the purchase
// table, since Wokwi documents no ST7789 part. Build with -DDISPLAY_SSD1306, or add that
// define above this block, to return to the monochrome I2C OLED that ran on 13-11-2026.
#ifndef DISPLAY_SSD1306
#define DISPLAY_ILI9341
#endif

#include <Arduino.h>
#include <Wire.h>              // the clock chip stays on I2C in both branches
#include <Adafruit_GFX.h>
#ifdef DISPLAY_ILI9341
#include <SPI.h>
#include <Adafruit_ILI9341.h>
#else
#include <Adafruit_SSD1306.h>
#endif
#include <RTClib.h>
#include "esp_timer.h"

// ---- identity ---------------------------------------------------------------
const char *FW_NAME = "haitay-wokwi";
const char *FW_VERSION = "0.2.0";
const char *DEVICE_ID = "HT-WOKWI";
const uint8_t REC_FORMAT = 1;

// ---- pins and constants ----------------------------------------------------
const uint8_t PIN_PAD_L = 4, PIN_PAD_R = 5;
const uint8_t PIN_SELECT = 15, PIN_SESSION = 16, PIN_SYNC = 17;
const uint8_t PIN_BOTH = 18;  // presenter button: one hand stands in for both pads
// Status lamp: the on-board WS2812 of the ESP32-S3-DevKitC-1, whose DI is GPIO 38 in Wokwi's
// board model. Some board revisions wire it to GPIO 48, so read the bought board first.
const uint8_t PIN_LAMP = 38;
const uint8_t PIN_SDA = 9, PIN_SCL = 8;  // mirrors the RTC header, so the drawn I2C pair never crosses
#ifdef DISPLAY_ILI9341
// GPIO 10 to 14 mirror the panel header (CS, RST, D/C, MOSI, SCK), so the drawn SPI wires
// never cross. The Arduino variant's own SCK 12 and MISO 13 would land on D/C and RST, so
// setup() claims the bus with SPI.begin(SCK, -1, MOSI, CS) before the panel starts.
const uint8_t PIN_TFT_SCK = 10, PIN_TFT_MOSI = 11, PIN_TFT_CS = 14;
const uint8_t PIN_TFT_DC = 12, PIN_TFT_RST = 13;
const int16_t TFT_W = 240, TFT_H = 240;  // the panel is 240x320; an ST7789 swap keeps 240x240
#endif

const uint32_t ARM_MS = 1500;      // both pads held this long before READY
const uint8_t DEBOUNCE = 3;        // stable 1 kHz samples that confirm an edge
// 512 is the unsynced capacity the team fixed, not the whole flash ring, which is larger.
// It is the threshold at which a solve is refused, and haitay/device.py and wokwi_ingest.py
// both carry the same number, so changing it here alone would split the three.
const uint16_t SLOTS = 512;        // 512 records of 16 B = 8 KB held in RAM
const uint16_t REC_BYTES = 16;
const uint32_t DNF_T = 0xFFFFFFFEu, UNDEF = 0xFFFFFFFFu;
const uint8_t BOOT_ID = 1;

// Types used in function signatures sit above the first function, because the Arduino
// builder inserts its generated prototypes there.
enum State { IDLE, ARMING, READY, RUNNING, STOPPED };
struct Sample { int64_t us; uint8_t bits; };   // 64-bit: a 60 min demo outlives micros()
struct Button { uint8_t pin; bool down; uint32_t changedMs; };
#ifdef DISPLAY_ILI9341
// One line of the screen. It remembers its own text and colour so a redraw erases that
// rectangle alone, which keeps a colour frame off the bus while the timer runs.
struct Field { int16_t x, y; uint8_t size; char prev[24]; uint16_t prevColour; };
#endif

// flags
const uint8_t PEN_MASK = 0b11;
const uint8_t PEN_OK = 0, PEN_PLUS2 = 1, PEN_DNF = 2;
const uint8_t F_TIME_UNSET = 1 << 2;
const uint8_t F_DELETED = 1 << 3;
const uint8_t F_EDIT = 1 << 4;   // edit record: time_ms carries the target seq

// ---- CRC and record packing -------------------------------------------------
uint16_t crc16(const uint8_t *d, size_t n, uint16_t crc = 0xFFFF) {
  for (size_t i = 0; i < n; i++) {
    crc ^= (uint16_t)d[i] << 8;
    for (int b = 0; b < 8; b++) crc = (crc & 0x8000) ? (uint16_t)((crc << 1) ^ 0x1021) : (uint16_t)(crc << 1);
  }
  return crc;
}

void put32(uint8_t *p, uint32_t v) { for (int i = 0; i < 4; i++) p[i] = (v >> (8 * i)) & 0xFF; }
uint32_t get32(const uint8_t *p) { return p[0] | (p[1] << 8) | ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24); }

void packRecord(uint8_t out[16], uint32_t seq, uint32_t timeMs, uint32_t ts, uint8_t session, uint8_t flags) {
  put32(out, seq);
  put32(out + 4, timeMs);
  put32(out + 8, ts);
  out[12] = session;
  out[13] = flags;
  uint16_t c = crc16(out, 14);
  out[14] = c & 0xFF;
  out[15] = c >> 8;
}

// ---- RAM ring standing in for the internal-flash log ------------------------
uint8_t ring[SLOTS][16];
uint32_t head = 0;     // last committed seq
uint32_t lastAck = 0;  // highest seq already dumped on a sync (stands in for the PC ACK)
uint8_t session = 1;

uint8_t *slotOf(uint32_t seq) { return ring[(seq - 1) % SLOTS]; }

// Oldest seq the ring can still hold.
uint32_t oldestSeq() { return head > SLOTS ? head - SLOTS + 1 : 1; }

// Log is full when the next slot still holds a record that was never synced.
bool ringFull() {
  uint32_t old = get32(slotOf(head + 1));
  return old != 0 && old > lastAck;
}

uint16_t ringUsed() { return (uint16_t)(head < SLOTS ? head : SLOTS); }

void printRec(const uint8_t *r) {
  char line[40] = "REC ";
  for (int i = 0; i < 16; i++) snprintf(line + 4 + 2 * i, 3, "%02x", r[i]);
  Serial.println(line);
}

const char *penName(uint8_t pen) { return pen == PEN_OK ? "OK" : pen == PEN_PLUS2 ? "+2" : "DNF"; }

void note(const char *sentence) { Serial.printf("# note %s\n", sentence); }

// ---- statistics (csTimer style, same as haitay/stats.py) --------------------
uint32_t effectiveFlags(uint32_t timeMs, uint8_t flags) {
  uint8_t pen = flags & PEN_MASK;
  if (pen == PEN_DNF) return DNF_T;
  return timeMs + (pen == PEN_PLUS2 ? 2000 : 0);
}

uint32_t effectiveOf(const uint8_t *r) { return effectiveFlags(get32(r + 4), r[13]); }

// Flags that currently apply to solve `s`: the newest edit record aimed at it, else its own.
// Edits are always appended after their target, so the first match walking back from head wins.
uint8_t finalFlags(uint32_t s) {
  uint32_t oldest = oldestSeq();
  for (uint32_t e = head; e > s && e >= oldest; e--) {
    const uint8_t *r = slotOf(e);
    if (get32(r) != e) break;                       // slot already recycled
    if ((r[13] & F_EDIT) && get32(r + 4) == s) return r[13];
  }
  return slotOf(s)[13];
}

// Average of the last n live solves in ms (centisecond resolution), DNF_T, or UNDEF when
// fewer than n exist. Edit records are skipped and deleted solves drop out of the window.
uint32_t averageOf(uint8_t n) {
  uint32_t w[100];
  uint8_t have = 0;
  uint32_t oldest = oldestSeq();
  for (uint32_t s = head; s >= oldest && have < n; s--) {
    const uint8_t *r = slotOf(s);
    if (get32(r) != s) break;                       // ring wrapped past this seq
    if (r[13] & F_EDIT) continue;
    uint8_t f = finalFlags(s);
    if (f & F_DELETED) continue;
    w[have++] = effectiveFlags(get32(r + 4), f);
  }
  if (have < n) return UNDEF;
  for (uint8_t i = 1; i < n; i++) {  // insertion sort, DNF_T sorts last
    uint32_t v = w[i];
    int j = i - 1;
    while (j >= 0 && w[j] > v) { w[j + 1] = w[j]; j--; }
    w[j + 1] = v;
  }
  uint8_t cut = (n + 19) / 20;  // ceil(5% n)
  uint8_t k = n - 2 * cut;
  if (w[n - cut - 1] == DNF_T) return DNF_T;
  uint64_t sum = 0;
  for (uint8_t i = cut; i < n - cut; i++) sum += w[i];
  uint64_t den = 10ull * k, q = sum / den, r = sum % den;
  if (2 * r > den || (2 * r == den && (q & 1))) q++;  // round half to even, like Python round()
  return (uint32_t)(q * 10);
}

void fmtTime(char *buf, size_t n, uint32_t ms) {
  if (ms == UNDEF) { snprintf(buf, n, "-"); return; }
  if (ms == DNF_T) { snprintf(buf, n, "DNF"); return; }
  uint32_t cs = ms / 10, s = cs / 100;
  if (s >= 60) snprintf(buf, n, "%lu:%02lu.%02lu", (unsigned long)(s / 60), (unsigned long)(s % 60), (unsigned long)(cs % 100));
  else snprintf(buf, n, "%lu.%02lu", (unsigned long)s, (unsigned long)(cs % 100));
}

// ---- 1 kHz pad sampling ------------------------------------------------------
// An esp_timer callback reads both pads every 1 ms with its own 64-bit microsecond stamp and
// queues the sample, so a slow OLED refresh in loop() only delays processing, never the stamps.
const uint16_t QSIZE = 256;
Sample queue[QSIZE];
volatile uint16_t qHead = 0, qTail = 0;
volatile uint32_t queueDrops = 0;  // written by the sampler task, read by loop()

// Scripted test mode, kept for a headless regression run: the browser cannot hold two keys at
// once, so AUTOPLAY feeds synthetic pad samples of known durations. The presenter button on
// GPIO 18 replaces it for a live demo, so the define stays commented out.
// #define AUTOPLAY
#ifdef AUTOPLAY
const uint32_t AP_SOLVE_MS[] = {2870, 3240, 2530, 3610, 3050, 2420};  // short, so the run fits a slow host
const uint8_t AP_N = sizeof AP_SOLVE_MS / sizeof AP_SOLVE_MS[0];
const uint32_t AP_T0 = 500, AP_ARM = 1600, AP_STOP = 150, AP_GAP = 150;

// Pad bits at t ms after boot: both pads for AP_ARM, left only while solving, both to stop,
// then none. The next solve's both-press arms again, as on the real device.
uint8_t apBits(uint32_t t) {
  if (t < AP_T0) return 0;
  t -= AP_T0;
  for (uint8_t i = 0; i < AP_N; i++) {
    uint32_t len = AP_ARM + AP_SOLVE_MS[i] + AP_STOP + AP_GAP;
    if (t < len) {
      if (t < AP_ARM) return 3;
      if (t < AP_ARM + AP_SOLVE_MS[i]) return 1;
      return t < AP_ARM + AP_SOLVE_MS[i] + AP_STOP ? 3 : 0;
    }
    t -= len;
  }
  return 0;
}
#endif

void IRAM_ATTR sampleCb(void *) {
  uint16_t h = qHead, next = (h + 1) % QSIZE;
  if (next == qTail) { queueDrops++; return; }  // queue full: drop (loop() stalled for 255 ms)
  queue[h].us = esp_timer_get_time();
  queue[h].bits = (digitalRead(PIN_PAD_L) == LOW ? 1 : 0) | (digitalRead(PIN_PAD_R) == LOW ? 2 : 0);
  if (digitalRead(PIN_BOTH) == LOW) queue[h].bits |= 3;  // presenter button: both pads at once
#ifdef AUTOPLAY
  queue[h].bits |= apBits(millis());
#endif
  __sync_synchronize();
  qHead = next;
}

// ---- debounce with back-dating (same rule as TimingCore) --------------------
struct Pad {
  bool stable, cand;
  uint8_t run;
  int64_t edgeUs;  // first sample of the current candidate run
};
Pad pads[2];
bool padsInit = false;

// Edges confirmed while processing the current sample. `both` can only change on a
// confirmation, so every state transition dates from one of these and never from a stale
// stamp. Two edges confirmed in the same sample sit within DEBOUNCE ms of each other.
bool confOn = false, confOff = false;
int64_t confOnUs = 0, confOffUs = 0;

uint32_t msOf(int64_t us) { return (uint32_t)(us / 1000); }

// ---- state machine -----------------------------------------------------------
const char *STATE_NAME[] = {"IDLE", "ARMING", "READY", "RUNNING", "STOPPED"};
State state = IDLE;
int64_t armSinceUs = 0, startUs = 0, stopUs = 0;
bool releasedSinceStop = false;

// The solve measured at the last stop. It is committed at the stop itself, so pendValid
// stays true only while a full ring refuses the record.
bool pendValid = false;
uint32_t pendTimeMs = 0, pendTs = 0;
uint8_t pendFlags = 0;
uint32_t lastSeq = 0;         // seq of the last committed solve, target of penalty edits
uint8_t curPen = PEN_OK;      // penalty shown for that solve
uint32_t lastTimeMs = UNDEF;  // effective time of the last committed solve

RTC_DS1307 rtc;
bool rtcOk = false;

// The lamp shows the clock state only (presentation/AGENTS.md): red while the hands hold,
// green once the 1.5 s hold is met, yellow while timing, dark when idle or stopped.
// Rows follow enum State: IDLE, ARMING, READY, RUNNING, STOPPED.
const uint8_t LAMP_RGB[5][3] = {{0, 0, 0}, {255, 0, 0}, {0, 255, 0}, {255, 160, 0}, {0, 0, 0}};

void showLamp(State s) {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  rgbLedWrite(PIN_LAMP, LAMP_RGB[s][0], LAMP_RGB[s][1], LAMP_RGB[s][2]);
#else
  neopixelWrite(PIN_LAMP, LAMP_RGB[s][0], LAMP_RGB[s][1], LAMP_RGB[s][2]);
#endif
}

void setState(State s, int64_t atUs, const char *why) {
  Serial.printf("# state %s->%s t=%lu at=%lu why=%s\n", STATE_NAME[state], STATE_NAME[s],
                (unsigned long)msOf(esp_timer_get_time()), (unsigned long)msOf(atUs), why);
  state = s;
  showLamp(s);  // one 24-bit write from the loop; the stamp `atUs` came from the sampler already
}

void printAverages() {
  char a5[12], a12[12], a100[12];
  fmtTime(a5, sizeof a5, averageOf(5));
  fmtTime(a12, sizeof a12, averageOf(12));
  fmtTime(a100, sizeof a100, averageOf(100));
  Serial.printf("# ao n5=%s n12=%s n100=%s\n", a5, a12, a100);
}

// Unix time now, or the boot-relative stand-in with TIME_UNSET set in *flags.
uint32_t nowTs(uint8_t *flags) {
  if (rtcOk) {
    DateTime n = rtc.now();
    if (n.year() >= 2024) return n.unixtime();
  }
  *flags |= F_TIME_UNSET;
  return ((uint32_t)BOOT_ID << 20) | ((millis() / 1000) & 0xFFFFF);
}

void printCommit(const char *kind, uint32_t seq, uint32_t target) {
  const uint8_t *r = slotOf(seq);
  uint16_t c = (uint16_t)(r[14] | (r[15] << 8));
  Serial.printf("# commit seq=%lu kind=%s target=%lu crc=%04x ts=%lu flags=0x%02x "
                "ring=%u/%u unsynced=%lu\n",
                (unsigned long)seq, kind, (unsigned long)target, c, (unsigned long)get32(r + 8),
                r[13], ringUsed(), SLOTS, (unsigned long)(head - lastAck));
}

// Append the measured solve and print its REC line. False when the log is full.
bool commitPending() {
  if (!pendValid) return true;
  if (ringFull()) {
    Serial.printf("# refused kind=solve reason=log-full ring=%u/%u unsynced=%lu\n",
                  ringUsed(), SLOTS, (unsigned long)(head - lastAck));
    note("the ring keeps every unsynced record, so press Dong bo (GPIO17) to free slots");
    return false;
  }
  uint32_t seq = head + 1;
  packRecord(slotOf(seq), seq, pendTimeMs, pendTs, session, pendFlags);
  head = seq;
  lastSeq = seq;
  pendValid = false;
  lastTimeMs = effectiveOf(slotOf(seq));
  printRec(slotOf(seq));
  printCommit("solve", seq, 0);
  printAverages();
  return true;
}

// Append an edit record aimed at `target`. The PC applies edits in seq order, newest wins.
bool appendEdit(uint32_t target, uint8_t pen, bool deleted) {
  if (ringFull()) {
    Serial.printf("# refused kind=edit reason=log-full target=%lu\n", (unsigned long)target);
    return false;
  }
  uint8_t flags = F_EDIT | pen | (deleted ? F_DELETED : 0);
  uint32_t ts = nowTs(&flags);
  uint32_t seq = head + 1;
  packRecord(slotOf(seq), seq, target, ts, session, flags);
  head = seq;
  lastTimeMs = effectiveFlags(pendTimeMs, pen);
  printRec(slotOf(seq));
  printCommit("edit", seq, target);
  printAverages();
  return true;
}

void dumpUnsynced() {
  Serial.printf("# sync resend=%lu from=%lu to=%lu ring=%u/%u\n",
                (unsigned long)(head - lastAck), (unsigned long)(lastAck + 1),
                (unsigned long)head, ringUsed(), SLOTS);
  for (uint32_t s = lastAck + 1; s <= head; s++) printRec(slotOf(s));
  // lastAck does not move here. Printing is sending, not acknowledging: the device may free a
  // slot only after the PC says ACK, strictly after its own commit (code/AGENTS.md). So the
  // backlog this line reports is still the backlog after the dump.
  // The running total belongs here too: a dump is the one place that can starve the drain, so a
  // presenter reading the log sees whether this device has ever lost a 1 kHz sample.
  Serial.printf("# sync done unsynced=%lu head=%lu sample_drops=%lu\n",
                (unsigned long)(head - lastAck), (unsigned long)head,
                (unsigned long)queueDrops);
  note("records stay until the PC sends ACK <seq>, so a dump alone frees no slot");
}

// The PC acknowledges on the serial input with one line, "ACK <seq>", meaning every record up
// to seq is committed on its side. Only that moves lastAck, which is what ringFull() consults,
// so an unacknowledged record is never overwritten. In the simulation the operator types the
// line, standing in for the PC that Wokwi has no link to.
void readAck() {
  static char line[40];
  static uint8_t n = 0;
  while (Serial.available() > 0) {
    int ch = Serial.read();
    if (ch < 0) break;
    if (ch != '\n' && ch != '\r') {
      if (n < sizeof line - 1) line[n++] = (char)ch;
      continue;
    }
    line[n] = 0;
    uint8_t len = n;
    n = 0;
    if (len == 0) continue;
    if (strncmp(line, "ACK ", 4) != 0) {
      Serial.printf("# refused kind=input reason=not-ack text=%s\n", line);
      continue;
    }
    uint32_t seq = strtoul(line + 4, nullptr, 10);
    if (seq > head) seq = head;  // the PC may acknowledge past the end; it means "all of it"
    if (seq <= lastAck) {
      Serial.printf("# refused kind=ack reason=not-newer seq=%lu last_ack=%lu\n",
                    (unsigned long)seq, (unsigned long)lastAck);
      continue;
    }
    lastAck = seq;
    Serial.printf("# ack seq=%lu unsynced=%lu ring=%u/%u\n", (unsigned long)seq,
                  (unsigned long)(head - lastAck), ringUsed(), SLOTS);
  }
}

void runMachine(int64_t nowUs) {
  bool both = pads[0].stable && pads[1].stable;
  switch (state) {
    case IDLE:
      if (both) {
        armSinceUs = confOn ? confOnUs : nowUs;   // the pad that landed second starts the hold
        setState(ARMING, armSinceUs, "both-pads-on");
      }
      break;
    case ARMING:
      if (!both) setState(IDLE, confOff ? confOffUs : nowUs, "released-before-1500ms");
      else if (nowUs - armSinceUs >= (int64_t)ARM_MS * 1000) {
        setState(READY, nowUs, "held-1500ms");
      }
      break;
    case READY:
      if (!both) {
        startUs = confOff ? confOffUs : nowUs;    // timing starts on the first hand to lift
        setState(RUNNING, startUs, "first-pad-off");
      }
      break;
    case RUNNING:
      if (both) {
        stopUs = confOn ? confOnUs : nowUs;       // and ends when the second hand lands
        pendTimeMs = (uint32_t)((stopUs - startUs + 500) / 1000);
        pendFlags = PEN_OK;
        curPen = PEN_OK;
        pendValid = true;
        releasedSinceStop = false;
        setState(STOPPED, stopUs, "both-pads-on");
        char t[16];
        fmtTime(t, sizeof t, pendTimeMs);
        Serial.printf("# solve ms=%lu text=%s start=%lu stop=%lu\n", (unsigned long)pendTimeMs,
                      t, (unsigned long)msOf(startUs), (unsigned long)msOf(stopUs));
        pendTs = nowTs(&pendFlags);               // the stamp belongs to the stop, not to a later press
        commitPending();
      }
      break;
    case STOPPED:
      if (!both) {
        releasedSinceStop = true;
      } else if (releasedSinceStop) {             // touching both pads again starts the next solve
        if (pendValid && !commitPending()) {      // a full ring held the previous solve back
          releasedSinceStop = false;
          break;
        }
        armSinceUs = confOn ? confOnUs : nowUs;
        setState(ARMING, armSinceUs, "both-pads-on");
      }
      break;
  }
}

void processSample(const Sample &s) {
  confOn = confOff = false;
  for (uint8_t p = 0; p < 2; p++) {
    bool raw = (s.bits >> p) & 1;
    Pad &d = pads[p];
    if (!padsInit) {
      d = {raw, raw, DEBOUNCE, s.us};
      continue;
    }
    if (raw != d.cand) { d.cand = raw; d.run = 1; d.edgeUs = s.us; }
    else if (d.run < 255) d.run++;
    if (d.cand != d.stable && d.run >= DEBOUNCE) {
      d.stable = d.cand;
      Serial.printf("# edge pad=%c dir=%s t=%lu raw=%lu back=%lu\n", p == 0 ? 'L' : 'R',
                    d.stable ? "on" : "off", (unsigned long)msOf(d.edgeUs),
                    (unsigned long)msOf(s.us), (unsigned long)msOf(s.us - d.edgeUs));
      if (d.stable) {
        if (!confOn || d.edgeUs > confOnUs) confOnUs = d.edgeUs;
        confOn = true;
      } else {
        if (!confOff || d.edgeUs > confOffUs) confOffUs = d.edgeUs;
        confOff = true;
      }
    }
  }
  padsInit = true;
  runMachine(s.us);
}

// ---- buttons ------------------------------------------------------------------
Button bSelect = {PIN_SELECT, false, 0}, bSession = {PIN_SESSION, false, 0}, bSync = {PIN_SYNC, false, 0};

// True once per press, with a 30 ms debounce.
bool pressed(Button &b) {
  bool d = digitalRead(b.pin) == LOW;
  if (d != b.down && millis() - b.changedMs > 30) {
    b.down = d;
    b.changedMs = millis();
    return d;
  }
  return false;
}

void onSelect() {
  if (state != STOPPED || (lastSeq == 0 && !pendValid)) return;
  curPen = (curPen + 1) % 3;
  if (pendValid) {                                 // still uncommitted: a full ring holds it
    pendFlags = (pendFlags & ~PEN_MASK) | curPen;
    Serial.printf("# penalty seq=pending value=%s via=hold\n", penName(curPen));
    return;
  }
  Serial.printf("# penalty seq=%lu value=%s via=edit\n", (unsigned long)lastSeq, penName(curPen));
  appendEdit(lastSeq, curPen, false);
}

void onSession() {
  if (state == ARMING || state == READY || state == RUNNING) return;
  if (state == STOPPED) {
    if (pendValid && !commitPending()) return;
    setState(IDLE, esp_timer_get_time(), "session-button");
  }
  session = (session % 255) + 1;
  Serial.printf("# session no=%u head=%lu\n", session, (unsigned long)head);
}

void onSync() {
  if (state != IDLE && state != STOPPED) {  // a dump stalls the drain; the queue holds 255 ms
    Serial.printf("# refused kind=sync reason=solve-in-progress state=%s\n", STATE_NAME[state]);
    note("printing the log blocks the sample drain, so the dump waits for the solve to end");
    return;
  }
  dumpUnsynced();
  if (pendValid) commitPending();                  // the dump freed slots, so retry the held solve
}

// ---- display -------------------------------------------------------------------
bool displayOk = false;

#ifdef DISPLAY_ILI9341
Adafruit_ILI9341 tft(PIN_TFT_CS, PIN_TFT_DC, PIN_TFT_RST);

const uint16_t BG = ILI9341_BLACK;
// Rows chosen for a projector: the running time dominates, the averages sit under it.
Field fHead = {6, 6, 2, "", 0}, fBig = {6, 44, 5, "", 0}, fLast = {6, 104, 3, "", 0};
Field fAo5 = {6, 140, 3, "", 0}, fAo12 = {6, 176, 2, "", 0}, fAo100 = {6, 200, 2, "", 0};

// Erase only this field's own rectangle, then draw over it. Nothing else on screen moves.
void drawField(Field &f, const char *text, uint16_t colour) {
  if (f.prevColour == colour && strcmp(f.prev, text) == 0) return;
  int16_t w = (int16_t)(6 * f.size * (int16_t)strlen(f.prev));
  if (w > 0) tft.fillRect(f.x, f.y, w, (int16_t)(8 * f.size), BG);
  strncpy(f.prev, text, sizeof f.prev - 1);
  f.prev[sizeof f.prev - 1] = 0;
  f.prevColour = colour;
  tft.setTextSize(f.size);
  tft.setTextColor(colour);
  tft.setCursor(f.x, f.y);
  tft.print(text);
}

uint16_t stateColour() {
  switch (state) {
    case ARMING: return ILI9341_YELLOW;
    case READY: return ILI9341_GREEN;
    case RUNNING: return ILI9341_WHITE;
    case STOPPED: return curPen == PEN_DNF ? ILI9341_RED : ILI9341_CYAN;
    default: return ILI9341_WHITE;
  }
}

void drawScreen() {
  if (!displayOk) return;
  char big[16], buf[24], a5[12], a12[12], a100[12];
  switch (state) {
    case ARMING: snprintf(big, sizeof big, "HOLD"); break;
    case READY: snprintf(big, sizeof big, "GO!"); break;
    case RUNNING: fmtTime(big, sizeof big, (uint32_t)((esp_timer_get_time() - startUs) / 1000)); break;
    case STOPPED:
      fmtTime(buf, sizeof buf, pendTimeMs);
      snprintf(big, sizeof big, "%s%s", buf, curPen == PEN_PLUS2 ? "+2" : curPen == PEN_DNF ? " D" : "");
      break;
    default: fmtTime(big, sizeof big, lastTimeMs); break;
  }
  snprintf(buf, sizeof buf, "%s S%u #%lu", STATE_NAME[state], session, (unsigned long)head);
  drawField(fHead, buf, ILI9341_WHITE);
  drawField(fBig, big, stateColour());
  fmtTime(buf, sizeof buf, lastTimeMs);
  char row[24];
  snprintf(row, sizeof row, "Last %s", buf);
  drawField(fLast, row, ILI9341_WHITE);
  fmtTime(a5, sizeof a5, averageOf(5));
  fmtTime(a12, sizeof a12, averageOf(12));
  fmtTime(a100, sizeof a100, averageOf(100));
  snprintf(row, sizeof row, "Ao5  %s", a5);
  drawField(fAo5, row, ILI9341_WHITE);
  snprintf(row, sizeof row, "Ao12 %s", a12);
  drawField(fAo12, row, ILI9341_WHITE);
  snprintf(row, sizeof row, "Ao100 %s", a100);
  drawField(fAo100, row, ILI9341_WHITE);
}

#else  // the monochrome I2C OLED that ran on 13-11-2026, unchanged
Adafruit_SSD1306 oled(128, 64, &Wire, -1);

void drawScreen() {
  if (!displayOk) return;
  char big[16], buf[16], a5[12], a12[12], a100[12];
  switch (state) {
    case ARMING: snprintf(big, sizeof big, "HOLD"); break;
    case READY: snprintf(big, sizeof big, "GO!"); break;
    case RUNNING: fmtTime(big, sizeof big, (uint32_t)((esp_timer_get_time() - startUs) / 1000)); break;
    case STOPPED:
      fmtTime(buf, sizeof buf, pendTimeMs);
      snprintf(big, sizeof big, "%s%s", buf, curPen == PEN_PLUS2 ? "+2" : curPen == PEN_DNF ? " DNF" : "");
      break;
    default: fmtTime(big, sizeof big, lastTimeMs); break;
  }
  static char prev[48] = "";  // skip the 1 KB I2C frame when nothing on screen changed
  char sig[48];
  snprintf(sig, sizeof sig, "%d|%s|%lu|%u", state, big, (unsigned long)head, session);
  if (strcmp(sig, prev) == 0) return;
  strcpy(prev, sig);
  oled.clearDisplay();
  oled.setTextColor(SSD1306_WHITE);
  oled.setTextSize(1);
  oled.setCursor(0, 0);
  oled.printf("%s S%u #%lu", STATE_NAME[state], session, (unsigned long)head);
  oled.setTextSize(2);
  oled.setCursor(0, 14);
  oled.print(big);
  oled.setTextSize(1);
  fmtTime(buf, sizeof buf, lastTimeMs);
  oled.setCursor(0, 36);
  oled.printf("Last %s", buf);
  fmtTime(a5, sizeof a5, averageOf(5));
  fmtTime(a12, sizeof a12, averageOf(12));
  fmtTime(a100, sizeof a100, averageOf(100));
  oled.setCursor(0, 46);
  oled.printf("Ao5 %s", a5);
  oled.setCursor(0, 55);
  oled.printf("Ao12 %s Ao100 %s", a12, a100);
  oled.display();
}
#endif

// ---- setup / loop ---------------------------------------------------------------
void banner() {
  Serial.printf("# fw name=%s version=%s recfmt=%u device=%s\n",
                FW_NAME, FW_VERSION, REC_FORMAT, DEVICE_ID);
  Serial.printf("# pins padL=%u padR=%u both=%u select=%u session=%u sync=%u sda=%u scl=%u "
                "lamp=%u\n", PIN_PAD_L, PIN_PAD_R, PIN_BOTH, PIN_SELECT, PIN_SESSION, PIN_SYNC,
                PIN_SDA, PIN_SCL, PIN_LAMP);
  Serial.printf("# ring slots=%u bytes=%lu rec_bytes=%u head=%lu unsynced=%lu\n",
                SLOTS, (unsigned long)SLOTS * REC_BYTES, REC_BYTES,
                (unsigned long)head, (unsigned long)(head - lastAck));
#ifdef AUTOPLAY
  const char *autoplay = "on";
#else
  const char *autoplay = "off";
#endif
  Serial.printf("# build autoplay=%s both_button=on debounce=%u arm_ms=%lu sample_hz=1000 "
                "queue=%u clock_bits=64\n",
                autoplay, DEBOUNCE, (unsigned long)ARM_MS, QSIZE);
  uint8_t v[] = {'1', '2', '3', '4', '5', '6', '7', '8', '9'};
  uint16_t c = crc16(v, sizeof v);
  Serial.printf("# crc selftest=%04x expect=29b1 result=%s\n", c, c == 0x29B1 ? "OK" : "FAIL");
}

void setup() {
  Serial.begin(115200);
  delay(200);

  pinMode(PIN_PAD_L, INPUT_PULLUP);
  pinMode(PIN_PAD_R, INPUT_PULLUP);
  pinMode(PIN_BOTH, INPUT_PULLUP);
  pinMode(PIN_SELECT, INPUT_PULLUP);
  pinMode(PIN_SESSION, INPUT_PULLUP);
  pinMode(PIN_SYNC, INPUT_PULLUP);
  showLamp(IDLE);  // the first write sets up the LED driver here, not during a solve

  Wire.begin(PIN_SDA, PIN_SCL);
  Wire.setClock(400000);
#ifdef DISPLAY_ILI9341
  // Claim the bus with MISO disabled first, or a bare SPI.begin() inside the panel driver
  // would put SCK on GPIO 12 and MISO on GPIO 13, the D/C and RST lines.
  SPI.begin(PIN_TFT_SCK, -1, PIN_TFT_MOSI, PIN_TFT_CS);
  tft.begin();
  tft.setRotation(0);
  tft.fillScreen(ILI9341_BLACK);
  displayOk = true;  // the driver's begin() returns nothing, so this means started, not probed
#else
  displayOk = oled.begin(SSD1306_SWITCHCAPVCC, 0x3C);
#endif
  rtcOk = rtc.begin() && rtc.isrunning();

  banner();
#ifdef DISPLAY_ILI9341
  Serial.printf("# display kind=ili9341 bus=spi cs=%u dc=%u rst=%u sck=%u mosi=%u w=%d h=%d "
                "state=%s\n", PIN_TFT_CS, PIN_TFT_DC, PIN_TFT_RST, PIN_TFT_SCK, PIN_TFT_MOSI,
                TFT_W, TFT_H, displayOk ? "started" : "missing");
  note("the panel redraws one changed line at a time, so a colour frame never delays the pads");
#else
  Serial.printf("# display kind=ssd1306 bus=i2c addr=0x3c w=128 h=64 state=%s\n",
                displayOk ? "ok" : "missing");
#endif
  if (rtcOk) {
    Serial.printf("# clock source=DS1307 set=yes unix=%lu\n", (unsigned long)rtc.now().unixtime());
  } else {
    Serial.println("# clock source=DS1307 set=no unix=0");
    note("records carry TIME_UNSET until the PC sends SET_TIME, which the PC converts at sync");
  }
  note("hold GPIO18 to drive both pads at once, so one hand can run the whole demo");
  note("a solve commits at the stop, so unplugging the board never loses it");

  esp_timer_create_args_t args;
  memset(&args, 0, sizeof args);
  args.callback = sampleCb;
  args.dispatch_method = ESP_TIMER_TASK;
  args.name = "pads";
  esp_timer_handle_t h;
  esp_timer_create(&args, &h);
  esp_timer_start_periodic(h, 1000);
  drawScreen();
}

void loop() {
  while (qTail != qHead) {  // drain every queued 1 ms sample, oldest first
    Sample s = queue[qTail];
    qTail = (qTail + 1) % QSIZE;
    processSample(s);
  }
  readAck();  // one short line at most; the drain above has already emptied the queue
  if (pressed(bSelect)) onSelect();
  if (pressed(bSession)) onSession();
  if (pressed(bSync)) onSync();

  static uint32_t lastDraw = 0, lastDropReport = 0;
  if (millis() - lastDraw >= 250) {  // OLED redraw at most 4 Hz
    lastDraw = millis();
    drawScreen();
  }
  if (queueDrops != lastDropReport) {
    lastDropReport = queueDrops;
    Serial.printf("# refused kind=sample reason=queue-full drops=%lu\n", (unsigned long)queueDrops);
  }
  delay(1);  // lets the core idle, which speeds up the Wokwi simulation; the queue holds 255 ms
}
