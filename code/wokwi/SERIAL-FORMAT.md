# Serial format

## Overview

Everything the board says during a run travels over one serial port, and a reader should never have to guess what a line means. Two shapes carry the whole conversation: the payload lines that hold a stored result, and the commentary lines that explain how the board reached it. A viewer sees a readable story, while a program sees a strict grammar it can parse in a single pass.

## The two shapes

Because the ingest script must pick records out of a human-readable log, the grammar keeps them apart by their very first byte.

| Shape | Pattern | Meaning |
|---|---|---|
| Record | `REC <32 lowercase hex chars>` | One 16-byte log record, exactly as it sits in the ring |
| Comment | `# <kind> <key>=<value> ...` | Everything else: boot metadata, state, edges, notes |

Since `code/sim/wokwi_ingest.py` matches `^REC ([0-9a-fA-F]{32})\s*$` and ignores every other line, the `# ` prefix guarantees that new commentary never reaches the parser. Values hold no spaces, so a reader can split a comment line on whitespace and then on the first `=`. The whole log is ASCII with no diacritics, which keeps it safe on a Windows console at cp1252.

The one kind that breaks the key-value habit is `note`, whose payload is a plain English sentence giving the reason behind the preceding line.

## Boot banner

Once the board powers up it declares what it is, what it is wired to, and what it believes about time, before any solve can confuse the picture. A reader who joins a log halfway can scroll back to this block and reconstruct the whole configuration.

| Kind | Example | Carries |
|---|---|---|
| `fw` | `# fw name=haitay-wokwi version=0.2.0 recfmt=1 device=HT-WOKWI` | Firmware name and version, record format version, device id |
| `pins` | `# pins padL=4 padR=5 both=18 select=15 session=16 sync=17 sda=9 scl=8 lamp=38` | The complete GPIO map; `select` is the button labelled PENALTY in `diagram.json`, named after the control that cycles OK, +2 and DNF, and `lamp` is the on-board WS2812 that shows the clock state |
| `ring` | `# ring slots=512 bytes=8192 rec_bytes=16 head=0 unsynced=0` | Log capacity in slots and bytes, plus occupancy at boot |
| `clock` | `# clock source=DS1307 set=yes unix=1794557628` | Clock source and whether it holds a real date (`set=no unix=0` otherwise). On Wokwi the DS1307 starts from the computer's +07 wall time read as UTC, so `unix` and every record's `ts` run 25,200 s ahead of Unix time: run 6's seq 1 carries `ts=1796175058`, which reads 02-12 01:30:58 as UTC, inside that run's +07 window of 01:24 to 01:35. Averages use `time_ms` and never `ts`, so this misdates records without mistiming them, and on hardware the PC's `SET_TIME` supplies true UTC |
| `build` | `# build autoplay=off both_button=on debounce=3 arm_ms=1500 sample_hz=1000 queue=256 clock_bits=64` | Compile-time flags and the timing constants they fix |
| `crc` | `# crc selftest=29b1 expect=29b1 result=OK` | CRC-16/CCITT-FALSE check value over `123456789` |
| `display` | `# display kind=ili9341 bus=spi cs=14 dc=12 rst=13 sck=10 mosi=11 w=240 h=240 state=started` | The panel that was compiled in, its bus and pins, and the drawing area |

The firmware builds for either panel, and the `display` line always names the one that was compiled in. Building with `-DDISPLAY_SSD1306` returns to the monochrome screen of 13-11-2026 and the line reads `# display kind=ssd1306 bus=i2c addr=0x3c w=128 h=64 state=ok`. The colour panel reports `state=started` rather than `state=ok`, because its driver returns nothing from `begin()` and so cannot confirm that a panel answered.

A fresh board with no real date adds one note, because an operator should know why the stored stamps look unfamiliar:

```
# clock source=DS1307 set=no unix=0
# note records carry TIME_UNSET until the PC sends SET_TIME, which the PC converts at sync
```

## Two boots in one file

Running the demo twice and pasting both monitor dumps into one file is the obvious thing to do, and the banner is what makes it safe. On Wokwi the ring lives in RAM rather than in flash, so a reset restarts `seq` at 1 and the same number then names two different solves. The parser reads the banner as a boundary and treats each run separately, which keeps both.

