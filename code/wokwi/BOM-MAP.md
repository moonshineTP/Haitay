# BOM to Wokwi map

Because the simulation should show what the team will buy, this file maps every row of Table `tab:bom` in `writing/chapters/chap3/preop.tex`, plus the BN16HF flat buttons, to a Wokwi part. Each row names the real part, the closest stand-in, or the reason nothing fits. Sessions that place parts, write firmware or caption slides read their facts here. Every part string was checked on docs.wokwi.com or in the wokwi-boards repository on 30-11-2026 and 01-12-2026.

## Mapping table

Since docs.wokwi.com documents no ST7789, DS3231 or MPR121 part, three rows use stand-ins, and the MPR121 and the printed case have no part at all. An exact ST7789 board does live in the wokwi-boards repository [S13], and the rows under the display record it beside the OLED fallback. The pin column follows `sketch.ino` and `diagram.json` as reordered in commit `e0a196d`, while chap5's pin table still shows the earlier map, and every pin in it exists on the ESP32-S3-DevKitC-1 board definition [S4].

| BOM item (preop.tex) | Qty in `tab:bom` | Wokwi part type | Attrs that matter | Pins (ESP32-S3) | What the stand-in changes |
|---|---|---|---|---|---|
| Bo phát triển ESP32-S3 | 3 | `board-esp32-s3-devkitc-1` | none; `flashSize` accepts "2" to "32", default "4" [S3] | all below; rails `3V3.1`, `GND.1` | Same chip family. Wokwi's S3 peripheral table marks Bluetooth as unsupported and lists no touch sensor [S3]. |
| Màn hình TFT IPS 1,54 inch ST7789, 240x240, SPI | 2 | `wokwi-ili9341` (stand-in, placed) | none; `flipHorizontal`, `flipVertical`, `swapXY` default "" [S1] | SCK 10, MOSI 11, D/C 12, RST 13, CS 14, VCC and LED to rail `tp`, GND to rail `tn`, MISO open | Another controller at 240x320 and 2.8 inch [S1], so the sketch draws inside a 240x240 window. Each text line redraws only its own rectangle, which keeps the timing path off the display (`code/AGENTS.md`). RST and LED are cosmetic in simulation [S1]. |
| Same TFT, fallback build | 2 | `board-ssd1306` | `i2cAddress` "0x3c", the default [S15] | SDA 9, SCL 8, VCC 3V3.1, GND | Monochrome 128x64 on I2C [S15], kept behind the `-DDISPLAY_SSD1306` build flag in `sketch.ino`. Placing it also brings `Adafruit SSD1306` back into `libraries.txt`. |
| Same TFT, exact-match option | 2 | `board-st7789` [S13] | none in the board file | SCL 10, SDA (MOSI) 11, DC 12, RST 13, CS 14, VCC and BL to 3V3.1, GND | The real 240x240 1.54-inch panel, driven by `Adafruit_ST7789` in simulation and hardware alike. It runs a one-author community chip with 0 stars, where DISPON, INVON and COLMOD are no-ops and BL is unimplemented [S14]. Native `wokwi-ili9341` stays placed as the safer SPI part. |
| Phân vùng flash 12 KB trong module | 3 | none (lives inside the board) | `flashSize` on the board part [S3] | none | The sketch keeps the same 16-byte record and `(seq - 1) mod N` slot rule in a RAM ring of 512 slots, the unsynced capacity of N4, where the real ring has 768. The 4 KB sector erase path therefore runs only on hardware. |
| Module DS3231 kèm pin CR2032 | 2 | `wokwi-ds1307` (stand-in) | `initTime`: "now" (default), "0" or an ISO 8601 string [S2] | SDA 9, SCL 8, 5V pin to rail `tp`, GND to rail `tn`; SQW open | Same I2C address 0x68 [S2]. The ±2 ppm accuracy and the coin cell stay off-screen, while `initTime: "0"` starts at 2000-01-01 and exercises the clock-unset flag. |
| Module MPR121 | 2 | none | n/a | would use SDA 9, SCL 8, IRQ 6 | Docs search finds no MPR121 part [S5]. A custom chip through the Chips API I2C interface could emulate it [S6], so the pushbutton pads carry the pad branch for now. |
| Lá đồng (two pads per set) | 3 sets (shared row) | `wokwi-pushbutton` x2 (stand-in) | `key` "a" and "l", `label`, `color`; `bounce` left on [S7] | PAD_L 4, PAD_R 5, other contact to GND, `INPUT_PULLUP` | Pressed means touched. Wokwi bounces each press 10 to 100 times over about 1 ms [S7], so the debounce path still runs. |
| Dây | 3 sets (shared row) | `connections` entries | n/a | n/a | Wires exist only as diagram connections, and most of them land on breadboard rails. |
| Ba nút nhấn, nút lõm 6 mm | 3 sets (shared row) | `wokwi-pushbutton-6mm` x3 | `label` and `color` are properties of the element [S16]; `key` and `bounce` hold because the docs give the 6 mm part the same function and pinout as `wokwi-pushbutton` [S8] | PENALTY 15 (`PIN_SELECT` in `sketch.ino`, `select=15` in the serial log), SESSION 16, SYNC 17, other contact to GND | A faithful match: a 6 mm tactile switch with the same pinout [S8]. |
| Vỏ in 3D | 2 | none | n/a | n/a | A physical print with no Wokwi counterpart. |
| Nút bấm bệt BN16HF (paragraph after `tab:buyorder`) | 6, outside `tab:bom` | `wokwi-pushbutton` x2, the same two pad parts | as for the pads | PAD_L 4, PAD_R 5 | A faithful model of the safety tier, since both are momentary switches to a pulled-up GPIO. The 16 mm metal flat head and its press force sit outside the model. |
| BOTH (simulation aid) | no BOM row | `wokwi-pushbutton` | `key` "b", `label` "BOTH PADS" | BOTH 18, other contact to GND | Presenter button: holding it drives both pads, so one hand runs the demo (`PIN_BOTH` in `sketch.ino`). It exists only in the simulation. |
| Breadboard | no row in `tab:bom`, though chap5 builds the prototype on one ("bo mạch cắm", line 9) | `wokwi-breadboard` | none | the board sits in its holes; `3V3.1` feeds rail `bp` and `GND.1` rail `bn`, and jumpers carry both to the top rails `tp` and `tn` (`diagram.json`) | Wokwi lists the breadboard in standard, half and mini sizes [S9]. Every module draws power from a rail, so the drawing follows the breadboard build of chap5. |
| Đèn trạng thái (the lamp drawn in `presentation/checkpoint1.tex`, lines 225 to 242) | no row in `tab:bom` | on-board `rgb1` of `board-esp32-s3-devkitc-1`, type `ws2812` [S4] | none; colours live in `LAMP_RGB` in `sketch.ino` | DI on GPIO 38 in Wokwi's board model [S4]; some board revisions use GPIO 48 [UNVERIFIED], so Giang reads the bought board | The lamp costs no part, because it sits on the dev board. It shows the clock state only: red while the hands hold, green once the 1.5 s hold is met, yellow while timing, dark when idle or stopped (`presentation/AGENTS.md`). Inside the printed case it needs a window or a light pipe. |

