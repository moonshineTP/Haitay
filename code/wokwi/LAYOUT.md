# Wokwi layout

This file explains where every part of `diagram.json` sits and why. The circuit is built like a bench prototype: the ESP32-S3 board is plugged into a full breadboard, the display and the clock sit above it, and the two pads sit far apart on either side, like a Stackmat. Three function buttons form a row underneath, and the presenter button waits alone in the bottom-right corner.

## Placement

Since the ESP32-S3 DevKitC-1 carries every used GPIO on its left header (J1), the board is rotated 270 degrees so that J1 lies along row `i` and faces the parts below. The ids follow `BOM-MAP.md`, so both files name the same parts.

| Part | id | top | left | rotate | Why there |
|---|---|---|---|---|---|
| Full breadboard | `bb1` | 0 | 0 | 0 | Origin of the layout; its four rails carry 3V3 and ground |
| ESP32-S3 DevKitC-1 | `esp` | -30.35 | 156.47 | 270 | Straddles the centre gap, J1 in row `i` and J3 in row `b`, columns 9 to 30, leaving row `j` free below each pin |
| TFT, ILI9341 standing in for the ST7789 | `lcd1` | -311.2 | 283.4 | 0 | Above the board, near the centre of the whole diagram; VCC, GND and LED drop straight onto the top rails in columns 33, 34 and 40 |
| RTC, DS1307 standing in for the DS3231 | `rtc1` | -105.23 | 482.72 | 270 | Right of the display, pins turned toward the board; GND and 5V drop onto the top rails in columns 51 and 52 |
| PAD L | `btn1` | 80 | -110 | 0 | Far left at mid height, mirroring PAD R |
| PAD R | `btn2` | 80 | 690 | 0 | Far right at mid height, mirroring PAD L |
| PENALTY | `btn3` | 310 | 185 | 0 | First of the function row under the board |
| SESSION | `btn4` | 310 | 275 | 0 | Middle of the function row |
| SYNC | `btn5` | 310 | 365 | 0 | Last of the function row |
| BOTH PADS | `btn6` | 300 | 690 | 0 | Bottom-right corner, at least 90 px from any other part |

The SSD1306 OLED left the canvas on 30-11-2026 because the purchase table names a colour SPI TFT, and `sketch.ino` now drives the ILI9341 by default. The ILI9341 stays unrotated, since its header already faces the board and a turn would also turn the drawn image.

The top-left corner, where Wokwi draws its own overlay, holds no part: the nearest one is PAD L, about 390 px below the top edge. The three function buttons are the 6 mm part from the BOM, while the pads and BOTH keep the 12 mm part because the presenter clicks them.

## Power and rails

Power enters the board once and spreads along the rails, so no part grounds to an ESP pin.

| Wire | From | To | Purpose |
|---|---|---|---|
| Red | `esp:3V3.1` | `bb1:bp.6` | The single 3V3 entry, straight down in column 9 |
| Black | `esp:GND.1` | `bb1:bn.24` | The single ground entry, straight down in column 30 |
| Red, black | `bp.48`, `bn.49` | `tp.48`, `tn.49` | Bottom rails feed the top rails at the right end |
| Red, black | rail hole 25 | rail hole 26, on all four rails | Wokwi's full board appears to split each rail between holes 25 and 26, judging by public diagrams that bridge exactly there |

Each part then grounds to a rail hole of its own. PAD L uses `tn.1` and PAD R uses `tn.50`. The display uses `tn.27`, the RTC `tn.41`, and BOTH `bn.50`. The three function buttons share `bn.11`: their ground wires join under the labels and climb to the rail in column 15, between the PAD R wire and the PENALTY wire.

## Wire colour code

One colour marks one kind of signal, so a reader can trace a function without hovering.

