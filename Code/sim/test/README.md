# Code/sim/test

## Overview

Everything that checks the Haitay design lives here, so a reader can tell at a glance what is a check and what is a part of the system. The simulator itself sits one level up in `Code/sim`, and these scripts import it rather than copy it. Each one runs from the project root in a single command, uses a fixed seed, and ends with a line stating how many checks passed.

## What runs here

Run every command from `Haitay/`.

| Command | What it answers |
|---|---|
| `python -I Code/sim/test/run_scenarios.py` | Does the whole design hold, from a touch to a row in SQLite? Seventeen checks covering averages, timing error, sync, power cuts and clock handling. Writes `Code/sim/out/results.json` and refreshes the report figures in `Presentation/Report/figures/`. |
| `python -I Code/sim/test/run_ablations.py` | What breaks when one mechanism is removed? Writes `Code/sim/out/ablations.json`. |
| `python -I Code/sim/test/run_core_demo.py --list` | Which core-logic cases can be replayed without hardware? Then `--path happy`, or `--path alt --case short-touch`, or `--path all`. Writes JSON traces to `tmp/sim/core_demo/`. |
| `python -I Code/sim/test/core-logic-check/check.py` | Does the Wokwi firmware agree with the Python reference? Compiles `Code/wokwi/sketch.ino` on the host and compares records, timings and averages. |
| `python -I Code/sim/test/ingest_multi_boot.py` | Does the serial parser survive a log holding two runs? Checks the boot split, the resend case and the gap rule against the real logs and synthetic ones. |

## The host firmware check

Because `sketch.ino` normally needs an ESP32 toolchain, `core-logic-check/` carries small stub headers that stand in for Arduino, Wire, SPI, the two display drivers and the clock library. The sketch then compiles with ordinary `g++`, and the harness drives it through the same sampler, queue and state machine the firmware uses. That turns a line-by-line review into a measurement: twenty checks compare measured solve times, record bytes and on-device averages against `haitay.device` and `haitay.stats`, and both display branches are built. Three of them cover the store-and-forward rule: a sync dump must free nothing, one `ACK` must free exactly the records it names, and a repeat or mistyped line must be refused.

The build needs `g++` on the path, from MSYS2 or any mingw install. Compiled binaries and generated traces stay out of the repository.

## Conventions

Each script states its usage in a header comment, seeds its own generator, and writes results outside this folder. Long-term evidence belongs in `Code/sim/out/`, scratch device state in `tmp/`. Where real hardware is needed, the evidence now lives in `Presentation/Report/` and the project report instead of separate QA folders.

To run every check in the repository (web cross-audit, firmware host test, simulator suites, cloud schema and firmware bundle), run `python Code/verify.py` from `Haitay/`.