## Parts block

Since `wokwi-layout` owns placement, every `top` and `left` below is `0`. Apart from `top`, `left` and `rotate`, the array matches the placed `diagram.json` part for part, ids and colours included. Labels follow the orchestrator's rule of ASCII English text.

```json
{
  "parts": [
    { "type": "wokwi-breadboard", "id": "bb1", "top": 0, "left": 0, "attrs": {} },
    { "type": "board-esp32-s3-devkitc-1", "id": "esp", "top": 0, "left": 0, "attrs": {} },
    { "type": "wokwi-ili9341", "id": "lcd1", "top": 0, "left": 0, "attrs": {} },
    { "type": "wokwi-ds1307", "id": "rtc1", "top": 0, "left": 0, "attrs": { "initTime": "now" } },
    { "type": "wokwi-pushbutton", "id": "btn1", "top": 0, "left": 0, "attrs": { "color": "green", "label": "PAD L", "key": "a" } },
    { "type": "wokwi-pushbutton", "id": "btn2", "top": 0, "left": 0, "attrs": { "color": "green", "label": "PAD R", "key": "l" } },
    { "type": "wokwi-pushbutton-6mm", "id": "btn3", "top": 0, "left": 0, "attrs": { "color": "yellow", "label": "PENALTY", "key": "1" } },
    { "type": "wokwi-pushbutton-6mm", "id": "btn4", "top": 0, "left": 0, "attrs": { "color": "blue", "label": "SESSION", "key": "2" } },
    { "type": "wokwi-pushbutton-6mm", "id": "btn5", "top": 0, "left": 0, "attrs": { "color": "white", "label": "SYNC", "key": "3" } },
    { "type": "wokwi-pushbutton", "id": "btn6", "top": 0, "left": 0, "attrs": { "color": "red", "label": "BOTH PADS", "key": "b" } }
  ]
}
```