| Colour | Meaning | Wires |
|---|---|---|
| Black | Ground | Every GND, including rail bridges |
| Red | 3V3 | Power entry, rail bridges, module VCC, display backlight |
| Blue | I2C SDA | GPIO 9 to `rtc1:SDA` |
| Purple | I2C SCL | GPIO 8 to `rtc1:SCL` |
| Green | Pad signal | GPIO 4 to PAD L, GPIO 5 to PAD R, GPIO 18 to BOTH, since BOTH drives the same pad bits |
| Yellow | Function button | GPIO 15, 16, 17 |
| Orange | SPI | GPIO 10 SCK, 11 MOSI, 12 D/C, 13 RST, 14 CS |

## Keyboard map

Click the canvas once so it holds keyboard focus, then each key presses its button for as long as it is held.

| Key | Label | GPIO | Button colour |
|---|---|---|---|
| `a` | PAD L | 4 | green |
| `l` | PAD R | 5 | green |
| `1` | PENALTY | 15 | yellow |
| `2` | SESSION | 16 | blue |
| `3` | SYNC | 17 | white |
| `b` | BOTH PADS | 18 | red |

Holding `b` for 1.5 s arms the timer, releasing it starts a solve, and pressing it again stops the solve, so one mouse or one key runs a full demo.

## Routing

Every wire leaves J1 downward and runs in its own horizontal lane under the board, 8 px apart from y 218 to y 298. Within a bundle the rightmost J1 pin takes the shallowest lane, so the wires nest like the arcs of a rainbow: SPI on top, then I2C, BOTH, and the function staircase. PAD L leaves to the left, and PAD R takes the long cable around the bottom and up the right side, as a real pad cable would.

Because a flat ribbon cannot flip over without a crossing, nested wires stay apart only when the pin order on J1 mirrors the module header. Hence the pin map of 01-12-2026 reorders each bus inside the GPIOs it already used, which took the drawing from 6 crossings to none.

| Bus | Module header, left to right | J1, left to right | Before 01-12-2026 |
|---|---|---|---|
| SPI | CS, RST, D/C, MOSI, SCK | 10 SCK, 11 MOSI, 12 D/C, 13 RST, 14 CS | 10 CS, 11 MOSI, 12 SCK, 13 D/C, 14 RST, with 5 crossings |
| I2C | SDA, SCL | 8 SCL, 9 SDA | 8 SDA, 9 SCL, with 1 crossing |

The rejected alternative kept the Arduino defaults and their 6 crossings. The remap moves SCK from its direct IO MUX pin onto the GPIO matrix, whose delay mainly limits reads, and the panel never reads back since MISO stays off. The bus labels in `writing/chapters/chap5.tex`, SPI2 on GPIO 10 to 14 and I2C0 on GPIO 8 and 9, hold unchanged.

No wire crosses another, and no wire passes over a part. GPIO 6 (column 14) stays free for the MPR121 IRQ, which has no Wokwi part; the MPR121 would join SDA and SCL beside the RTC.

## Geometry basis

The positions come from measured geometry, not from dragging in the editor, so a later edit can reuse the same numbers.

| Item | Source | Value |
|---|---|---|
| ESP pins | `wokwi-boards/boards/esp32-s3-devkitc-1/board.json` | mm times 3.7795 px; rotation about the element centre |
| Button, RTC, display pins | `wokwi-elements` pin tables | 12 mm button 67.3 x 45.4 px, 6 mm button 28 x 22.7 px |
| Breadboard holes | Fitted from about 20 public diagrams with plugged parts | Column c at x = 14.9 + 9.6c; rows `a` to `e` at y 49.2 to 87.6, `f` to `j` at 116.4 to 154.8 |
| Breadboard rails | Same fit | `tp` 12.6, `tn` 22.2, `bp` 184.8, `bn` 194.4; rail hole k in column k + 2 + floor((k-1)/5) |

Every signal wire starts at an ESP pin, not at a breadboard hole, so the circuit stays electrically correct even if the board is nudged on the site. The `$bb` entries record the 44 header pins as plugged into their holes, exactly as the editor would.

