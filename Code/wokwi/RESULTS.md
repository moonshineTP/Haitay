# Wokwi run results

Run date 13-11-2026, about 08:13 to 08:22 +07 (first record 08:13:48, log saved 08:20:18), on wokwi.com (new unsaved ESP32-S3 project, Arduino core, libraries Adafruit SSD1306, Adafruit GFX Library, RTClib). Verdict: **pass**. The sketch compiled and simulated, and all 6 unique records it emitted reached SQLite through the real `PcService.sync` with zero CRC failures.

## What ran, real versus scripted

`sketch.ino` is a C++ port of the Python `TimingCore`, since `code/src/` holds no device firmware yet. Its logic ran in the simulator as written: 1 kHz `esp_timer` pad sampling, debounce with back-dating, the five-state machine, the 16-byte CRC record, the RAM ring, on-device Ao5/Ao12/Ao100, the SSD1306 OLED over I2C, and the DS1307 RTC. Only the pad input was scripted.

| Part | Real or scripted | Note |
|---|---|---|
| Pad samples (GPIO 4, 5) | **Scripted** (`#define AUTOPLAY`) | Synthetic `bits` OR-ed into each 1 kHz sample; real buttons stay active |
| Solve durations | Scripted | 2,870 / 3,240 / 2,530 / 3,610 / 3,050 / 2,420 ms, shortened to fit the slow host |
| Debounce, state machine, timing | Sketch logic (C++ port of TimingCore) | Measured times equal the scripted ones to the millisecond |
| Chọn (+2) on solve 6 | Real button | Key `1` on the Wokwi canvas, serial shows `# penalty +2` |
| Đồng bộ (sync) | Real button | Key `3`, commits solve 6 and resends all 6 records |
| OLED, RTC, CRC self-test | Real simulated parts | `# crc selftest 29b1 OK`, `# oled ok, rtc ok` |
| Serial to PC | Manual copy | Serial monitor text saved to `serial_run1.txt` |

AUTOPLAY exists because the browser tools press keys one at a time, so they cannot hold `a` and `l` together; synthetic `KeyboardEvent`s did not reach the Wokwi buttons either.

## Numbers