The display wiring for the `connections` array uses the pin names from [S1], with `D/C` spelled as the docs spell it. Power comes from the top rails, which `diagram.json` ties back to `3V3.1` and `GND.1` through the bottom rails:

```json
[ "lcd1:SCK", "esp:10", "", [] ],
[ "lcd1:MOSI", "esp:11", "", [] ],
[ "lcd1:CS", "esp:14", "", [] ],
[ "lcd1:D/C", "esp:12", "", [] ],
[ "lcd1:RST", "esp:13", "", [] ],
[ "lcd1:VCC", "bb1:tp.26", "", [] ],
[ "lcd1:LED", "bb1:tp.32", "", [] ],
[ "lcd1:GND", "bb1:tn.27", "", [] ]
```

## Outside the simulation

Wokwi runs the timing logic, the record format and the clock on a virtual ESP32-S3. Six things from the purchase table live only in hardware, so the slide caption names them and points to the package that measures each one. The "BLE ảo" on slide 12 is the Python simulator in `code/sim`, whose `haitay/proto.py` builds the real BLE frames.

| What | Evidence from the Wokwi docs | Measured on hardware by |
|---|---|---|
| Capacitive touch on the ESP32-S3 channels | The ESP32 peripheral table lists no touch sensor [S3]; the pads are pushbuttons | M5, Minh, W49: 100 touches on copper foil (`tab:ladder`) |
| Bluetooth LE | The same table marks Bluetooth unsupported on ESP32-S3 [S3] | G5, Giang, W50: NimBLE bridge with LOG, ACK and SET_TIME (`tab:learn`) |
| Flash wear and sector erase timing | The guide documents only `flashSize` and `firmwareOffset` [S3]; the sketch logs to RAM | N3 and N4 (`chap1`) run the 12 KB ring of 768 slots and 4 KB sectors (`tab:bom`). Wear needs no test, since a sector takes at least 100,000 erases and sees one per 768 records (`device.tex`). Risk R1 (`management.tex`) bounds the 70 to 500 ms erase stall: erase only acknowledged sectors while idle, with the touch interrupt and GPTimer in IRAM |
| Real current draw | No part page reports supply current; the NeoPixel Meter measures WS2812 LEDs only [S9] | M7: ammeter over a full 210-minute run on a power bank, against the 365 mA ceiling of `tab:power` |
| 3D printed case | No enclosure part exists in the parts index [S9] | Printed in buy steps 1 and 3 (`tab:buyorder`) |
| MPR121 rescue tier | Docs search finds no MPR121 part [S5] | M5, Minh, W49, run only when the copper-foil tier fails (`tab:ladder`) |

Caption line, ready to quote: "Wokwi chạy logic đo giờ, khung bản ghi và đồng hồ trên ESP32-S3 ảo; cảm ứng điện dung, Bluetooth LE, vòng ghi flash, dòng điện thật và vỏ in 3D được kiểm trên phần cứng."

## Library lines

Each display or sensor part keeps one library line for the simulation and one swap for hardware. Because every display driver here subclasses Adafruit GFX, the drawing calls survive the swap, and the 240x240 window carries over to the ST7789 unchanged. Names come from each library's `library.properties` [S10].