## Checks run

`scripts/wokwi_layout.py` holds the geometry above, reads the pin map from the `PIN_*` constants of `sketch.ino`, and rebuilds `diagram.json` from both, so the drawing cannot drift from the firmware. Run `python -I scripts/wokwi_layout.py --write` from `Haitay/` after any move or pin change. Without `--write` it only checks, and it exits 1 on a problem or when the file on disk differs from what it would write.

| Check | Result on 01-12-2026 |
|---|---|
| `json.load` | Loads: 10 parts, 78 connections |
| Every endpoint names an existing part and a valid pin or hole | Pass |
| Each GPIO carries one wire, and every `PIN_*` of the sketch is wired | Pass: 4, 5, 8 to 18 once each. `PIN_LAMP` on GPIO 38 is exempt and the generator says so, because it drives `rgb1`, the WS2812 belonging to the board model, which no wire reaches |
| Bounding boxes, labels included | No overlap |
| Wire crossings | None |
| Wires over a foreign part | None |
| Labels | ASCII English, keys `a`, `l`, `1`, `2`, `3`, `b` |
| Host harness `code/sim/test/core-logic-check/check.py` | 18 of 18 pass, both display branches |

## Confirmed on the site

Runs 2 and 3 on wokwi.com settled the three details that only the browser could show, so this section records evidence rather than questions. `RESULTS.md` carries the same facts under "Run 2 results" and "Changes after run 1".

| Detail | Evidence | If a part moves later |
|---|---|---|
| ESP pins in holes | Run 2, 30-11-2026 at about 16:12 +07: `diagram.json` loaded as written, and every net carried its signal through a full solve. Run 6 frame `runs/20261202_run6/frames/f03.png` shows the header seated on rows `b` and `i` | Shift `esp` top or left by a few px; the wires start at ESP pins, so they follow |
| Rail bridges at holes 25 and 26 | Run 2: the display and the clock drew power from the top rails, a path that runs through the bottom bridges and the right-end feed | Keep all four bridges; the top pair also carries the ground of PAD L |
| 6 mm labels | Run 6 frames `runs/20261202_run6/frames/f03.png` and `f06.png`, as in run 3 before them: PENALTY, SESSION and SYNC read cleanly beside the red BOTH PADS | The 90 px spacing already fits the longest label |
| Status lamp on GPIO 38 | Run 5, 02-12-2026 between 00:54 and 01:00 +07: the banner reads `lamp=38`, and the board's own `rgb1` showed dark at boot, red while BOTH was held, green once the 1.5 s hold was met, amber while timing and dark again at the stop, with a 4.301 s solve committed at CRC `f219`. The evidence is the rendered LED rather than a log line, so it was read off the canvas | The lamp needs no diagram entry, since `rgb1` belongs to the board model; only `PIN_LAMP` moves |
| Pin map of 01-12-2026 | Run 4, 01-12-2026 at 21:19 +07, whose log commit `dfdcfe5` still holds: the banner reads `cs=14 dc=12 rst=13 sck=10 mosi=11` and `sda=9 scl=8`, the panel draws `6.59+2` with `Last 8.59` beneath it rather than only reporting `state=started`, and one solve of 6.598 s, a late +2 and a sync all pass with `sample_drops=0`. Run 6's `runs/20261202_run6/serial_run6.txt` repeats the same banner | The buses are free to move again; only the wire ends and two lines of `sketch.ino` change |

The pin map of 01-12-2026 moves only wire ends and two lines of `sketch.ino`, so the three earlier rows still hold, and run 4 confirms the new buses end to end. The panel's D/C and RST now sit on GPIO 12 and 13, which are exactly the Arduino variant's own SCK and MISO, so `setup()` still claims the bus with `SPI.begin(SCK, -1, MOSI, CS)`; the call is what keeps MISO off GPIO 13, so it stays whatever the map becomes.
