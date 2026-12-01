# Haitay on Wokwi (ESP32-S3)

Wokwi simulates neither capacitive touch nor Bluetooth LE, so the two pads are pushbuttons and the flash ring is a RAM ring with the real record layout. Every committed solve prints `REC <32 hex chars>` on the serial port, and `sim/wokwi_ingest.py` feeds those lines into the PC simulation. `BOM-MAP.md` maps each row of the purchase table to the part that represents it, and `LAYOUT.md` explains where every part sits.

## Set up on wokwi.com

1. Create a new ESP32-S3 project (board DevKitC-1, Arduino).
2. Replace `sketch.ino` and `diagram.json` with the files in this folder.
3. Open the Library Manager and add the three entries of `libraries.txt` (Adafruit ILI9341, Adafruit GFX Library, RTClib), or paste the file into the project's `libraries.txt`.
4. Press Start. The serial monitor opens with the boot banner, which names the firmware version, the pin map, the ring capacity and the clock source.

## Play

Click the canvas once so it holds keyboard focus. Each key presses its button for as long as it is held.

| Button | GPIO | Key | Action |
|---|---|---|---|
| PAD L, PAD R | 4, 5 | `a`, `l` | Hold both for 1.5 s to arm, lift one to start, land both to stop |
| BOTH PADS | 18 | `b` | Drives both pad bits at once, so one mouse runs a whole solve |
| PENALTY | 15 | `1` | Cycles OK, +2 and DNF, and writes an edit record for the solve just stored |
| SESSION | 16 | `2` | Starts a new session |
| SYNC | 17 | `3` | Resends every unsynced record as `REC` lines, and frees nothing by itself |

After a sync, type `ACK <seq>` into the serial monitor's input box, for example `ACK 2`. That is the only line the board reads, and only it lets the ring reuse a slot, because the device may drop a record just once the PC has committed it. Here you are the PC: Wokwi gives the board no link to one. Press SYNC without acknowledging and the ring keeps every record, which is the behaviour the hard invariant in `code/AGENTS.md` asks for.

BOTH PADS is the presenter button. A browser holds only one key at a time, which is why earlier runs scripted the pad trace with `#define AUTOPLAY`. Holding `b` now ORs both pad bits into the 1 kHz sampler, so the demo passes through the real debounce and back-dating path and the measured time stays honest. `AUTOPLAY` remains in `sketch.ino`, commented out, for a hands-free run.

While you play, watch the small RGB LED on the board beside the USB end. It is the status lamp, driven on GPIO 38, and it shows the clock state only: dark when idle, red while the hands hold, green once the 1.5 s hold is met, amber while timing, dark again at the stop. Those are the colours the deck draws on page 6, which is where they come from. The LED belongs to Wokwi's board model, so `diagram.json` carries no part for it; on real hardware some ESP32-S3-DevKitC-1 revisions wire it to GPIO 48 instead, so check the board before trusting the number.

The solve is committed the moment it stops, so unplugging the board keeps it. A penalty chosen afterwards appends an `F_EDIT` record that points at the stored seq, which is how the PC replays it. `SERIAL-FORMAT.md` documents every line the sketch prints, with one example each.

## The display

The purchase table names a colour TFT ST7789 of 240 by 240 pixels. Wokwi documents no ST7789 part, so the circuit carries the official `wokwi-ili9341`, a colour SPI panel of 240 by 320 pixels, and the sketch drives it through Adafruit GFX. Building with `-DDISPLAY_SSD1306` returns to the monochrome OLED that ran on 13-11-2026.

## Replay the core logic without hardware

The same timing core runs on the PC, which is faster to read than a serial monitor. From `Haitay/`:

```
python -I code/sim/test/run_core_demo.py --list
python -I code/sim/test/run_core_demo.py --path happy
python -I code/sim/test/run_core_demo.py --path alt --case short-touch
```

Each case prints an ASCII timeline and a verdict, and writes a JSON trace to `tmp/sim/core_demo/`. The alternatives cover a touch released before 1.5 s, a late +2, a DNF, a full log, a power cut during a write, and a link drop in the middle of a sync.

## Ingest the serial output

1. Copy the serial monitor text into a file, for example `wokwi_run.txt`. Lines starting with `# ` are ignored.
2. From the `iot` folder run:

```
python -I Haitay/code/sim/wokwi_ingest.py Haitay/code/wokwi/wokwi_run.txt
```

The script prints the parsed record count, CRC failures, rows in SQLite, and Ao5, Ao12 and Ao100 recomputed on the PC. `sample_serial.txt` is a synthetic file for a first test.

## Public project

**Haitay-IT4735**, https://wokwi.com/projects/482105817749335041 (saved public 30-11-2026 16:26 +07)

That project holds the circuit of this milestone: a breadboard, the colour TFT, the two pads at opposite ends, the three function buttons and the presenter button on GPIO 18. The older project https://wokwi.com/projects/480535692769291265 stays as the record of run 1 on 13-11-2026, with its OLED and five buttons. `RESULTS.md` records what each run showed.