| Part | `libraries.txt` line (sim) | Sim code | Hardware swap |
|---|---|---|---|
| `wokwi-ili9341` for ST7789 (placed) | `Adafruit ILI9341` and `Adafruit GFX Library` | `Adafruit_ILI9341 tft(14, 12, 13);`, `SPI.begin(10, -1, 11, 14)` before `tft.begin()`, `setRotation(0)` | `Adafruit ST7735 and ST7789 Library`: `Adafruit_ST7789 tft(14, 12, 13); tft.init(240, 240);` |
| `board-ssd1306` (fallback build) | `Adafruit SSD1306` and `Adafruit GFX Library` | `-DDISPLAY_SSD1306`, then `Adafruit_SSD1306 oled(128, 64, &Wire, -1);` | Same ST7789 swap |
| `wokwi-ds1307` for DS3231 | `RTClib` (already listed) | `RTC_DS1307 rtc;` | Same library: `RTC_DS3231 rtc;` |
| MPR121 (hardware only) | none | none | `Adafruit MPR121`: `cap.begin(0x5A)`, the library default address [S10] |
| Pads and buttons | none | `digitalRead` with `INPUT_PULLUP` | ESP-IDF touch driver for copper foil (`tab:learn`, M5) |

`libraries.txt` now holds `Adafruit ILI9341`, `Adafruit GFX Library` and `RTClib`. Should the team adopt `board-st7789`, the hardware swap column becomes the simulation line too, and the display needs no swap at all.

One line in `setup()` of `sketch.ino` guards GPIO 12 and 13, on hardware and in simulation alike. Since the ESP32-S3 Arduino variant sets `SCK = 12` and `MISO = 13` [S11], a bare `SPI.begin()` would claim the D/C and RST pins. Calling `SPI.begin(10, -1, 11, 14);` before `tft.begin()` skips MISO, and the library's own later `SPI.begin()` returns early because the bus already runs [S12].

## Sources

| Tag | Page opened on 30-11-2026 |
|---|---|
| S1 | docs.wokwi.com/parts/wokwi-ili9341 |
| S2 | docs.wokwi.com/parts/wokwi-ds1307 |
| S3 | docs.wokwi.com/guides/esp32 (boards, peripheral table, flash attrs) |
| S4 | github.com/wokwi/wokwi-boards, `boards/esp32-s3-devkitc-1/board.json` (pin list; `leds` holds `rgb1`, type `ws2812`, DI 38, and a red power LED; read 02-12-2026) |
| S5 | docs.wokwi.com/search for "st7789", "ds3231", "mpr121": no results; "ds1307" returns its page |
| S6 | docs.wokwi.com/chips-api/i2c |
| S7 | docs.wokwi.com/parts/wokwi-pushbutton |
| S8 | docs.wokwi.com/parts/wokwi-pushbutton-6mm |
| S9 | docs.wokwi.com/getting-started/supported-hardware and the /parts/ index (69 entries); its "Other parts" table lists "Breadboard: Standard, half and mini sizes available" (read 01-12-2026) |
| S10 | `library.properties` of adafruit/Adafruit_ILI9341, Adafruit-ST7735-Library, Adafruit_MPR121; `Adafruit_MPR121.h` |
| S11 | espressif/arduino-esp32, `variants/esp32s3/pins_arduino.h` |
| S12 | espressif/arduino-esp32, `libraries/SPI/src/SPI.cpp`, `SPIClass::begin` |
| S13 | github.com/wokwi/wokwi-boards, `boards/st7789/board.json` ("ST7789 1.54in Display", 240x240, chip `github:Whiteeeey/chip-st7789@1.0.0`); found by `wokwi-layout` |
| S14 | github.com/Whiteeeey/chip-st7789, README and `src/main.c` (command switch) |
| S15 | docs.wokwi.com/parts/board-ssd1306 |
| S16 | github.com/wokwi/wokwi-elements, `src/pushbutton-6mm-element.ts`: properties `color`, `pressed`, `label`, `xray`; pins `1.l`, `2.l`, `1.r`, `2.r` (read 01-12-2026) |