| Situation | What `code/sim/wokwi_ingest.py` does |
|---|---|
| One banner, one run | Ingests under device id `HT-WOKWI`, exactly as before |
| Two or more banners | Reports `boots detected: N` and ingests each boot under `HT-WOKWI-b1`, `HT-WOKWI-b2` and so on, so the PC's `(device_id, seq)` key stays unique |
| A repeated `seq` whose 16 bytes are identical | Treats it as the resend a sync produces and keeps one copy |
| A repeated `seq` whose bytes differ, with no banner between | Starts a new boot there, which is what a dump pasted without its header looks like |
| A gap in `seq` | Keeps the contiguous run ending at the highest `seq` and warns how many earlier records it skipped |

Keeping the newest run after a gap matters because the solves a user just made are the ones they came to see. A hole in the sequence stalls the PC's resume logic, so exactly one run can be ingested, and the warning names both the first kept `seq` and the number dropped.

```
records parsed: 8
CRC failures: 0
boots detected: 2
note: seq restarts at 1 on every Wokwi reset, so each boot is ingested under its own device id and no run overwrites another
boot 1 (HT-WOKWI-b1) seq 1-2: sync: new 2, dup 0, bad frames 0, acked 2
boot 2 (HT-WOKWI-b2) seq 1-2: sync: new 2, dup 0, bad frames 0, acked 2
rows in SQLite: 2
```

`code/sim/test/ingest_multi_boot.py` holds twelve checks over this behaviour, including the two real logs concatenated and a synthetic gap.

## One solve, line by line

Each solve reads as a short narrative: the hands land, the hold matures, one hand lifts, both hands land again, and the result reaches the ring. Stamps are milliseconds since boot, so any two lines in a run subtract cleanly.

| Kind | Example | Carries |
|---|---|---|
| `edge` | `# edge pad=L dir=on t=1231 raw=1233 back=2` | Pad, direction, the back-dated instant `t`, the sample that confirmed it (`raw`), and the correction in ms |
| `state` | `# state IDLE->ARMING t=1233 at=1231 why=both-pads-on` | The transition, the wall-clock ms it was decided, the instant it is dated to, and the trigger |
| `solve` | `# solve ms=2870 text=2.87 start=2900 stop=5770` | Measured duration in ms and in display form, with both endpoints |
| `penalty` | `# penalty seq=1 value=+2 via=edit` | Which stored solve changed, to what, and by which mechanism |
| `commit` | `# commit seq=1 kind=solve target=0 crc=d1a9 ts=1794557628 flags=0x00 ring=1/512 unsynced=1` | Sequence number, CRC, record timestamp, flags, ring occupancy, records awaiting the PC |
| `ao` | `# ao n5=- n12=- n100=-` | Ao5, Ao12 and Ao100 recomputed on the device after every commit |

The `why` field names the trigger in five words at most:

| `why` | Transition it explains |
|---|---|
| `both-pads-on` | `IDLE->ARMING`, `RUNNING->STOPPED`, `STOPPED->ARMING` |
| `released-before-1500ms` | `ARMING->IDLE` |
| `held-1500ms` | `ARMING->READY` |
| `first-pad-off` | `READY->RUNNING` |
| `session-button` | `STOPPED->IDLE` |

A complete nominal solve, from a quiet board to a stored record, reads like this:

```
# edge pad=L dir=on t=1231 raw=1233 back=2
# edge pad=R dir=on t=1240 raw=1242 back=2
# state IDLE->ARMING t=1242 at=1240 why=both-pads-on
# state ARMING->READY t=2740 at=2740 why=held-1500ms
# edge pad=L dir=off t=2900 raw=2902 back=2
# state READY->RUNNING t=2902 at=2900 why=first-pad-off
# edge pad=R dir=on t=5768 raw=5770 back=2
# edge pad=L dir=on t=5770 raw=5772 back=2
# state RUNNING->STOPPED t=5772 at=5770 why=both-pads-on
# solve ms=2870 text=2.87 start=2900 stop=5770
REC 01000000360b0000bcc6f66a0100a9d1
# commit seq=1 kind=solve target=0 crc=d1a9 ts=1794557628 flags=0x00 ring=1/512 unsynced=1
# ao n5=- n12=- n100=-
```

Reading `back=2` on every edge shows the debounce working as designed: the sample that confirmed the edge arrived two milliseconds after the edge itself, and the record keeps the earlier instant.

## Penalties after the fact

A solve reaches the ring at its stop, which means a penalty decided a moment later arrives too late to join the original bytes. The board therefore appends a second record that points back at the first, and both the device and the PC apply the newest edit when they compute an average.

