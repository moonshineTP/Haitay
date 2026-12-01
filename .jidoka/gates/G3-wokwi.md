# G3 Wokwi proof of concept
- C1 The sketch compiles and the simulation runs on wokwi.com | screenshot of running circuit | `writing/figures/wokwi_circuit.png`
- C2 [edge] Serial `REC` lines captured from the real Wokwi run parse with 0 CRC failures and land in SQLite with rows equal to distinct seq count | re-run `wokwi_ingest.py` on `code/sim/test/fixtures/20261113_run1.txt`, which is where that log moved on 02-12-2026 | ingest output
- C3 A public share URL exists and the project page loads | open the URL | page title and URL
- C4 `RESULTS.md` separates what ran for real from anything scripted or synthetic | read the file | quoted section