| Quantity | Value |
|---|---|
| `REC` lines in the log | 12 (6 at commit time, 6 resent on sync) |
| Unique records (seq 1 to 6) | 6 |
| CRC failures | 0 |
| PC sync | new 6, dup 0, bad frames 0, acked 6 (the ingest script collapses the 6 byte-identical resends by seq first, so `dup 0` does not exercise the PC's own dedup) |
| Rows in SQLite (`solve`) | 6 |
| Ao5 on device (serial and OLED) | 3.30 s |
| Ao5 recomputed on PC from SQLite | 3.30 s |
| Ao12, Ao100 | undefined on both sides (fewer than 12 solves) |

Hand check: the last five effective times are 3,240, 2,530, 3,610, 3,050 and 4,420 ms (2,420 + 2,000). Trimming 2,530 and 4,420 leaves a mean of 3,300 ms. After five solves the device also printed Ao5 3.05 s, which equals (2,870 + 3,240 + 3,050) / 3.

SQLite rows (`device_id, seq, session_id, time_ms, penalty, deleted, ts, ts_estimated, edit_seq`), from `Haitay/tmp/sim/wokwi-20261113-082022/pc.sqlite`:

```
('HT-WOKWI', 1, 1, 2870, 0, 0, 1794557628, 0, 0)
('HT-WOKWI', 2, 1, 3240, 0, 0, 1794557674, 0, 0)
('HT-WOKWI', 3, 1, 2530, 0, 0, 1794557732, 0, 0)
('HT-WOKWI', 4, 1, 3610, 0, 0, 1794557859, 0, 0)
('HT-WOKWI', 5, 1, 3050, 0, 0, 1794557895, 0, 0)
('HT-WOKWI', 6, 1, 2420, 1, 0, 1794557994, 0, 0)
```

## Problems hit and fixes

| Problem | Fix |
|---|---|
| `diagram.json` lacked the serial monitor wiring | Added `esp:TX`/`esp:RX` to `$serialMonitor` |
| Build failed: `'State' was not declared`, `'Sample' does not name a type`, `'Button'` (Arduino auto-prototypes land above the type definitions) | Moved `enum State`, `struct Sample`, `struct Button` above the first function |
| Simulation at 2 to 8 % of real time | `delay(1)` in `loop()` lets the core idle, OLED redraw cut to 4 Hz and skipped when unchanged, I2C at 400 kHz. Speed then swung between 3 and 36 %, apparently with host load from parallel sessions |
| Two keys cannot be held at once from the browser tools | `#define AUTOPLAY` scripted pad samples; durations shortened to about 3 s so the run fit the time box |
| The circuit's Chọn button sits under Wokwi's stopwatch overlay | Used the keyboard binding (`1`) after clicking the canvas |

Two observations for the report, both inferred from the data rather than from Wokwi documentation. Wokwi appears to seed the DS1307 with the browser's local time (+07), so `ts` reads 08:13 as if it were UTC; on the real device the PC's `SET_TIME` writes the true epoch. The RTC also appears to follow wall-clock time while the simulator ran slower: seq 1 to 5 sit 46, 58, 127 and 36 s apart for about 5 s of script each, and seq 6 adds the manual key presses. Run 1's `ts` values therefore support no timing claim.

## Review findings (critic and verify pass)

A persona critic (embedded firmware reviewer, speedcubing timer expert, via the named-persona-adversarial-review skill) read the sketch, diagram, log and ingest script. A separate verify agent re-ran the ingest and checked every number above, decoded all 6 records by hand, and compared the sketch with `proto.py` and `stats.py`. Every number matched, the wire format matched, and 15,000 random windows gave identical averages. None of the findings below affects run 1, which lasted under a minute of simulated time. The section after the table records which ones the milestone of 30-11-2026 closed.

| Severity | Where | Finding | Suggested fix |
|---|---|---|---|
| Blocker | `sketch.ino` `later()` / `laterOf()` | Signed 32-bit compare lets a pad stamp 35.8 to 71.6 min old win, so the first solve after a long idle reads about 40 min long, or arming skips the 1.5 s hold | Take start, arm and stop from the edge confirmed in the current sample |
| Major | `sketch.ino` `commit()` | `ts` is read at commit (next arming or a button), not at stop | Capture `ts` on RUNNING to STOPPED |
| Major | `sketch.ino` STOPPED | The last solve stays in RAM until the next arming, so unplugging loses it | Commit at stop, apply later penalties as F_EDIT records |
| Major | `wokwi_ingest.py` `parse()` | Seq restarts at 1 on every Wokwi reset, and a log with two boots merges silently | Split on the boot banner, or reject a duplicate seq with different bytes |
| Major | `wokwi_ingest.py` gap handling | A gap keeps the oldest contiguous run and drops the newest | Keep the run ending at `max(seq)` |
| Minor | `sketch.ino` `onSync` | A long dump in ARMING/READY can overflow the 255 ms sample queue | Allow sync only in IDLE/STOPPED, count drops |
| Minor | `sketch.ino` queue | No acquire/release ordering between the two cores | Use `__atomic` load-acquire and store-release |
| Minor | sketch and PC | Averages span sessions | Team decision on per-session stats |
| Minor | `sketch.ino` `Wire.setClock` | 400 kHz exceeds a real DS1307 (the DS3231 design is fine) | Note only |
| Minor | `device.py` (sim) | `boot_id << 20` lacks a 12-bit mask and fails at boot 4096 | Mask with `& 0xFFF` on both sides |

## Changes after run 1, on 30-11-2026

The milestone of 30-11-2026 rebuilt the circuit and closed the blocker with the three firmware majors. Every number above still belongs to run 1; runs 2 to 6 follow in their own sections below.

| Finding | What landed | Commit |
|---|---|---|
| Blocker, `later()` on signed 32-bit stamps | Stamps are `int64_t`, `later()` and `laterOf()` are gone, and each edge comes from the sample that confirmed it | `b47a9cd` |
| Major, `ts` read at commit | Captured at the RUNNING to STOPPED transition | `b47a9cd` |
| Major, the last solve waits in RAM | Appended at the stop; a penalty chosen afterwards writes an `F_EDIT` record pointing at the stored seq | `b47a9cd` |
| Major, `wokwi_ingest.py` `parse()` seq restart | Closed 01-12-2026. A boot starts at the firmware banner, or at a repeated seq whose sixteen bytes differ, and each boot ingests under its own device id, so `(device_id, seq)` stays unique. Runs 2 and 3 concatenated gave 1 SQLite row before and 2 after | `073a701` |
| Major, `wokwi_ingest.py` gap handling | Closed 01-12-2026. Keeps the contiguous run ending at `max(seq)` and warns with the first kept seq and the number of earlier records skipped | `073a701` |
| Minor, `sketch.ino` `onSync` queue overflow | Closed 01-12-2026. The dump is refused outside IDLE and STOPPED, printing `# refused kind=sync reason=solve-in-progress state=<state>`, and the sampler's running drop count now closes the `# sync done` line as `sample_drops`. Covered by harness checks C13 to C15 | `88a9109` |
| Minor, the 1 kHz queue has no stated core owner | Open, and measured on 02-12-2026. The sampler releases with `__sync_synchronize()` at `sketch.ino:237` before publishing `qHead` at 238, while the drain reads `qHead` at 677 with no matching acquire. Both indices are `volatile`, which orders them against each other but not against the plain read of `queue[qTail]` at 678, so a compiler may hoist the sample out of the buffer above the test that guarded it. Neither end is pinned: the `esp_timer` callback takes its core from the SDK configuration and `loop()` from the Arduino default, so the handoff is correct today by placement rather than by design. The fix is one paired barrier in the drain, or pinning both ends and writing the pairing down. Giang owns `code/firmware/` and the Core 0 and Core 1 invariant in `code/AGENTS.md`, so the choice is his. Worth saying plainly in that handoff: the host harness cannot exercise this at all, because `harness.cpp` calls `sampleCb()` and the drain from one thread inside `main()`, so C1 to C18 pass identically before and after a barrier and the fix will be correct by argument rather than by measurement. One cheap instrument does measure it, namely compiling with `-S -O2` and reading the assembly around the drain loop to see whether the load of `queue[qTail]` still sits after the test of `qHead` | |
| Minor, the deck's state lamp has no hardware behind it | Open, and narrowed on 02-12-2026. The core-logic frame draws Haitay's five states with the `stackmat` TikZ pic, whose third argument is the lamp, and `checkpoint1.tex:242` captions it "Đèn đỏ: đang giữ; xanh: đủ 1,5 s; vàng: đang tính giờ". No lamp exists on the device, since `tab:bom` buys no LED, so the deck shows an indicator the built timer cannot produce. The fix worth having is the lamp itself rather than a reworded caption, because the Wokwi ESP32-S3 model already carries an RGB LED on GPIO 38, that pin is free in the current map, and one data line drives all three colours on a WS2812. Early DevKitC-1 boards may wire it to GPIO 48 instead [UNVERIFIED], so the real board decides the number. The lamp is the lead's call with Giang | |
| Minor, cross-session averages and the I2C clock | Open. The averages one waits on the team | |

The circuit changed with it. A full breadboard carries the parts, the two pads sit far apart, the three function buttons use the 6 mm part, and a sixth button on GPIO 18 drives both pad bits at once. The display follows the purchase table and is now a colour SPI panel, the `wokwi-ili9341` standing in for the ST7789 that Wokwi documents no part for. `AUTOPLAY` is commented out, so the pad trace is no longer scripted.

Three things only a run on the site can settle, and run 2 reports each one:

- The sketch compiles against the real Adafruit libraries on the ESP32 core. The local check built it with g++ against stub headers, which proves the C++ and the logic, not the library API.
- The ESP32-S3 header pins land in the breadboard holes that `diagram.json` names, and the four rail bridges at holes 25 and 26 match how Wokwi splits a full board.
- The 240 by 320 panel redraws fast enough at 4 Hz with dirty rectangles that the simulation keeps a usable speed.

## Run 2 results, 30-11-2026

Run 2 took this milestone's circuit to wokwi.com at about 16:12 +07, in a new ESP32-S3 project rather than the saved one, so the record of run 1 stayed intact. The lead then had it saved public at 16:26 +07 as **Haitay-IT4735**, https://wokwi.com/projects/482105817749335041, which is the link the deck and chapter 4 should carry. Verdict: **pass**. One solve ran from arming through sync with no scripted input, and `serial_run2.txt` holds the whole log of 34 lines.

| What | Result |
|---|---|
| Build with the real libraries | Compiled with Adafruit ILI9341, Adafruit GFX Library and RTClib, which the host g++ check could not cover; simulation speed 27 to 49 percent of real time |
| Presenter button | Holding GPIO 18 raised both pads in the same millisecond, armed at 1,500 ms, started the solve on release and stopped it on the next press |
| Timing | Solve 5,366 ms, both edges back-dated 2 ms from the sample that confirmed them |
| Commit at the stop | `seq 1` appended at the stop with CRC `ca3d`, ring 1 of 512 |
| Penalty after the commit | `+2` wrote `seq 2` as an edit record targeting seq 1, flags `0x11` |
| Sync | Resent both records, ending at `unsynced=0 head=2` |
| Ingest on the PC | 4 records parsed, 0 CRC failures, 2 new, 0 duplicates, and 1 row in SQLite holding 5,366 ms with penalty 1 and `edit_seq` 2 |
| Panel | `STOPPED S1 #2`, `5.36+2` in cyan, and `Last 7.36`, which is the solve plus the two second penalty |

That settles the three open details. The build works against the real libraries, the parts sit in the breadboard holes `diagram.json` names with every net behaving, and the panel keeps up at 4 Hz.

One rendering detail is worth recording, and run 3 settled it. During run 2 a screenshot of the Wokwi canvas showed the ILI9341 bezel black, while the part's own framebuffer held the drawn text, read back pixel by pixel from its canvas. Reloading the project cleared that: every frame of run 3 shows the panel drawing on the canvas itself, `READY S1 #0` with `GO!` and `STOPPED S1 #1` with `10.03`, and run 6 shows the same in `runs/20261202_run6/frames/f03.png` and `f06.png`. The black bezel was therefore a stale render inside one browser session, not a limit of the part. `presentation/figures/wokwi_display_v2.png` stays as the framebuffer at twice size, which remains the sharpest view of the panel.

## Run 4 results, 01-12-2026

Run 4 exists because the circuit changed after run 3. The drawing carried six wire crossings, five inside the orange SPI bundle and one where blue passed over purple, all caused by the module headers ordering their pins differently from J1. Reordering each bus inside the GPIOs it already used removes every crossing, so the display now reads `cs=14 dc=12 rst=13 sck=10 mosi=11` and the clock `sda=9 scl=8`. Since a changed circuit makes the earlier runs evidence for a circuit that no longer exists, the new one needed a run of its own. It took place at 21:19 +07 in the same public project **Haitay-IT4735**, loaded from commit `e0a196d`, and its log of 55 lines, `serial_run4.txt`, was retired on 02-12-2026, as "Files" records. Verdict: **pass**.

| What | Result |
|---|---|
| Upload matched the repo | Both editor models hashed against the pushed files and survived a reload: `sketch.ino` 27,778 chars `9ad0c458bbe9`, `diagram.json` 5,087 chars `9134fb120fb4` |
| Banner | `cs=14 dc=12 rst=13 sck=10 mosi=11`, `sda=9 scl=8`, panel `state=started`, CRC self-test `29b1` as expected |
| Arming | Two holds released at 1,067 ms and 467 ms, each refused with `why=released-before-1500ms`, before a third held to `ARMING->READY t=45935 why=held-1500ms` |
| Timing | Solve 6,598 ms, both edges back-dated 2 ms, `start=51802 stop=58400` |
| Commit at the stop | `seq 1` with CRC `bdbe`, ring 1 of 512 |
| Penalty after the commit | `+2` wrote `seq 2` as an edit record targeting seq 1, flags `0x11`, CRC `5ff2` |
| Sync | Resent both records, ending `unsynced=0 head=2 sample_drops=0` |
| Ingest on the PC | 4 records parsed, 0 CRC failures, 1 boot, 2 new and 2 acked, 1 row in SQLite holding 6,598 ms with penalty 1 and `edit_seq` 2 |
| Panel | Drew `6.59+2` in cyan with `Last 8.59` beneath, so the penalty arithmetic shows on the device as well as in SQLite. This row needed looking at the canvas, because `state=started` says only that the driver returned, never that a panel answered |

One consequence of run 4 stayed open until 02-12-2026. `writing/chapters/chap5.tex` carries the hardware pin table, and its rows give CS on GPIO 10, MOSI on 11, SCLK on 12, DC on 13 and RST on 14, with SDA on 8 and SCL on 9. That is the map the simulation used until today, so the old wiring was not arbitrary: it mirrored the board Giang is to build. Removing the crossings made the drawing tidier and the simulation different from the documented board, which matters because the deck shows this circuit as the circuit. Run 4 does prove the reorder is electrically free, since the ESP32-S3 routes SPI through a GPIO matrix and the panel drew normally on the new pins. So the question is only which document moves. Either `chap5.tex` adopts the new map, which costs one table edit and belongs to Giang as the owner of the hardware pin map, or the simulation returns to the documented map and keeps its six crossings. On 02-12-2026 the lead chose the first, and confirmed it at 01:57 +07 when the choice was questioned: `chap5.tex` adopts the new map, which closes the six rows that differed, GPIO 8, 9, 10, 12, 13 and 14 (an earlier count here said five).

Run 3's frames and video, which lived in `media/` until 02-12-2026, showed the wiring of run 3, so they pictured the crossed layout rather than the current one, and no recapture was owed for that. The lead settled the criterion on 02-12-2026: the clip has to show the core-logic frame of the deck, that a stored solve is safe, that the pad signal is handled, and that the happy path of use case 1 completes. A pin reorder and a status lamp change none of those four, so the clip remained valid evidence of what it claims. Run 6 then recorded the same use case 1 path on the current circuit, so under the lean rule run 3's media retired, as "Files" records.

Two further details are worth keeping. First, the refused holds are evidence rather than noise: they show the 1,500 ms gate rejecting a short touch twice in the same session that later accepts a proper one, which is the arming requirement working in both directions. They happened because the simulation ran at about half real time, so a two-second press of the presenter button reaches the firmware as roughly one second. Second, `sample_drops=0` across the whole run says the renumbered SPI bus costs the 1 kHz sampler nothing, which was the one risk in moving the panel onto different pins.

## Run 5 results, 02-12-2026

Run 5 exists to see the status lamp light, after the lead asked for the deck's lamp to be real rather than symbolic. It ran between 00:54 and 01:00 +07 in the public project, after loading commit `8d10f78` and before `bc46492` reported it, with the editor model hashed against the pushed file at 28,774 chars and `dc9a510274f5`. Verdict: **pass**, and the whole of it is the lamp.

| What | Result |
|---|---|
| Banner | `# pins ... sda=9 scl=8 lamp=38`, so the line is a complete GPIO map again |
| Build | Compiled with no diagnostic, so Wokwi's core accepts the `rgbLedWrite` branch |
| Lamp, five states | Dark at boot, red while BOTH was held, green once the 1.5 s hold was met, amber while timing, dark again at the stop |
| Solve | 4,301 ms, committed as `seq 1` with CRC `f219`, ring 1 of 512 |

Two notes on what this run does and does not record. Its evidence is the rendered LED read off the canvas, not a log line, because the board part is drawn as SVG rather than as a custom element, so nothing in the page reports the lamp's colour to a script. And no `serial_run5.txt` is kept, since the textual output repeats run 4 apart from the banner, and a near-duplicate log would add bytes rather than evidence. Run 6 later became the reference log for the serial grammar.

## Run 6 results, 02-12-2026

Run 6 exists because the lamp of run 5 and the pin decision of 02-12 left the backup clip and the reference log describing circuits that no longer exist. It ran from 01:24 to 01:35 +07 in the public project, whose editor models matched HEAD `dfdcfe5` before the start: `sketch.ino` 28,774 chars `dc9a510274f5`, `diagram.json` 5,087 chars `9134fb120fb4`. Nothing was saved on the site. Verdict: **pass**, and everything it produced sits in one dated bin, `runs/20261202_run6/`.

| What | Result |
|---|---|
| Banner | `sda=9 scl=8 lamp=38`, `cs=14 dc=12 rst=13 sck=10 mosi=11`, CRC self-test `29b1` as expected |
| Arming | Held from the edge at 17,185 ms to `ARMING->READY t=18685`, exactly 1,500 ms |
| Timing | Solve 10,035 ms (`10.03`), `start=19118 stop=29153`, every edge back-dated 2 ms |
| Commit at the stop | `seq 1` with CRC `ef39`, ring 1 of 512 |
| Penalty after the commit | `+2` wrote `seq 2` as an edit record, flags `0x11`, CRC `21a3`; the panel drew `10.03+2` with `Last 12.03` |
| Sync | Resent both records, ending `unsynced=0 head=2 sample_drops=0` |
| Guard | After SESSION, a 400 ms touch went `IDLE->ARMING->IDLE` with `why=released-before-1500ms` and wrote no record |
| Lamp | Read from the frames' pixels: off in f01 and f06 to f09 and f11, red in f02 and f10, green in f03, amber in f04 and f05 |
| Ingest on the PC | 4 records parsed, 0 CRC failures, 1 boot, 2 new and 2 acked, 1 row in SQLite |
| Clip | 11 frames at 2880x1530, each four native tiles taken while paused with every overlap at 0.000 difference; the 14.4 s MP4 matches each frame at 33.9 to 34.8 dB against at most 20.9 dB for a neighbour, except f04 and f05, two frames of the same running solve at 33.2 dB, which the panel crop still tells apart at 34.0 against 26.7 dB |

The solve reads 10,035 ms, the same figure as run 3, and the coincidence has a mechanism rather than a copy behind it. Both stops were pressed by the same page script when the toolbar clock reached start plus 10,000 ms, and the 35 ms is that script's polling plus the toolbar's refresh lag. The records still differ where they must, CRC `ef39` against run 3's `5bc2` and a `ts` two days later. The log equals the monitor byte for byte (SHA-256 `754ac8be…7dc2`, 51 lines), so running `code/sim/wokwi_ingest.py` on it reproduces the ingest row. The capture kit stayed in local scratch, which git ignores.

## Run 7 results, 02-12-2026

Run 7 answers the QA audit's blocker, row L3-7, which found that printing a record counted as the PC acknowledging it. The firmware now moves `lastAck` only on an `ACK <seq>` line read from the serial input, so the question is whether the ring really holds an unacknowledged record on the site rather than only in the host harness. It ran at about 03:40 +07 from commit `d903909`, with the editor model hashed against the pushed file at 30,578 chars and `76e7bdbf144a55d8`. Verdict: **pass**, on all four behaviours.

| What | Serial output |
|---|---|
| The dump frees nothing | `# sync resend=1 from=1 to=1 ring=1/512`, then `# sync done unsynced=1 head=1 sample_drops=0`. Before this change that line always read `unsynced=0` |
| The acknowledgement frees it | Typing `ACK 1` gave `# ack seq=1 unsynced=0 ring=1/512` |
| A repeat is refused | `# refused kind=ack reason=not-newer seq=1 last_ack=1` |
| A mistyped line is refused | `# refused kind=input reason=not-ack text=hello` |

The operator types the line into Wokwi's serial input and stands in for the PC, since the simulation gives the board no link to one. That substitution is the honest part of this run: it makes the simulation obey the invariant rather than assert it, and the refusals show that a wrong line cannot move the mark by accident.

## Files

- `Haitay/code/wokwi/sketch.ino`, `diagram.json`, `README.md`: synced with the browser copy that ran
- `Haitay/code/wokwi/runs/20261202_run6/`: the current run's bin, holding `serial_run6.txt` (51 lines), `frames/f01.png` to `f11.png` and `haitay_uc1_run6.mp4`
- Moved on 02-12-2026, once run 6 covered the current circuit: `serial_run1.txt` to `serial_run3.txt` became `code/sim/test/fixtures/20261113_run1.txt`, `20261130_run2.txt` and `20261130_run3.txt`, because `ingest_multi_boot.py` checks multi-boot ingest on real logs
- Retired the same day under the lean rule: `ingest_run1.txt`, `serial_run4.txt` and run 3's `media/`. The commit before this one holds them all under their old names
- `Haitay/presentation/figures/wokwi_circuit_v2.png`, `wokwi_display_v2.png`: the circuit and the panel of run 2
- `Haitay/writing/figures/wokwi_circuit.png`, `wokwi_serial.png`

## Share link

The orchestrator session saved the project as public at 08:31 +07, loading `sketch.ino` and `diagram.json` from the pushed repo (commit 0bdae61): https://wokwi.com/projects/480535692769291265. The page loads without sign-in (HTTP 200).

## LaTeX for chapter 4

```latex
Để kiểm tra luồng dữ liệu từ đầu đến cuối trước khi có phần cứng, nhóm chạy firmware trên trình mô phỏng Wokwi với bo ESP32-S3, màn hình OLED SSD1306 và đồng hồ thời gian thực DS1307 (Hình~\ref{fig:wokwi-circuit}).
Vì Wokwi không mô phỏng cảm biến điện dung và BLE, hai pad được thay bằng nút nhấn, còn mỗi bản ghi 16 byte có CRC được in ra cổng nối tiếp dưới dạng dòng \texttt{REC}.
Do công cụ trình duyệt không giữ được hai phím cùng lúc, tín hiệu pad của sáu lượt giải được sinh theo kịch bản với thời lượng biết trước, trong khi nút phạt +2 và nút đồng bộ được bấm thật.
Máy trạng thái, bộ lọc nhiễu và phép đo thời gian là bản chuyển sang C++ của lõi định thời đã kiểm thử bằng Python, nên thời gian đo được khớp kịch bản đến từng mili giây.
Sau khi đồng bộ, nhật ký có 12 dòng \texttt{REC} gồm sáu bản ghi và sáu bản gửi lại; cả 12 dòng đều đúng CRC, và sáu bản ghi duy nhất đi qua \texttt{PcService.sync} thành đúng 6 hàng trong SQLite (Hình~\ref{fig:wokwi-serial}).
Ao5 tính trên thiết bị và Ao5 tính lại trên PC từ cơ sở dữ liệu cùng bằng 3,30~s, nhờ đó chuỗi cảm biến, giao thức và cơ sở dữ liệu được kiểm chứng trọn vẹn.

\begin{figure}[htbp]
    \centering
    \includegraphics[width=0.92\textwidth]{figures/wokwi_circuit.png}
    \caption{Mạch Haitay trên Wokwi: ESP32-S3, OLED hiển thị lượt cuối 4,42~s (2,42~s cộng phạt +2) và Ao5 3,30~s}
    \label{fig:wokwi-circuit}
\end{figure}

\begin{figure}[htbp]
    \centering
    \includegraphics[width=0.78\textwidth]{figures/wokwi_serial.png}
    \caption{Cổng nối tiếp Wokwi: phạt +2, Ao5 trên thiết bị và sáu dòng \texttt{REC} gửi lại khi đồng bộ}
    \label{fig:wokwi-serial}
\end{figure}
```

## Public project

https://wokwi.com/projects/480535692769291265 (saved public 13-11-2026 08:31 +07, loads without sign-in)