```
# penalty seq=1 value=+2 via=edit
REC 0200000001000000bcc6f66a0111c0eb
# commit seq=2 kind=edit target=1 crc=ebc0 ts=1794557628 flags=0x11 ring=2/512 unsynced=2
# ao n5=- n12=- n100=-
```

An edit record keeps the 16-byte layout: `time_ms` carries the target sequence number rather than a duration, and `flags` sets bit 4 (`F_EDIT`) beside the penalty bits. The field `via=edit` marks that path. The rarer `via=hold` appears only while a full ring still refuses the solve itself, in which case the penalty rides along with the record when it finally commits.

## Sync, session and refusal

Three further kinds cover the buttons an operator presses and the three ways the board declines an action. Each refusal names its reason in one token, so a demo script can show exactly which limit was reached.

| Kind | Example | Meaning |
|---|---|---|
| `sync` | `# sync resend=6 from=1 to=6 ring=6/512` | A sync began, resending every record the PC has not acknowledged |
| `sync` | `# sync done unsynced=6 head=6 sample_drops=0` | The resend finished. `unsynced` is what the PC has still not acknowledged, so after a dump it is unchanged, and the running count of 1 kHz samples ever dropped |
| `ack` | `# ack seq=6 unsynced=0 ring=6/512` | The PC acknowledged every record up to `seq`, so those slots may now be reused |
| `session` | `# session no=2 head=6` | A new session started; later records carry the new session byte |
| `refused` | `# refused kind=solve reason=log-full ring=512/512 unsynced=512` | The ring holds 512 unsynced records, so the solve waits for a sync |
| `refused` | `# refused kind=edit reason=log-full target=512` | The same limit blocked a penalty edit |
| `refused` | `# refused kind=sync reason=solve-in-progress state=RUNNING` | Dumping the log blocks the sample drain, so a sync is allowed only in IDLE and STOPPED |
| `refused` | `# refused kind=sample reason=queue-full drops=3` | The 1 kHz queue overflowed because the main loop stalled past 255 ms |

## The one line the device reads

Everything above is output. The port carries exactly one input line, and it exists because the device may free a stored record only once the PC has committed it, never merely because the record was printed.

| Line | Meaning |
|---|---|
| `ACK <seq>` | Every record up to `seq` is committed on the PC, so the device may reuse those slots |

A `seq` past the newest record means all of it. An `ACK` no newer than the last one is refused with `# refused kind=ack reason=not-newer`, and any other line with `# refused kind=input reason=not-ack`, so a mistyped line never moves the mark. In the simulation the operator types `ACK 2` into the serial monitor and stands in for the PC, which Wokwi gives the board no link to; on hardware the PC sends the same line over Bluetooth LE after its SQLite commit.

## Notes

The log explains itself rather than leaving a reader to infer intent from a stamp. A note always follows the line it justifies, holds one short English sentence, and never carries a value a program needs. Because the colour panel is a compile-time choice, the first note below reaches the log only on the ILI9341 branch, and the clock note shown earlier joins the list whenever the date is unset.

```
# note the panel redraws one changed line at a time, so a colour frame never delays the pads
# note hold GPIO18 to drive both pads at once, so one hand can run the whole demo
# note a solve commits at the stop, so unplugging the board never loses it
# note the ring keeps every unsynced record, so press Dong bo (GPIO17) to free slots
# note printing the log blocks the sample drain, so the dump waits for the solve to end
```

## Record bytes

The payload line is the contract shared with `code/sim/haitay/proto.py`, and it has not moved since run 1 of 13-11-2026. Sixteen little-endian bytes become thirty-two lowercase hex characters after the four-character prefix `REC `.

| Offset | Size | Field | Note |
|---|---|---|---|
| 0 | 4 | `seq` | Monotonic from 1; zero marks an empty slot |
| 4 | 4 | `time_ms` | Solve duration, or the target seq on an edit record |
| 8 | 4 | `ts` | Unix seconds, or `(boot_id << 20) \| uptime_s` while the clock is unset |
| 12 | 1 | `session` | Session number, 1 to 255 |
| 13 | 1 | `flags` | Bits 0 to 1 penalty, bit 2 `TIME_UNSET`, bit 3 `DELETED`, bit 4 `EDIT` |
| 14 | 2 | `crc16` | CRC-16/CCITT-FALSE over bytes 0 to 13 |

Decoding the example above gives `seq=1`, `time_ms=2870`, `ts=1794557628`, `session=1`, `flags=0x00`, `crc=0xd1a9`, which is exactly what the `commit` line reports beside it. Any reader can therefore check a record against its own commentary without running a tool.
