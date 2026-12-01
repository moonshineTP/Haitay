# code/

Everything the group builds or records, split by member so two people never write the same folder (map in the root `AGENTS.md`, "Members"). Each subfolder has a `README.md` with its plan.

| Folder | Owner | Holds |
|---|---|---|
| `src/` | shared | Code used by two or more modules, and the code that wires modules together |
| `src/contract/` | Hưng (`H5`) | Frozen v1 data contract: 16-byte record, 12 KB flash ring with CRC, GATT `SYNC`/`ACK`/`SET_TIME`/`WIPE`, Wi-Fi `/ingest`, `(device_id, seq)` dedup, and the universal `link` adapter (one interface plus helpers) that BLE and Wi-Fi both implement |
| `src/build/` | whoever hands off | Hard handoffs: one frozen folder per build with a `MANIFEST.md`; tracked in git, `.bin` included |
| `firmware/` | Giang (`G1`–`G9`) | ESP32-S3 on ESP-IDF and FreeRTOS: `main/`, `components/{pad,storage,transport,display}/` |
| `hardware/` | Giang | Pin map, schematic, wiring, pad builds |
| `pc/` | Bảo (`B1`–`B8`) | `bleak` bridge, SQLite layer, unit tests: `bridge/`, `db/`, `test/` |
| `api/` | Bảo | FastAPI app: `/ingest`, read API for the dashboard, SSE |
| `bench/` | Bảo (`B9`) | Integration bench that Bảo builds and optimises: flash a build from `src/build/`, drive the pads, run device to SQLite end to end with one command. Minh writes and runs the tests on it |
| `tests/` | Minh (`M5`–`M8`) | Acceptance procedures for N1 to N8, one file per target |
| `qa/` | Minh | Results and evidence: pad evaluation, stress runs, logic-analyser captures, the M8 QA report |
| `procurement/` | Minh (`M1`–`M4`) | `bom_and_expenses.xlsx` (built by `scripts/generate_procurement_xlsx.py`), invoices, handover photos |
| `sim/` | Hưng (`H6`) | Python simulator verifying sync and storage invariants; runners in `sim/test/` |
| `web/` | Hưng (`H7`–`H8`) | Local UC2 dashboard |
| `wokwi/` | Hưng, with Giang for the circuit | Wokwi schematic and prototype sketch; checks in `wokwi/test/` |

- `tests/` is the only project-wide test folder. A module keeps its own tests in `test/` inside it.
- Procedures live in `tests/`, and what a run produced lives in `qa/`.

## Hard invariants

- The timing path must never wait on the display, storage, or BLE; keep BLE/Wi-Fi on Core 0 and timing on Core 1.
- Sync is store-and-forward: the device deletes a record only after the PC acknowledges it (`ACK(seq)` strictly after SQLite `COMMIT`), and the PC deduplicates by `(device_id, seq)`.
- Keep Wi-Fi credentials and keys out of the repository.
