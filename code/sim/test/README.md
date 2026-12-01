# code/sim/test

## Overview

Everything that checks the Haitay design lives here, so a reader can tell at a glance what is a check and what is a part of the system. The simulator itself sits one level up in `code/sim`, and these scripts import it rather than copy it. Each one runs from the project root in a single command, uses a fixed seed, and ends with a line stating how many checks passed.

## What runs here

Run every command from `Haitay/`.

| Command | What it answers |
|---|---|
| `python -I code/sim/test/run_scenarios.py` | Does the whole design hold, from a touch to a row in SQLite? Seventeen checks covering averages, timing error, sync, power cuts and clock handling. Writes `code/sim/out/results.json` and the report figures. |
| `python -I code/sim/test/run_ablations.py` | What breaks when one mechanism is removed? Writes `code/sim/out/ablations.json`. |
| `python -I code/sim/test/run_core_demo.py --list` | Which core-logic cases can be replayed without hardware? Then `--path happy`, or `--path alt --case short-touch`. Writes JSON traces to `tmp/sim/core_demo/`. |
| `python -I code/sim/test/core-logic-check/check.py` | Does the Wokwi firmware agree with the Python reference? Compiles `code/wokwi/sketch.ino` on the host and compares records, timings and averages. |
| `python -I code/sim/test/ingest_multi_boot.py` | Does the serial parser survive a log holding two runs? Checks the boot split, the resend case and the gap rule against the real logs and synthetic ones. |

## The host firmware check

Because `sketch.ino` normally needs an ESP32 toolchain, `core-logic-check/` carries small stub headers that stand in for Arduino, Wire, SPI, the two display drivers and the clock library. The sketch then compiles with ordinary `g++`, and the harness drives it through the same sampler, queue and state machine the firmware uses. That turns a line-by-line review into a measurement: twenty checks compare measured solve times, record bytes and on-device averages against `haitay.device` and `haitay.stats`, and both display branches are built. Three of them cover the store-and-forward rule: a sync dump must free nothing, one `ACK` must free exactly the records it names, and a repeat or mistyped line must be refused.

The build needs `g++` on the path, from MSYS2 or any mingw install. Compiled binaries and generated traces stay out of the repository.

## Conventions

Each script states its usage in a header comment, seeds its own generator, and writes results outside this folder. Long-term evidence belongs in `code/sim/out/`, scratch device state in `tmp/`. A check that needs real hardware belongs in `code/qa/` instead, where the stress tests and pad measurements are recorded.
